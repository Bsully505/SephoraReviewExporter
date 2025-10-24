FROM debian:stable-slim

# Install Python and venv support
RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    python3-venv \
 && apt-get clean \
 && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy files
COPY requirements.txt .
COPY Test2.py .
COPY .env .
# Create virtual environment and install dependencies
RUN python3 -m venv /app/venv \
 && /app/venv/bin/pip install --upgrade pip \
 && /app/venv/bin/pip install -r requirements.txt

# Set default command to run your script
CMD ["/app/venv/bin/python", "Test2.py", ">", "output.log", "2>&1"]