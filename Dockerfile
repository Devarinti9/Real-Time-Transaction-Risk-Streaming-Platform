FROM python:3.12-slim
WORKDIR /app
COPY requirements-streaming.txt .
RUN pip install --no-cache-dir -r requirements-streaming.txt
COPY . .
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
