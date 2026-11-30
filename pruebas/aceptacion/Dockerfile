FROM mcr.microsoft.com/playwright/python:v1.57.0-noble
ENV PIP_BREAK_SYSTEM_PACKAGES=1 PYTHONUNBUFFERED=1 TZ=America/Santiago
COPY requisitos.txt /tmp/requisitos.txt
RUN pip install --no-cache-dir -r /tmp/requisitos.txt
WORKDIR /app
