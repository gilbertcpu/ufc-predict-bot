# UFC Predict Bot

A Telegram bot that predicts the winner and method of victory for UFC fights, built as a hands-on **DevOps / MLOps** learning project: tested in CI, packaged as a multi-platform Docker image, and deployed automatically to staging and production with health checks and scheduled monitoring.

> The bot's replies are in Indonesian.

```
/predict Islam Makhachev vs Arman Tsarukyan

Prediksi: Islam Makhachev menang atas Arman Tsarukyan
Keyakinan: 63%
Metode: Decision
Kelas: Lightweight
```

## Architecture

```mermaid
flowchart LR
    U[Telegram user] -->|/predict| T[Telegram API]
    T <-->|long polling| B[ufcbot container]
    B -->|HTTP POST /predict| A[ufc-api container<br/>FastAPI + ML model]
    subgraph Mac["Self-hosted host (Docker network: ufcnet)"]
        B
        A
    end
```

- **Bot** (this repo): parses commands, calls the prediction API, and formats the answer.
- **Model API** (separate repo `ufc-mlops-predictor`): a FastAPI service with a gradient-boosting model trained on UFC fights from 2014 onward. On fights from 2025–2026 that it never saw during training, it picks the winner about **63%** of the time, compared with **54%** for always picking the red corner.

## Features

| Command | What it does |
|---|---|
| `/start` | Greeting |
| `/help` | Usage guide |
| `/predict A vs B` | Predicts the winner and method; uses fighter A's last weight class |
| `/predict A vs B @ Heavyweight` | Same, with an explicit weight class (case-insensitive) |

The bot always replies, even when something goes wrong. API errors become short, friendly messages, and a global error handler catches anything unexpected.

## DevOps pipeline

```mermaid
flowchart LR
    PR[Pull request] --> CI{CI<br/>lint · test · secret scan · docker build}
    CI -->|merge to main| IMG[Build multi-arch image<br/>push to GHCR]
    IMG --> STG[Deploy to staging<br/>automatic]
    TAG[Tag v*.*.*] --> IMG2[Build image] --> PRD[Deploy to production<br/>manual approval]
    MON[Monitor every 30 min] -.-> STG & PRD
```

| Stage | Tooling |
|---|---|
| **CI** | GitHub Actions: Ruff lint, Pytest, Gitleaks secret scan, Docker build + smoke test |
| **Branch protection** | Ruleset on `main`: PR required and all four checks must pass |
| **Image** | `python:3.11-slim`, non-root user, `linux/amd64` + `linux/arm64`, published to GHCR |
| **Deploy** | Self-hosted runner; GitHub Environments `staging` (on push to `main`) and `production` (on version tag, required reviewer) |
| **Safe deploy** | `scripts/deploy.sh` checks that the model API is healthy *before* replacing the bot, then verifies the new container is stable and can reach the API |
| **Monitoring** | `monitor.yml` runs on a schedule: checks Docker, API health, bot status, and a real sample prediction. Failure triggers a GitHub email |
| **Logging** | Every prediction is logged with result and latency in ms; Docker log rotation (10 MB × 3) |
| **Secrets** | Bot tokens live only in environment secrets, never in code or images |

## Project structure

```
ufcbot/
  bot.py          Telegram handlers and app entry point
  parser.py       "/predict A vs B @ Class" parsing
  predictor.py    Async HTTP client for the model API
  messages.py     User-facing text
tests/            Pytest suite (HTTP calls mocked with httpx.MockTransport)
scripts/
  deploy.sh       Deploy one bot container with pre- and post-checks
  monitor.sh      Health check used by the scheduled Monitor workflow
.github/workflows/
  ci.yml          Lint, test, secret scan, docker build
  deploy.yml      Build image, deploy to staging / production
  monitor.yml     Scheduled health check
Dockerfile
```

## Run locally

Requirements: Python 3.11, a bot token from [@BotFather](https://t.me/BotFather), and the model API running on `http://localhost:8000`.

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env          # then put your token in .env
python -m ufcbot.bot
```

Run the checks that CI runs:

```bash
ruff check .
pytest -q
```

Or run with Docker:

```bash
docker run -d --name ufcbot \
  -e TELEGRAM_BOT_TOKEN=<your-token> \
  -e PREDICTOR_URL=http://host.docker.internal:8000 \
  ghcr.io/gilbertcpu/ufc-predict-bot:latest
```

## Configuration

| Variable | Default | Description |
|---|---|---|
| `TELEGRAM_BOT_TOKEN` | (required) | Token from BotFather |
| `PREDICTOR_URL` | `http://localhost:8000` | Base URL of the model API |
| `LOG_LEVEL` | `INFO` | Python log level |

## Release

```bash
git tag v0.4.0
git push origin v0.4.0   # builds the image, then waits for approval to deploy to production
```

## What I learned

- Building CI that blocks merges on failing lint, tests, or leaked secrets
- Packaging an app as a small, non-root, multi-architecture Docker image
- Separating staging and production with GitHub Environments, secrets, and approvals
- Running deployments on a self-hosted runner, and making them safe with pre-deploy health checks
- Connecting two services over a Docker network, and monitoring them on a schedule
- Debugging real failures: a leaked token, a trailing newline in a secret, missing arm64 images, and a broken workflow file
