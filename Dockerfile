
FROM python:3.13-slim

# Prevent Python from creating unnecessary files
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set working directory inside the container
WORKDIR /app

# Install API dependencies and create a non-root user
COPY requirements-api.txt .
RUN pip install --no-cache-dir -r requirements-api.txt \
    && addgroup --system app \
    && adduser --system --ingroup app app

# Copy application source code and trained model
COPY --chown=app:app src/ ./src/
COPY --chown=app:app models/ ./models/

# Run the application as a non-root user
USER app

# Expose API port
EXPOSE 8000

# Start FastAPI using Uvicorn
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
