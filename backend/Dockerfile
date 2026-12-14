FROM python:3.11-slim

# Set up non-root user (required by Hugging Face Spaces)
RUN useradd -m -u 1000 user

ENV HOME=/home/user \
    PATH=/home/user/.local/bin:$PATH \
    PYTHONUNBUFFERED=1 \
    OMP_THREAD_LIMIT=1

WORKDIR /app

# Install system dependencies (Tesseract OCR + QR code reader + OpenCV runtime)
RUN apt-get update && apt-get install -y --no-install-recommends \
    tesseract-ocr \
    tesseract-ocr-eng \
    libzbar0 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python packages
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend code with proper ownership
COPY --chown=user:user . .

RUN chown -R user:user /app
USER user

# Hugging Face Spaces routes traffic to port 7860 by default
EXPOSE 7860

CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT:-7860}"]
