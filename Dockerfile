FROM python:3.11-slim-bullseye

WORKDIR /app

# Non-interactive APT
ENV DEBIAN_FRONTEND=noninteractive

# Install minimal system deps required for building wheels and PostgreSQL client
RUN apt-get update \
	&& apt-get install -y --no-install-recommends \
	   build-essential \
	   libpq-dev \
	   git \
	   ca-certificates \
	&& rm -rf /var/lib/apt/lists/*

# Copy project files early for caching requirements install
COPY . /app

# Install python deps
RUN pip install --upgrade pip setuptools wheel \
	&& pip install -r requirements.txt \
	&& pip cache purge

# Ensure src package is importable
ENV PYTHONPATH=/app

# Expose Streamlit default port
EXPOSE 8501

# Run Streamlit app
CMD ["streamlit", "run", "src/app_streamlit.py", "--server.port", "8501", "--server.address", "0.0.0.0"]