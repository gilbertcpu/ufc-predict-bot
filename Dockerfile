FROM python:3.11-slim

# Python tidak menulis file .pyc dan log langsung tampil (tanpa buffer)
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Install dependensi dulu, supaya layer ini di-cache selama requirements.txt tidak berubah
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && pip uninstall -y setuptools

# Baru salin kode aplikasi
COPY ufcbot/ ufcbot/

# Jalankan sebagai user biasa, bukan root
RUN useradd --create-home --uid 10001 bot
USER bot

CMD ["python", "-m", "ufcbot.bot"]