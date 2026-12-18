from fastapi import FastAPI 
import duckdb
from pydantic import BaseModel
import csv 
from fastapi.middleware.cors import CORSMiddleware
import os

if not os.path.exists("daily_log.csv"):
    with open("daily_log.csv", mode="w", newline="") as f:
        csv.writer(f).writerow(["log_id", "date", "subject_id", "topic_studied", "mins_spent", "concept_still_unclear"])

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ROUTE TO ACCEPT NEW ENTRIES

class StudyLog(BaseModel):
    date: str
    subject_id: int
    topic_studied: str
    mins_spent: int
    concept_still_unclear: str | None = None
    

# CREATING ROUTES 

@app.get("/subjects")
def root():
    return duckdb.sql("SELECT * FROM read_csv_auto('subjects.csv')").fetchall()

@app.get("/logs")
def get_logs():
    return duckdb.sql("""
        SELECT 
        subs.subject_id AS id,
        subs.subject_name AS name,
        logs.date,
        logs.topic_studied,
        logs.concept_still_unclear AS review,
        ROUND(logs.mins_spent / 60.0, 1) AS hrs_decimal
    FROM
        read_csv_auto('subjects.csv') AS subs
    LEFT JOIN read_csv_auto('daily_log.csv') AS logs
        ON subs.subject_id = logs.subject_id    
""").fetchall()


@app.post("/logs")
def add_log(entry: StudyLog): 
    next_id = duckdb.sql("SELECT COALESCE(MAX(log_id), 0) + 1 FROM read_csv_auto('daily_log.csv')").fetchall()[0][0]   
    with open("daily_log.csv", mode="a", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([next_id, entry.date,entry.subject_id, entry.topic_studied,
                         entry.mins_spent, entry.concept_still_unclear])
    return {"status": "saved", "entry": entry}
    