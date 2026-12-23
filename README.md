# Job Application Tracker

Track job applications and their status.

**Tech:** Python (FastAPI), SQLite, React (Vite)

## Screenshot
<img width="1167" height="705" alt="image" src="https://github.com/user-attachments/assets/0edfe72b-36ab-43c4-a580-d120794a648f" />


## Features
- Add and delete applications
- Change status: Applied, Interview, Offer, Rejected
- Filter by status with counts
- Import applications from a CSV file (see sample.csv)

## Requirements
Python 3.10+ and Node.js 20+

## Run on Windows
Terminal 1 (backend):

    cd backend
    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    uvicorn main:app --reload

Terminal 2 (frontend):

    cd frontend
    npm install
    npm run dev

Open http://localhost:5173. API docs: http://localhost:8000/docs

## API
| Method | Path | Purpose |
|---|---|---|
| GET | /applications | List all |
| POST | /applications | Add |
| POST | /import | Import CSV text |
| PUT | /applications/{id} | Update |
| DELETE | /applications/{id} | Delete |
| GET | /summary | Count by status |
