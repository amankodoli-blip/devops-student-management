FROM python:3.12-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app/ ./app/
EXPOSE 5000
ENV DATABASE_PATH=/app/data/students.db
RUN mkdir -p /app/data
CMD ["gunicorn", "--chdir", "app", "--bind", "0.0.0.0:5000", "app:app"]
