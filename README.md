# CodeCraftHub

CodeCraftHub is a Flask REST API for tracking online courses. Each course has a target completion date and a status. The API saves changes in `data/courses.json` so you can stop the server and pick up where you left off.

## Run locally on Windows

These commands use **Command Prompt (cmd.exe)**. You’ll need Git, Python with pip, and curl. The project was tested on Windows 11 with Python 3.14.

If you already have the repository, open Command Prompt in the folder containing `app.py`. Otherwise, clone it first.

```cmd
git clone https://github.com/jamesl-github/codecrafthub.git
cd codecrafthub
```

Create a virtual environment once, then activate it and install the dependencies.

```cmd
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python app.py
```

Keep this window open. When Flask displays `Running on http://127.0.0.1:5000`, open a second Command Prompt and run the following command.

```cmd
curl http://localhost:5000/api/courses
```

An empty course list returns `[]`. You can also [view the course list in a browser](http://localhost:5000/api/courses) while the server is running.

The app runs in debug mode for local development. Press **Ctrl+C** in the server window to stop it.

## API reference

| Method | Path | Action | Success |
| --- | --- | --- | --- |
| POST | `/api/courses` | Create a course | 201 Created |
| GET | `/api/courses` | Return an array of all courses | 200 OK |
| GET | `/api/courses/{id}` | Return one course | 200 OK |
| PUT | `/api/courses/{id}` | Replace all four editable fields | 200 OK |
| PATCH | `/api/courses/{id}` | Update selected fields | 200 OK |
| DELETE | `/api/courses/{id}` | Delete a course | 200 OK |

Send request bodies as `application/json`. POST and PUT require all four fields below. PATCH accepts a subset. The server assigns the integer `id` when it creates a course.

| Field | Expected value |
| --- | --- |
| `name` | Course title as a string |
| `description` | Course description as a string |
| `target_completion_date` | Calendar date in `YYYY-MM-DD` format |
| `status` | `Not Started`, `In Progress`, or `Completed` |

## Test a course from start to finish

Run each command on one line in the second Command Prompt. The examples assume the new course receives ID `1`. If the response shows a different ID, use it in every subsequent URL so you only modify the test course.

### 1. Create a course

```cmd
curl -X POST http://localhost:5000/api/courses -H "Content-Type: application/json" -d "{\"name\":\"Python Basics\",\"description\":\"Learn Python fundamentals\",\"target_completion_date\":\"2027-12-31\",\"status\":\"Not Started\"}"
```

The response contains the saved course.

```json
{
  "id": 1,
  "name": "Python Basics",
  "description": "Learn Python fundamentals",
  "target_completion_date": "2027-12-31",
  "status": "Not Started"
}
```

### 2. Compare the list with a single course

```cmd
curl http://localhost:5000/api/courses
curl http://localhost:5000/api/courses/1
```

The first request returns an array, even when only one course exists. The second returns a single JSON object.

### 3. Replace the course with PUT

Include all four fields, even when only the status changes.

```cmd
curl -X PUT http://localhost:5000/api/courses/1 -H "Content-Type: application/json" -d "{\"name\":\"Python Basics\",\"description\":\"Learn Python fundamentals\",\"target_completion_date\":\"2027-12-31\",\"status\":\"In Progress\"}"
```

### 4. Change only the status with PATCH

```cmd
curl -X PATCH http://localhost:5000/api/courses/1 -H "Content-Type: application/json" -d "{\"status\":\"Completed\"}"
```

The response should show `Completed` and preserve the other fields.

### 5. Verify that changes persist

In the first window, press **Ctrl+C** and run `python app.py` again. Once Flask restarts, run this in the second window.

```cmd
curl http://localhost:5000/api/courses/1
```

The status should still be `Completed`.

### 6. Delete the test course and verify the result

```cmd
curl -X DELETE http://localhost:5000/api/courses/1
curl -i http://localhost:5000/api/courses/1
```

DELETE returns `{"message":"Course deleted successfully"}`. The final GET should return **404 Not Found** with `{"error":"Course not found"}`. The `-i` option displays the HTTP status and headers.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| `No module named 'flask'` | Activate the virtual environment and run `python -m pip install -r requirements.txt`. |
| `Request body must contain JSON` | Use Command Prompt and paste the entire command on one line, including the content type and escaped quotes. |
| `Missing fields: target_completion_date` | Use the exact key `target_completion_date`. For a status-only update, use PATCH. |
| `JSONDecodeError` in `read_courses()` | Check `data/courses.json`. If the file is blank, save `[]` in it. If it contains records, back it up before repairing the JSON. |
| The course list unexpectedly appears empty | Start Flask from the project root. The data path is relative to the working directory. |

If the data file is missing, the API starts with an empty list and creates the file on the first successful write. The repository tracks this file, so review its contents before pushing changes to a public repository.
