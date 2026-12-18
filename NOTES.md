# NOTES

## FOR JS SCRIPT IN index.html

```html
<html lang="en">

<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Document</title>
</head>

<body>
    <h1>
        My Study Tracker
    </h1>
    <form action="" id="user-log">

        <input type="date" name="date" id="date"><br>

        <!-- <label for="select-subject-options">choose a subject</label> -->

        <select name="subject_id" id="subject-select">
            <option value="">please choose a subject</option>
            <option value="1">Data Engineering</option>
            <option value="2">Math-Algebra</option>
            <option value="3">Physics</option>
        </select><br>

        <input type="text" name="topic_studied" placeholder="enter topic studied" id="topic-studied"><br>

        <input type="number" name="mins_spent" placeholder="enter minutes spent" id="mins-spent"><br>

        <input type="text" name="concept_still_unclear" id="doubts" placeholder="enter unclear concepts"><br>
    </form>
    <br>

    <button onclick="saveLog(event)">Save</button>

    <button onclick="loadLogs()">
        Load My Logs
    </button>
    <!-- <ul id="log-list"></ul> -->

    <table border="1">
        <thead>
            <tr>
                <th>ID</th>
                <th>Subject</th>
                <th>Date</th>
                <th>Topic Studied</th>
                <th>Review / Doubts</th>
                <th>Hours</th>
            </tr>
        <tbody id="log-body"></tbody>
        </thead>
    </table>

</body>
<script>
    async function loadLogs() {
        const response = await fetch("http://127.0.0.1:8000/logs"); //async-await makes sure that javascript knows that this function is allowed to pause until fastapi answers
        const data = await response.json();
        document.getElementById("log-body").innerHTML = ""; // to make sure that every time we click on Load My Logs button
        // which triggers loadLogs() method - clear the previous response from the previous trigger and start anew response
        // instead of fetching and showing the response multiple times
        for (let row of data) {
            document.getElementById("log-body").innerHTML += `
            <tr>
                <td>${row[0]}</td>
                <td>${row[1]}</td>
                <td>${row[2]}</td>
                <td>${row[3]}</td>
                <td>${row[4] ?? ""}</td>
                <td>${row[5]}</td>
            </tr>`;
            // document.getElementById("log-list") grabs <ul id="log-list"></ul>
            // HTML tag on webpage. setting .innerHTML += ... injects a new <li>...</li>
            // bullet point inside that <ul> tag so it appears on the screen.
        }
    }

    const form = document.getElementById("user-log");

    async function saveLog(event) {
        //had an error saying undefined.preventDefault()
        // reason: event was passed here in script but not in the function i called in html button
        event.preventDefault();

        const logData = new FormData(form);
        const data = Object.fromEntries(logData);
        try {
            const response = await fetch("http://127.0.0.1:8000/logs", {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(data),
            });

            if (!response.ok) throw new Error('Network response was not ok')
        } catch (error) {
            console.error('Error Saving Log:', error);
        }
    }

</script>

</html>
```

## NOTES FOR PYTHON SCRIPT IN main.py

```py
from fastapi import FastAPI
import duckdb
from pydantic import BaseModel
import csv
from fastapi.middleware.cors import CORSMiddleware
# CORS (Cross-Origin Resource Sharing) - a browser security
# mechanism that allows a server which external websites (Origins) are permitted to access its resources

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
    # the | None = None makes the review note optional

    # hours_done: float
    # this was an experimental change which revealed
    # that a param in class StudyLog() will accept the argument in pydantic
    # but will never write it down in db (csv).
    # for that to happen add that same param in csv.writer and writerow([]) alongside other params
    # and lastly write it in CSV header row



# CREATING ROUTES - routes are used to define the different
# URLs that your app should response to.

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
    # entry is just a variable and object of StudyLog, it's to check that every param passed to
    # add_log() matches the Type of data user is giving as input
    # if someone sends text for a param that is int - it is rejected

    next_id = duckdb.sql("SELECT COALESCE(MAX(log_id), 0) + 1 FROM read_csv_auto('daily_log.csv')").fetchall()[0][0]
    # fetchall() returns a list containing one row tuple: [(9,)].
    # The first [0] grabs that first row (9,).
    # The second [0] grabs the first value inside that row: 9.

    with open("daily_log.csv", mode="a", newline="") as file:
        # open(...) opens the CSV file on disk
        # mode-"a" means to append. !do not write "w" - it deletes the CSV content.
        # newline prevents extra blank line b/w every row
        # ...as file is also a temporary variable to store the opened file
        # with- block guarantees Python automatically saves and closes file the moment the indented code finishes (even if an error happens)
        writer = csv.writer(file)
        # writer() is a tool from python's csv module. it works like a pen being aimed at the opened file
        writer.writerow([next_id, entry.date,entry.subject_id, entry.topic_studied,
                         entry.mins_spent, entry.concept_still_unclear])
        # writerow(...) tells that pen: "Take this Python list `` of 6 values, put commas between them (and quotes around any
        #  text that has commas inside it),
        # and write them as one single row at the bottom of file."
    return {"status": "saved", "entry": entry}
        # it sends a JSON receipt back to the browser/user so they know the save worked
```
