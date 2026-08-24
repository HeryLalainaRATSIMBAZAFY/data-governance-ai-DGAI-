# Data Governance AI

Project: application de gouvernance qualité des données avec intégration IA (Ollama).

Quick start

1. Build and run with Docker Compose:

```bash
docker compose up --build
```

2. Open the Streamlit UI at http://localhost:8501

Notes
- Configure `DATABASE_URL` and `OLLAMA_PATH` via environment variables or `.env` before running.
- Ollama may run on the host; the `ollama` service in `docker-compose.yml` is a placeholder — verify official image and configuration.