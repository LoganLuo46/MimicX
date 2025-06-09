
# Full‑Stack Project – Setup & Usage Guide

## 🚀 Quick Start (Docker Compose)

```bash
# from the repository root
docker compose up --build          # build + start db + backend + frontend
```

| Service            | URL                          |
|--------------------|------------------------------|
| React + NGINX      | <http://localhost:3000>      |
| Flask API          | <http://localhost:5050>      |


Stop everything:

```bash
docker compose down
```

---

### Need fake data? Seeding (manual) 

```bash
# while the compose stack is running
docker compose exec backend python seed_data.py
```

### If you want to run things manually, and start postgresql in your own computer
## 🛠 Back‑End (Flask)

```bash
# optional native run (outside Docker)
cd backend
pip install -r requirements.txt
flask run --host 0.0.0.0 --port 5050
```

---

## 🔗 Example API Calls

```bash
# Register
curl -X POST http://localhost:5050/register \
     -H "Content-Type: application/json" \
     -d '{"username":"demo","password":"pass"}'

# Login
curl -X POST http://localhost:5050/login \
     -H "Content-Type: application/json" \
     -d '{"username":"demo","password":"pass"}'
```

---
## 💻 Front‑End (React + Vite)

```bash
cd frontend
npm install
npm run dev          # http://localhost:5173
```

---

### ✅ Testing Commands
Integration test
```bash
docker compose exec backend python -m pytest tests/integration/ -v --cov=. --cov-report=term-missing
```

| Target          | Command                                     |
|-----------------|---------------------------------------------|
| Back‑end tests  | `cd backend && make test`                                 |
| Back‑end cover  | `cd backend && make coverage` / `make coverage-html`      |
| Front‑end tests | `cd frontend && npm test`                   |
| FE coverage     | `cd frontend && npm run test:coverage`      |

---