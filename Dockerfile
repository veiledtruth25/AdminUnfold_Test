# Gunakan image Python
FROM python:3.12-slim

WORKDIR /app

# Install dependencies sistem (build-essential jika perlu)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Copy dan install Python dependencies
COPY requirements.txt /requirements.txt
RUN pip install --no-cache-dir -r /requirements.txt

# Copy seluruh project dan scripts
COPY app /app
COPY scripts /scripts

# Jalankan CMD default
CMD bash -c "\
    until pg_isready -h \$DB_HOST -p \$DB_PORT -U \$DB_USER; do \
    echo 'Waiting for database...'; \
    sleep 2; \
    done; \
    echo 'Database ready, running migrations...'; \
    python manage.py makemigrations --noinput && \
    python manage.py migrate --noinput && \
    python manage.py shell < /scripts/create_superuser.py && \
    python manage.py runserver 0.0.0.0:8000"

