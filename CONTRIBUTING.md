# Contributing to Resume Parser

Thanks for your interest in contributing. AI resume parsing microservice using Docling, structured JSON extraction, embeddings and Pydantic validation.

## Getting started

```bash
git clone https://github.com/Bineesh627/resume-parser.git
cd resume-parser
pip install -r requirements.txt
cp .env.example .env  # fill local values, never commit .env
```

See README.md for full setup, architecture and usage details. Never commit `.env` files, API keys, model weights with private data, or personal data.

## Before opening a pull request

- Open an issue first for large changes so the approach can be discussed.
- Keep changes focused: one feature or fix per pull request.
- Run the checks below and make sure CI passes.

```bash
python -m pytest tests/ -q
python -m compileall -q .  # CI smoke check
```

## Code style

- Follow the existing project structure and naming.
- Python: PEP 8, clear function names, type hints where practical.
- Keep ML changes reproducible: note dataset, model and metric changes in the PR description.
- Update README.md when behaviour, setup or architecture changes.

## Pull request guidelines

- Use a clear title and describe what changed and why.
- Link the related issue if there is one.
- Include screenshots for UI changes and metrics for model changes.
- Do not include secrets, large binary files or generated caches.

## Reporting issues

Include steps to reproduce, expected vs actual behaviour, environment details and relevant logs or screenshots.
