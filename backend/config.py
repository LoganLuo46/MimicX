import os
SQLALCHEMY_DATABASE_URI = os.getenv(
    "DATABASE_URL", "postgresql://myuser:mypassword@localhost:5432/mydatabase"
)
SQLALCHEMY_TRACK_MODIFICATIONS = False
JWT_SECRET_KEY = "your-super-secret-key"
SECRET_KEY = "flask-session-super-secret-key"
