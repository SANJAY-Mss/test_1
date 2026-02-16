#!/bin/bash
# Production startup script

# Create logs directory
mkdir -p logs

# Activate virtual environment
source venv/bin/activate

# Run database migrations
echo "Running database migrations..."
flask db upgrade

# Start Gunicorn
echo "Starting Gunicorn server..."
gunicorn -c gunicorn.conf.py "backend.app:create_app()"
