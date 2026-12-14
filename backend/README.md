---
title: Sentinel AI API
emoji: 🛡️
colorFrom: blue
colorTo: indigo
sdk: gradio
app_file: app.py
pinned: false
---

# Sentinel AI — Backend API

FastAPI + Gradio backend for multimodal phishing, scam, URL, email, phone, QR code, and OCR screenshot analysis.

## Endpoints

- `GET /` — API status
- `GET /ui` — Interactive Gradio test UI
- `GET /health` — Health check and ML model status
- `GET /docs` — Interactive Swagger API docs
- `POST /api/scan` — Unified text / URL / email / phone / image (OCR + QR) scanner
