# 1. Utilize a standard Python base image
FROM python:3.9-slim

# Set the working directory inside the container
WORKDIR /app

# 2. Install necessary dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 3. Copy the application code and required data files
COPY run.py .
COPY config.yaml .
COPY data.csv .

# 4. Configure the job to execute automatically upon container startup
CMD ["python", "run.py", "--input", "data.csv", "--config", "config.yaml", "--output", "metrics.json", "--log-file", "run.log"]