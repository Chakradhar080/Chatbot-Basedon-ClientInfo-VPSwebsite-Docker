# Use Python 3.11 slim image as base
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV MONGODB_URL=mongodb://mongo:27017/vps_mcp_db

# Install system dependencies
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        gcc \
        g++ \
        build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements file
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Make sure scripts are properly copied
COPY scripts/ /app/scripts/
RUN chmod +x /app/scripts/insert_dummy_data.py

# The frontend files are served by a separate nginx container

# Expose ports
EXPOSE 8000 8001

# Install dumb-init to handle signals properly
RUN apt-get update && apt-get install -y --no-install-recommends wget && \
    wget -O /usr/local/bin/dumb-init https://github.com/Yelp/dumb-init/releases/download/v1.2.5/dumb-init_1.2.5_x86_64 && \
    chmod +x /usr/local/bin/dumb-init && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

# Use dumb-init as the entrypoint
ENTRYPOINT ["dumb-init", "--"]

# Default command
CMD ["sh", "-c", "python -c 'import scripts.insert_dummy_data; scripts.insert_dummy_data.insert_dummy_data()' && python start_servers.py"]