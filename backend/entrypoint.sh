#!/bin/bash
echo "⏳ Waiting for database to be ready..."
sleep 15

export FLASK_ENV=development

echo "🚀 Running database migrations..."
flask db upgrade

# echo "🌱 Seeding test data..."
# python seed_data.py

echo "✅ Starting Flask app..."
exec python app.py
