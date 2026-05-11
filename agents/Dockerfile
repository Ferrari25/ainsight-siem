FROM python:3.11-slim

WORKDIR /app

COPY app.py .
COPY templates/ ./templates/

RUN pip install --no-cache-dir flask redis

CMD ["python", "app.py"]