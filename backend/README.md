---
title: Sentinel AI API
emoji: 🛡️
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 7860
pinned: false
---

# Sentinel AI — Backend API

FastAPI backend for multimodal phishing, scam, URL, email, phone, QR code, and OCR screenshot analysis.

## Endpoints

- `GET /` — API status
- `GET /health` — Health check and ML model status
- `GET /docs` — Interactive Swagger UI
- `POST /api/scan` — Unified text / URL / email / phone / image (OCR + QR) scanner
