# Use official lightweight Python image
FROM python:3.11-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PORT=8080

# Set working directory
WORKDIR /app

# Copy and install Python requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source code
COPY . .

# Expose port (default for Cloud Run is 8080)
EXPOSE 8080

# Run the web service on container startup
CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT}"]
