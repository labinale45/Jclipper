# Run JClipper with Docker

Docker is an optional Linux container workflow. It does not provide NVIDIA Video Super Resolution, and media source access, GPU acceleration, and model performance vary by host.

## Start

Install Docker Engine or Docker Desktop, then run from the project directory:

```sh
docker compose up --build -d
```

Open `http://127.0.0.1:8765`. The port is bound to loopback on the host. Follow logs with `docker compose logs -f`; stop with `docker compose down`.

The initial image build downloads and compiles dependencies and can take a while. Rebuild after changing application code with `docker compose up --build -d`.

## Configuration and storage

Set `OLLAMA_HOST` and `OLLAMA_MODEL` in a local `.env` file if you want to use an Ollama host. Do not commit `.env`, credentials, tokens, or private media. The compose file mounts the project output, work, logs, music, and secrets folders into the container. Review `docker-compose.yml` before starting if you do not want those folders mounted.

The optional YouTube uploader uses OAuth credentials. Keep them in the configured secrets directory, do not publish them, and review upload visibility and metadata before use.

## Notes

- The default image uses CPU whisper.cpp. It can be slower than a native GPU setup.
- The container does not include NVIDIA VSR support.
- Containers and mounted folders are not a security boundary for the host user. Use only on a trusted machine and do not expose the service publicly without adding authentication and access controls.
- `docker compose down` removes the container, not the host media folders. Back up any outputs you need.
