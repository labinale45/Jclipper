<div align="center">

<img src="docs/assets/social-preview.png" alt="JClipper video editing workspace" width="720">

# JClipper

### A local video workspace for finding, shaping, captioning, and exporting short clips

Analyze Twitch or YouTube VODs, monitor live streams, choose the moments to keep, set your own framing and caption layout, then review a preview before exporting. JClipper supports vertical video, English and Hindi captions, Nepali and mixed Nepali-English caption styles, and optional NVIDIA Video Super Resolution previews on supported Windows systems.

[Quick start](#quick-start) · [Features](#what-jclipper-does) · [Legal and responsible use](#legal-and-responsible-use) · [Troubleshooting](#troubleshooting)

</div>

---

## What JClipper does

- **Analyze VODs:** inspect a Twitch or YouTube recording, identify candidate moments, and review their transcripts and scores.
- **Watch live streams:** monitor stream activity and audio, then review detected moments before rendering.
- **Edit before export:** adjust the clip timing, video framing, facecam and gameplay focus, caption position, music, and caption style in the browser UI.
- **Render vertical clips:** produce 1440 × 2560 video with captions and optional facecam layouts.
- **Review both quality options:** on a supported NVIDIA Windows setup, prepare a standard/enhanced comparison and choose which version to export.
- **Keep control:** rendered files are saved locally. Uploading is a separate optional action and is never required for local editing.

Automatic analysis is a starting point. Review every transcript, cut, title, caption, and export yourself. Scores are editorial aids and do not predict reach or guarantee results.

## Quick start

### Requirements

- Windows 10/11, macOS, or Linux
- Node.js 20 or newer
- Python 3.10 or newer
- `ffmpeg` and `ffprobe` available on `PATH` for rendering
- Network access for the first Python dependency install and for retrieving online media

For automatic speech recognition, install `whisper-cli` (whisper.cpp) and a compatible model. For edit planning and title suggestions, configure an Ollama server and model. The web app can start without these optional integrations, but analysis features that depend on a missing tool will not work.

### Start the development server

From the JClipper project folder:

**Windows PowerShell** (works when PowerShell blocks the `npm.ps1` shim):

```powershell
npm.cmd run dev
```

**Command Prompt, macOS, or Linux:**

```sh
npm run dev
```

On first run, JClipper creates `.venv` and installs the Python packages in `requirements.txt`. When the terminal prints the local address, open it in your browser. The default is `http://127.0.0.1:8765`; if that port is busy, the launcher tries `8766`. Stop the server with **Ctrl+C**.

To select a different port:

```powershell
$env:PORT = "8770"
npm.cmd run dev
```

The server binds to `127.0.0.1` by default, so it is available only from the same computer.

### Optional setup

**Ollama:** install Ollama, download a model that fits your machine, and set `OLLAMA_HOST` and `OLLAMA_MODEL` in the environment before starting JClipper. You can also use the project’s `ollama_host.txt` and `ollama_model.txt` settings. A remote Ollama host receives the prompts and transcript material sent to it for planning; use a host you trust.

**Whisper.cpp:** make `whisper-cli` available on `PATH` or use the project’s supported local setup. Nepali speech recognition uses a multilingual Whisper model; select the Nepali language and desired output style in the UI. Caption choices include Devanagari, Romanized Nepali, or both. Font shaping depends on the fonts and shaping libraries installed on your system.

**NVIDIA enhancement (optional):** install the NVIDIA Video Effects SDK and its supported Video Super Resolution feature for your Windows architecture and GPU, then install the optional Python dependencies:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-vsr.txt
```

Restart JClipper. The enhancement controls become available when the feature is detected. JClipper prepares a comparison preview; you choose standard or enhanced output before export. This is NVIDIA Video Super Resolution, not DLSS. SDK availability and supported hardware depend on NVIDIA’s current distribution and compatibility requirements.

## Typical workflow

1. Start JClipper and open the local address shown in the terminal.
2. Paste a VOD link or select a local clip, then choose the speech language and analysis range.
3. Review the candidate moments, transcript, and suggested edit. Network access to the source site is needed for remote media; source-site restrictions may prevent retrieval.
4. Set framing and caption options. Use the layout editor to position the camera crop, gameplay focus, and captions.
5. Render a preview. If NVIDIA enhancement is available and selected, compare the standard and enhanced previews.
6. Choose the version to export and review the resulting MP4 before sharing it.

## Configuration and files

- Application defaults: [`app/config.py`](app/config.py)
- Optional overrides: root `config.json`
- Ollama settings: `OLLAMA_HOST`, `OLLAMA_MODEL`, or the corresponding local text files
- Working files: `work/`
- Finished exports: `out/` and review/final folders used by the workflow
- Logs: `logs/`
- NVIDIA enhancement dependencies: [`requirements-vsr.txt`](requirements-vsr.txt)

Treat source videos, transcripts, export files, and credentials as private. The app binds to localhost by default, but files in the project’s output folders are still accessible to local users and programs with access to your account. Do not expose the server to a network unless you have added appropriate access controls.

## Legal and responsible use

JClipper is a tool. Its MIT license applies to this project’s code; it does not grant rights to any video, stream, game, music, voice, image, or other material you process or export. You are responsible for your use of the software and the media you provide to it.

Before publishing or monetizing a clip:

1. **Identify the rights holders.** A streamer may not own every element in a broadcast; background music, game footage, overlays, guests’ voices, and other material can have separate rights.
2. **Get permission or a license when needed.** Keep a copy of the permission and note which content, edits, platforms, territory, duration, and monetization it covers. Confirm that the person granting permission can grant the necessary rights.
3. **Check platform and publisher terms.** Permission from a streamer may not cover game publisher assets, music, or other third-party content. Follow the applicable platform rules and game publisher policies.
4. **Use properly licensed music and assets.** Verify that the license covers the intended platform and monetization. Keep license records and attribution requirements with the project.
5. **Review the final clip.** Check captions, names, context, privacy, and any claims in the title or description. Attribution is good practice, but it does not itself provide permission.
6. **Keep evidence.** Store permission messages, license terms, source URLs, creator details, and the date and scope of approval with your project records.

Copyright exceptions such as fair use or fair dealing depend on the facts and the law that applies to you; no fixed clip length, credit line, or amount of editing guarantees an exception. Content platforms may still issue automated claims or restrictions. When rights are unclear or a dispute arises, pause publication and consult a qualified lawyer in the relevant jurisdiction. This section is general information, not legal advice.

References: [U.S. Copyright Office: obtaining permission](https://www.copyright.gov/circs/m10.pdf), [U.S. Copyright Office: fair use FAQ](https://www.copyright.gov/help/faq/faq-fairuse.html), and [YouTube copyright tips](https://support.google.com/youtube/answer/12361994?hl=en). These references do not replace local legal advice.

## Troubleshooting

### The browser says it cannot reach the site

Keep the terminal running. Open the exact `http://127.0.0.1:PORT` address printed by the launcher. If the selected port is occupied, stop the other local server or set `PORT` to a free port and start again.

### `npm` is blocked in PowerShell

Run `npm.cmd run dev` instead of `npm run dev`.

### Analysis says a tool is missing

Check the health indicators in JClipper and install the reported dependency. Rendering requires `ffmpeg` and `ffprobe`; remote VOD retrieval requires network access and a compatible downloader; transcription requires a supported ASR engine and model; LLM planning requires a reachable Ollama server and configured model.

### A YouTube or Twitch URL cannot be downloaded

Check the URL in a browser, update the downloader installed in `.venv`, and verify network/firewall access. The source site may restrict the request or require a supported login/cookie configuration. Do not try to bypass access controls or download media you are not authorized to use.

### Nepali characters render as boxes

Install a font containing Devanagari glyphs and the platform’s text shaping support, then restart the app. Try a Romanized Nepali caption style as a fallback. The selected caption font must be available to the renderer, not only the browser.

## Development and checks

The development server is started with `npm.cmd run dev` on Windows PowerShell or `npm run dev` in other shells. Python dependencies are listed in [`requirements.txt`](requirements.txt). Optional VSR dependencies are separate so they do not require a large CUDA/PyTorch installation for ordinary editing.

Run the Python unit tests from the project root:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_*.py"
```

```sh
.venv/bin/python -m unittest discover -s tests -p 'test_*.py'
```

See [`docs/ENGINE.md`](docs/ENGINE.md) for the module map and pipeline details, [`docs/MANUAL_WORKFLOW.md`](docs/MANUAL_WORKFLOW.md) for command-line workflows, and [`CONTRIBUTING.md`](CONTRIBUTING.md) for contribution guidelines.

## Project license

JClipper’s original project code is distributed under the [MIT License](LICENSE). Copyright notices and license terms for third-party software, models, and fonts remain separate; see [`THIRD_PARTY.md`](THIRD_PARTY.md). The project license does not cover user media or any output rights.

## Security and privacy reports

Do not post API keys, OAuth tokens, private video URLs, or unredacted logs in an issue. Revoke any credential that may have been exposed. Report security issues privately through the repository’s GitHub security advisory feature.
