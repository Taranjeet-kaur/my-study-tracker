# My Study Tracker

A lightweight, full-stack study and work logging web app built using a **Data-First** approach—starting from raw CSV storage and SQL analytics, wiring up a Python REST API, and connecting it to a simple, interactive HTML/JavaScript interface.

---

## Why I Built This

Instead of learning isolated syntax from tutorials, I wanted to build an end-to-end system where I could see every layer talk to each other—and use it daily to log my own study sessions, track unclear concepts, and measure hours invested across subjects.

---

## How It Works (Architecture)

Data flows through three simple layers:

```text
[ HTML Form & Table ]  <--->  [ FastAPI (Python) ]  <--->  [ DuckDB + CSV Files ]
     (Frontend)                  (REST API)               (Storage & SQL Engine)
```

1. **Storage & Data Modeling (`CSV` + `DuckDB`):**
   - `subjects.csv` acts as a **Dimension Table** storing static subject details (`subject_id`, `subject_name`, `target_hrs_per_day`).
   - `daily_log.csv` acts as a **Fact Table** recording daily study sessions (`log_id`, `date`, `subject_id`, `topic_studied`, `mins_spent`, `concept_still_unclear`).
   - Queries are prototyped in `.sql` files inside VS Code using DuckDB and then embedded directly into the backend.
2. **Backend API (`FastAPI` + `Pydantic`):**
   - **`GET /subjects`** — Fetches the list of available subjects.
   - **`GET /logs`** — Runs a live DuckDB `LEFT JOIN` between `subjects.csv` and `daily_log.csv`, converts minutes into rounded decimal hours, and returns JSON.
   - **`POST /logs`** — Validates incoming form submissions using Pydantic (`BaseModel`), auto-generates the next consecutive `log_id` via `COALESCE(MAX(log_id), 0) + 1`, and appends the new entry to `daily_log.csv`.
3. **Frontend (`HTML` + `Vanilla JavaScript`):**
   - Uses a clean HTML `<form>` and JavaScript `fetch()` to submit new study logs without page reloads.
   - Dynamically renders the joined SQL results into an HTML `<table>`.

---

## Tech Stack

- **Database & Query Engine:** DuckDB, CSV (Star Schema)
- **Backend & Validation:** Python 3, FastAPI, Pydantic, Uvicorn
- **Frontend:** HTML5, Vanilla JavaScript (`fetch` API)

---

## How to Run It Locally

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPO_URL>
cd my-study-tracker
```

### 2. Install Python dependencies

```bash
pip install fastapi uvicorn duckdb pydantic
```

### 3. Start the FastAPI backend server

```bash
python -m uvicorn main:app --reload
```

- Your API will run at `http://127.0.0.1:8000`
- Interactive API docs are available at `http://127.0.0`

### 4. Open the Frontend

Open `index.html` in your browser (or use the **Live Server** extension in VS Code) to log new study sessions and load your live table.

---

## Learning Notes

Detailed line-by-line explanations of how DuckDB, FastAPI, CORS, Pydantic, and `FormData` work under the hood are documented in [`NOTES.md`](./NOTES.md).
