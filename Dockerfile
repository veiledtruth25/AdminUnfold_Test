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

# Jalankan startup dengan shell redirect method (consistent)
CMD bash -c "\
    echo '=========================================='; \
    echo 'Django Startup Script'; \
    echo '=========================================='; \
    echo ''; \
    echo '=== Waiting for database ==='; \
    until pg_isready -h \$DB_HOST -p \$DB_PORT -U \$DB_USER; do \
        echo 'Database not ready, waiting...'; \
        sleep 2; \
    done; \
    echo '✅ Database is ready'; \
    echo ''; \
    echo '=== Running migrations ==='; \
    python manage.py makemigrations --noinput; \
    python manage.py migrate --noinput; \
    echo '✅ Migrations completed'; \
    echo ''; \
    echo '=== Creating superuser ==='; \
    python manage.py shell < /scripts/create_superuser.py; \
    echo ''; \
    echo '=== Setting up sample data ==='; \
    python manage.py shell < /scripts/setup_sample_data.py; \
    echo ''; \
    echo '=========================================='; \
    echo 'Starting Django Development Server'; \
    echo '=========================================='; \
    echo ''; \
    python manage.py runserver 0.0.0.0:8000"
