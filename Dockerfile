# Use a slim Python image to save space on your Latitude
FROM python:3.10-slim

# Set the working directory inside the container
WORKDIR /app

# Copy the requirements first (optimizes Docker caching)
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of your project (app.py, Sources, fine_tuning, etc.)
COPY . .

# Expose the port FastAPI runs on
EXPOSE 8000

# Command to run the app
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]