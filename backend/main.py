import csv
import io
from datetime import date, datetime
from typing import Literal, get_args

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from database import create_table, get_connection

Status = Literal["Applied", "Interview", "Offer", "Rejected"]


class Application(BaseModel):
    company: str = Field(min_length=1)
    role: str = Field(min_length=1)
    applied_on: date
    status: Status = "Applied"


class CsvFile(BaseModel):
    text: str


def parse_date(value):
    """Accept 2026-12-23, 23-12-2026 or 23/12/2026."""
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y"):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            pass
    return None


app = FastAPI(title="Job Application Tracker")
# Allow the React dev server to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)
create_table()


def run(sql, params=()):
    """Run one query, save changes, return (rows, cursor)."""
    conn = get_connection()
    cursor = conn.execute(sql, params)
    rows = [dict(r) for r in cursor.fetchall()]
    conn.commit()
    conn.close()
    return rows, cursor


@app.get("/applications")
def list_applications():
    return run("SELECT * FROM applications ORDER BY applied_on DESC, id DESC")[0]


@app.get("/summary")
def summary():
    rows = run("SELECT status, COUNT(*) AS total FROM applications GROUP BY status")[0]
    return {r["status"]: r["total"] for r in rows}


@app.post("/applications", status_code=201)
def add_application(item: Application):
    _, cursor = run(
        "INSERT INTO applications (company, role, applied_on, status) VALUES (?, ?, ?, ?)",
        (item.company, item.role, item.applied_on.isoformat(), item.status),
    )
    return {"id": cursor.lastrowid}


@app.post("/import")
def import_csv(file: CsvFile):
    reader = csv.DictReader(io.StringIO(file.text.lstrip("\ufeff")))
    headers = [h.strip().lower() for h in reader.fieldnames or []]
    if not {"company", "role", "applied_on"} <= set(headers):
        raise HTTPException(400, "CSV needs these headings: company, role, applied_on")
    reader.fieldnames = headers

    added = skipped = 0
    for row in reader:
        company = (row.get("company") or "").strip()
        role = (row.get("role") or "").strip()
        applied_on = parse_date((row.get("applied_on") or "").strip())
        status = (row.get("status") or "").strip().title() or "Applied"
        if not company or not role or not applied_on or status not in get_args(Status):
            skipped += 1  # incomplete or invalid row
            continue
        values = (company, role, applied_on.isoformat())
        if run("SELECT id FROM applications WHERE company=? AND role=? AND applied_on=?", values)[0]:
            skipped += 1  # already saved
            continue
        run("INSERT INTO applications (company, role, applied_on, status) VALUES (?, ?, ?, ?)",
            (*values, status))
        added += 1
    return {"added": added, "skipped": skipped}


@app.put("/applications/{app_id}")
def update_application(app_id: int, item: Application):
    _, cursor = run(
        "UPDATE applications SET company=?, role=?, applied_on=?, status=? WHERE id=?",
        (item.company, item.role, item.applied_on.isoformat(), item.status, app_id),
    )
    if cursor.rowcount == 0:
        raise HTTPException(404, "Application not found")
    return {"id": app_id}


@app.delete("/applications/{app_id}")
def delete_application(app_id: int):
    _, cursor = run("DELETE FROM applications WHERE id=?", (app_id,))
    if cursor.rowcount == 0:
        raise HTTPException(404, "Application not found")
    return {"deleted": app_id}
