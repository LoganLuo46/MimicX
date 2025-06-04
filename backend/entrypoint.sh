#!/bin/bash
echo "⏳ Waiting for database to be ready..."
sleep 3

echo "🚀 Running database migrations..."
flask db upgrade

# echo "🌱 Seeding test data..."
# python seed_data.py

echo "✅ Starting Flask app..."
exec flask run --host=0.0.0.0 --port=${FLASK_RUN_PORT:-5000}

