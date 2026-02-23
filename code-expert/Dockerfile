FROM python:3.11-slim

WORKDIR /app

# Install system dependencies for ChromaDB and networking
RUN apt-get update
RUN apt-get install -y \
    build-essential \
    curl
#    software-properties-common
RUN rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

# Required for ChromaDB compatibility on some Linux distros
#ENV LD_PRELOAD=/usr/local/lib/python3.11/site-packages/pysqlite3/_sqlite3.so

# Expose the port Streamlit runs on
EXPOSE 8501

# This allows streamlit to run inside a container without crashing
ENTRYPOINT ["python", "-m", "streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]