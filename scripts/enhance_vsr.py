#!/usr/bin/env python3
"""Apply NVIDIA VFX Video Super Resolution to an MP4 using CUDA frames."""
import argparse
import json
import math
import os
import subprocess
import sys
import tempfile

_EFFECT_KEEPALIVE = []


def probe(path):
    raw = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,avg_frame_rate,r_frame_rate",
        "-show_entries", "format=duration", "-of", "json", path,
    ], text=True)
    data = json.loads(raw)
    stream = data["streams"][0]
    def rate(value):
        a, _, b = value.partition("/")
        return float(a) / float(b or 1)
    return (int(stream["width"]), int(stream["height"]),
            rate(stream.get("avg_frame_rate") or stream["r_frame_rate"]),
            float(data["format"].get("duration") or 0))


def run(args):
    import numpy as np
    import torch
    from nvvfx import QualityLevel, VideoSuperRes

    if not torch.cuda.is_available():
        raise RuntimeError("NVIDIA CUDA is unavailable. Check the NVIDIA driver and CUDA PyTorch install.")
    width, height, fps, duration = probe(args.input)
    start = max(0.0, args.start)
    length = max(0.05, min(args.duration if args.duration else duration - start, duration - start))
    if width < 90 or height < 90:
        raise RuntimeError(f"VSR input is too small ({width}x{height}); minimum supported height is 90 pixels")

    # VSR accepts defined upscale ratios. Feeding 3/4-size frames gives an exact 4/3
    # upscale back to the existing 1440x2560 JClipper output, while keeping input
    # height below the SDK's 2160p limit.
    in_w, in_h = max(90, round(width * .75)), max(90, round(height * .75))
    if in_h > 2160:
        raise RuntimeError(f"VSR input would exceed 2160p ({in_w}x{in_h})")
    pix_bytes = in_w * in_h * 3
    total = max(1, math.ceil(length * fps))
    ffmpeg_decode = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", str(start), "-i", args.input,
                     "-t", str(length), "-vf", f"scale={in_w}:{in_h}:flags=lanczos", "-an", "-sn", "-dn",
                     "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"]
    decoder = subprocess.Popen(ffmpeg_decode, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    temp_video = None
    encoder = None
    try:
        fd, temp_video = tempfile.mkstemp(prefix="vsr_", suffix=".mp4", dir=os.path.dirname(os.path.abspath(args.output)))
        os.close(fd)
        encoder_cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                       "-s", f"{width}x{height}", "-r", f"{fps:.8f}", "-i", "pipe:0", "-an", "-c:v", "libx264",
                       "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p", temp_video]
        encoder = subprocess.Popen(encoder_cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
        quality = QualityLevel.STREAMING_ULTRA if args.quality == "ultra" else QualityLevel.STREAMING_MEDIUM
        effect = VideoSuperRes(quality=quality, strength=args.strength)
        _EFFECT_KEEPALIVE.append(effect)
        effect.output_width = width
        effect.output_height = height
        effect.load()
        for index in range(total):
            buf = decoder.stdout.read(pix_bytes)
            if not buf:
                break
            if len(buf) != pix_bytes:
                break
            cpu = np.frombuffer(buf, dtype=np.uint8).reshape(in_h, in_w, 3).copy()
            tensor = torch.from_numpy(cpu).permute(2, 0, 1).contiguous().to(device="cuda", dtype=torch.float32).div_(255.0)
            enhanced = torch.from_dlpack(effect.run(tensor).image).clone()
            out = enhanced.clamp_(0, 1).mul_(255).round_().to(torch.uint8).permute(1, 2, 0).contiguous().cpu().numpy()
            encoder.stdin.write(out.tobytes())
            if (index + 1) % max(1, round(fps * 2)) == 0:
                print(f"VSR_FRAME {index + 1}/{total}", flush=True)
        decoder.stdout.close()
        dec_err = decoder.stderr.read().decode("utf-8", "replace")
        if decoder.wait() and dec_err:
            raise RuntimeError(f"Video decode failed: {dec_err[-500:]}")
        encoder.stdin.close()
        enc_err = encoder.stderr.read().decode("utf-8", "replace")
        if encoder.wait() and enc_err:
            raise RuntimeError(f"Enhanced video encode failed: {enc_err[-500:]}")

        mux_cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", str(start), "-i", args.input,
                   "-i", temp_video, "-t", str(length), "-map", "1:v:0", "-map", "0:a?", "-c:v", "copy",
                   "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", args.output]
        subprocess.run(mux_cmd, check=True)
        print(f"VSR_DONE {args.output}", flush=True)
    finally:
        if decoder.poll() is None:
            decoder.kill(); decoder.wait()
        if encoder and encoder.poll() is None:
            encoder.kill(); encoder.wait()
        if temp_video and os.path.exists(temp_video):
            os.remove(temp_video)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("input")
    parser.add_argument("output")
    parser.add_argument("--start", type=float, default=0)
    parser.add_argument("--duration", type=float)
    parser.add_argument("--quality", choices=("medium", "ultra"), default="medium")
    parser.add_argument("--strength", type=float, default=0.7)
    try:
        run(parser.parse_args())
    except Exception as exc:
        print(f"VSR_ERROR {exc}", file=sys.stderr, flush=True)
        os._exit(1)
    sys.stdout.flush()
    os._exit(0)
