FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir --timeout 120 Flask
COPY app.py .
COPY templates ./templates
CMD ["flask", "--app", "app", "run", "--host=0.0.0.0", "--port=5000"]