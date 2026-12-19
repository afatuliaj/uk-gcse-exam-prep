# UK GCSE & A-Level STEM Exam Practice Platform

[![CI](https://github.com/afatuliaj/uk-gcse-exam-prep/actions/workflows/ci.yml/badge.svg)](https://github.com/afatuliaj/uk-gcse-exam-prep/actions/workflows/ci.yml)

**Live demo:** [web-production-688fe96d.up.railway.app](https://web-production-688fe96d.up.railway.app)

Full-stack containerised exam-practice web application built with **Python**, **FastAPI**, **MongoDB**, **React Native / Expo Web**, **TypeScript**, **Docker**, **Docker Compose**, **GitHub Actions**, and **Railway**, covering UK GCSE and A-Level **Mathematics, Biology, Chemistry, and Physics** across **AQA, Edexcel, and OCR**.

Built around a **zero-cost runtime architecture**: 2,618 authored questions across 184 topic pools are validated offline in CI, seeded into MongoDB (or an in-memory mock database for local development and tests), and graded deterministically in Python with on-device SVG diagrams and zero runtime LLM API calls.

## Architecture

```mermaid
flowchart TD
    Browser["Browser / Mobile Web (Expo Static Bundle)"] -->|"Same-origin HTTPS"| FastAPI["FastAPI + Uvicorn (Python 3.12)"]
    AdminCLI["Reviewer CLI (Bearer Token)"] -->|"/api/admin/marking/*"| FastAPI
    FastAPI --> Static["Static Expo Web Dist"]
    FastAPI --> Grader["Deterministic Grader (Numeric, Units, MCQ, Multi-part, Structured)"]
    FastAPI --> Auth["Auth Middleware (scrypt + HMAC HttpOnly Cookie + Rate Limit)"]
    FastAPI --> Mongo["MongoDB 8.0 (Persistent Volume) or In-Memory Mock"]
```

## Key engineering highlights

- **Single-origin multi-stage Docker build ([Dockerfile](Dockerfile)):** Stage 1 compiles the Expo web frontend (`node:22-bookworm-slim`); Stage 2 copies the static output into a `python:3.12-slim` FastAPI/Uvicorn container served on a single origin with `/api/health` readiness checks and Docker Compose local orchestration ([docker-compose.yml](docker-compose.yml)).
- **Deterministic Python grading engine ([backend/services/grader.py](backend/services/grader.py)):** Handles numeric tolerances, scientific notation, exact forms (`pi`, surds), GCSE unit penalties, MCQ, multi-part lettered questions, and structured rubrics with zero runtime LLM API cost.
- **Automated GitHub Actions CI pipeline ([.github/workflows/ci.yml](.github/workflows/ci.yml)):** Every push runs `py_compile`, `pytest` (26 tests), schema/diagram/exam-board alignment validators across 184 question pools (`validate_content.py`, `validate_diagrams.py`, `audit_board_alignment.py`), TypeScript checking (`tsc --noEmit`), production Expo web export, and Docker image build verification.
- **Configurable security layer ([backend/auth.py](backend/auth.py)):** Supports open demo mode or a single-password session gate using `scrypt` password hashing, HMAC-SHA256 signed `HttpOnly` / `SameSite=Strict` cookies, per-IP login rate limiting, strict security headers (`X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Cache-Control: no-store`), and a separate bearer-authenticated admin review inbox.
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
