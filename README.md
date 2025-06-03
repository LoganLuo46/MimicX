# Twitter API

A Flask-based social media API that supports user authentication, posting, following, and blocking functionalities.

## Authors
- Shao Jin
- Liming Luo

## Features
- User authentication (register/login)
- Post creation and management
- Follow/unfollow users
- Block/unblock users
- Feed pagination
- JWT-based authentication

## Prerequisites
- Python 3.9+
- Docker and Docker Compose
- pip (Python package manager)

## Setup and Installation

## Backend:
```bash
cd backend
```

### 1. Database Setup
Start the PostgreSQL database using Docker:
```bash
docker compose up -d
```

### 2. Python Dependencies
Install the required Python packages:
```bash
pip install -r requirements.txt
```

### 3. Initialize Database
For first-time setup, initialize the database schema:
```python
python
>>> from app import create_app
>>> from extensions import db
>>> from models import user
>>> app = create_app()
>>> with app.app_context():
...     db.create_all()
```
### 4. Seed the Database with Sample Data
The project includes a script to populate the database with fake data (25 profiles, 200 tweets, etc.).
```bash
python seed_data.py
```

### 5. Run the Application
Start the Flask application:
```bash
python app.py
```

## API Usage Examples

### Register a New User
```bash
curl -X POST http://127.0.0.1:5000/register \
  -H "Content-Type: application/json" \
  -d '{"username": "testuser", "password": "password123"}'
```

### Login
```bash
curl -X POST http://127.0.0.1:5000/login \
  -H "Content-Type: application/json" \
  -d '{"username": "testuser", "password": "password123"}'
```

## Testing

### Run Basic Tests
```bash
make test
```

### Run Tests with Coverage
```bash
make coverage
```

### Generate Coverage HTML Report
```bash
make coverage-html
```

## frontend:
1. **go to frontend folder**:
  ```bash
   cd frontend
   ```
2. **Install dependencies**:
   ```bash
   npm install
   ```

3. **Start the development server**:
   ```bash
   npm run dev
   ```
   The app will be available at the local URL shown in your terminal (usually http://localhost:5173).

4. **test**:
   ```bash
   npm test
   ```
   The app will test all the tests.

   ```bash
   npm run test:coverage
   ```
   The app will generate test report.