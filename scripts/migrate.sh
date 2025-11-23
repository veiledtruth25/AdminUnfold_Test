#!/bin/bash

# Script untuk menjalankan migration
echo "=== Running Database Migrations ==="

cd /app

echo "Step 1: Making migrations..."
python manage.py makemigrations

echo "Step 2: Applying migrations..."
python manage.py migrate

echo "=== Migration Complete ==="
