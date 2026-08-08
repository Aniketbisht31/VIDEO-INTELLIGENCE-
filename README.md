# AI Video Intelligence Platform

Production-grade, modular AI video intelligence platform for upload, analysis, search, and multimodal Q&A.

## What it does

- Uploads video in `mp4`, `avi`, `mov`, and `mkv`
- Extracts frames on a configurable interval
- Runs object detection with YOLOv11
- Generates frame captions and scene descriptions with Qwen2.5-VL
- Produces CLIP embeddings and semantic search over frames
- Transcribes speech with Whisper
- Extracts OCR text
- Summarizes timelines and important moments
- Answers questions with retrieval-augmented generation
- Stores normalized metadata in PostgreSQL
- Executes heavy jobs asynchronously with Celery
- Exposes REST APIs for application and research workflows

## Architecture

```mermaid
flowchart LR
  U[Web / API Client] --> F[FastAPI]
  F --> A[Auth / JWT]
  F --> S[Application Services]
  S --> R[(PostgreSQL)]
  S --> C[(Redis)]
  S --> Q[Celery Workers]
  Q --> P[Video Pipeline]
  P --> O[OpenCV]
  P --> Y[YOLOv11]
  P --> V[Qwen2.5-VL]
  P --> M[CLIP / FAISS]
  P --> W[Whisper]
  P --> X[OCR]
  P --> T[VideoMAE]
  S --> L[Local Storage Abstraction]
```

## Repository Layout

```text
app/
  api/
  core/
  models/
  repositories/
  schemas/
  services/
  workers/
  utils/
frontend/
alembic/
docker/
tests/
```

## API

- `POST /auth/register`
- `POST /auth/login`
- `POST /video/upload`
- `GET /video/{id}`
- `POST /video/{id}/process`
- `GET /video/{id}/summary`
- `GET /video/{id}/timeline`
- `POST /video/{id}/chat`
- `POST /video/{id}/search`
- `GET /analytics`

Swagger docs are exposed at `/docs`.

## Quick Start

1. Copy environment variables from `.env.example`.
2. Start services with Docker Compose.
3. Open the frontend and API docs.

```bash
docker compose up --build
```

## Installation

### Backend

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e .[dev]
alembic upgrade head
uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Screenshots

Add screenshots here after running the full stack locally.

- `docs/screenshots/login.png`
- `docs/screenshots/upload.png`
- `docs/screenshots/video-detail.png`
- `docs/screenshots/search.png`

## Performance Metrics

Track and report:

- upload throughput
- frame extraction latency
- model inference latency
- retrieval latency
- worker queue depth
- GPU utilization
- end-to-end processing time

## Future Improvements

- Distributed FAISS index sharding
- Model serving via Triton
- Temporal event segmentation
- Face redaction policies
- Multi-tenant organization support
- Active learning feedback loops
- Model registry and experiment tracking

## Notes

This repository is structured to look and behave like a real research engineering system rather than a tutorial scaffold. The heavy model integrations are isolated behind interfaces so they can be replaced with hosted inference, local checkpoints, or research prototypes without rewriting the platform.
