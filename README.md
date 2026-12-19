# UK GCSE & A-Level STEM Exam Practice Platform

Full-stack exam-practice web application built with **FastAPI**, **MongoDB**, **Expo / React Native Web**, and **Docker**, covering UK GCSE and A-Level **Mathematics, Biology, Chemistry, and Physics** across **AQA, Edexcel, and OCR**.

Designed around a **zero-cost runtime architecture**: 2,618 authored questions across 184 topic pools are validated offline in CI, seeded into MongoDB (or an in-memory mock database for local development and tests), and graded deterministically in Python with on-device SVG diagrams and zero paid LLM API calls.

## Architecture

```mermaid
flowchart LR
    Browser["Browser / Mobile Web (Expo Static Bundle)"] -->|Same-origin HTTPS| FastAPI["FastAPI + Uvicorn (Python 3.12)"]
    FastAPI --> Static["Static Expo Web Dist"]
    FastAPI --> Grader["Deterministic Grader (Numeric, Units, MCQ, Multi-part, Structured)"]
    FastAPI --> Auth["Auth Middleware (scrypt + HMAC HttpOnly Cookie + Rate Limiting)"]
    FastAPI --> Mongo["MongoDB 8.0 (Persistent Volume) or In-Memory Mock"]
    AdminCLI["Reviewer CLI (Bearer Token)"] -->|"/api/admin/marking/*"| FastAPI
```

## Key engineering highlights

- **Single-origin multi-stage Docker build ([Dockerfile](Dockerfile)):** Stage 1 builds the Expo web frontend (`node:22-bookworm-slim`); Stage 2 copies the static output into `python:3.12-slim` served by FastAPI/Uvicorn with a `/api/health` readiness endpoint.
- **Deterministic grading engine ([backend/services/grader.py](backend/services/grader.py)):** Handles numeric tolerance, scientific notation, exact forms (`pi`, surds), required GCSE unit penalties, MCQ, multi-part lettered questions, and rubric-based structured answers without external API dependencies.
- **Automated content and spec CI pipeline ([.github/workflows/ci.yml](.github/workflows/ci.yml)):** Every push runs `py_compile`, `pytest`, pool schema validation (`validate_content.py`), SVG diagram validation (`validate_diagrams.py`), exam-board rule auditing (`audit_board_alignment.py`), TypeScript checking (`tsc --noEmit`), Expo web export, and a full Docker image build.
- **Security model ([backend/auth.py](backend/auth.py)):** Optional student login gate using `scrypt` password hashing, HMAC-SHA256 signed `HttpOnly` / `SameSite=Strict` cookies, per-IP login rate limiting, strict security headers (`X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Cache-Control: no-store`), and a separate bearer-authenticated admin review inbox.
- **Clean deployment packaging ([backend/scripts/package_deploy.py](backend/scripts/package_deploy.py)):** Produces a source-only deploy context excluding `.env`, caches, dependencies, and runtime queue files.

## Content coverage

| Subject | Levels | Exam boards | Topic pools | Questions |
| --- | --- | --- | ---: | ---: |
| Mathematics | GCSE, A-Level | AQA, Edexcel, OCR | 54 | 1,838 |
| Chemistry | GCSE, A-Level | AQA, Edexcel, OCR | 48 | 288 |
| Biology | GCSE, A-Level | AQA, Edexcel, OCR | 41 | 246 |
| Physics | GCSE, A-Level | AQA, Edexcel, OCR | 41 | 246 |
| **Total** | | | **184** | **2,618** |

All questions are original practice material modelled on public UK exam-board specifications, not official past papers.

## Run locally with Docker Compose

```bash
docker compose up --build
```

Open `http://localhost:8000` in your browser. MongoDB persists data in the `mongo-data` Docker volume, and the app automatically seeds the question bank on first boot.

## Run locally without Docker (Windows PowerShell)

**Backend (FastAPI, port 8000, in-memory mock DB):**
```powershell
Set-Location "backend"
& ".\.venv\Scripts\python.exe" -m uvicorn main:app --host 127.0.0.1 --port 8000
```

**Frontend (Expo web, port 8081):**
```powershell
Set-Location "frontend"
npx expo start --web --port 8081
```

## Verification commands

From `backend/`:
```bash
python -m pytest -q
python scripts/validate_content.py
python scripts/validate_diagrams.py
python scripts/audit_board_alignment.py
```

## Roadmap and known gaps

Tracked technical improvements (Foundation vs Higher tier filtering, calculator vs non-calculator paper modes, symbolic maths grading with `SymPy`, and expanded SVG diagram renderers) are documented in [NEXT_STEPS.md](NEXT_STEPS.md). Deployment details are in [HOSTING.md](HOSTING.md).
