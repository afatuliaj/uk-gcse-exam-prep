# Project Agent Guidelines

- This repository is a UK GCSE and A-Level STEM exam-practice platform (Mathematics, Biology, Chemistry, Physics) using FastAPI, MongoDB (or in-memory mock), and Expo / React Native Web.
- Keep the runtime zero-cost: do not introduce paid runtime LLM API calls without explicit user authorisation.
- Keep credentials, `.env` files, and runtime marking files (`backend/data/marking/`) out of Git.
- After editing Python files, run `python -m py_compile` on changed modules and verify with `pytest`, `scripts/validate_content.py`, `scripts/validate_diagrams.py`, and `scripts/audit_board_alignment.py`.
- Use `backend/scripts/package_deploy.py` when creating a source-only upload bundle for Railway.
