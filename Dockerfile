# Base image - official Python 3.12 slim (lightweight)
FROM python:3.12-slim

# Set working directory inside container
WORKDIR /app

# Copy requirements first (layer caching - faster rebuilds)
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy all project files into container
COPY . .

# Expose port 8000
EXPOSE 8000

# Command to run when container starts
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
