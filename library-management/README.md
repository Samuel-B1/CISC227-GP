# Library Management System (LMS)

A small Flask REST API for tracking books, members, and loans. Data is stored
**in memory** (plain Python objects, no database) and is reset every time the
app restarts — this project is meant to run before you've covered databases.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run.py
```

The API runs at `http://127.0.0.1:5000`.

## Web UI

Open `http://127.0.0.1:5000/` in a browser for a basic HTML front end (plain
forms and tables, no JavaScript) to add/delete books and members, and check
books in/out:

| Page | Path |
|---|---|
| Home | `/` |
| Books | `/ui/books` |
| Members | `/ui/members` |
| Loans | `/ui/loans` |

This UI is separate from the JSON API below — it's there so you can see the
app working without a REST client, and calls the same in-memory store.

## Entities

- **Book**: `id, title, author, isbn, total_copies, available_copies`
- **Member**: `id, name, email, membership_date`
- **Loan**: `id, book_id, member_id, loan_date, due_date, return_date`

## JSON API Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/books` | List all books |
| POST | `/books` | Create a book |
| GET | `/books/<id>` | Get one book |
| PUT | `/books/<id>` | Update a book |
| DELETE | `/books/<id>` | Delete a book |
| GET | `/members` | List all members |
| POST | `/members` | Create a member |
| GET | `/members/<id>` | Get one member |
| PUT | `/members/<id>` | Update a member |
| DELETE | `/members/<id>` | Delete a member |
| POST | `/loans` | Check out a book (`book_id`, `member_id`). Both IDs must exist; returns HTTP 404 if the book or member is not found. Returns HTTP 409 if the book has no available copies (`available_copies` is 0); no loan is recorded and `available_copies` never goes below 0. || PUT | `/loans/<id>/return` | Return a loaned book |
| GET | `/loans?member_id=&book_id=` | Look up loans |

## Tests

### Unit and Integration Tests

Run the existing tests with code coverage:

```bash
python -m pytest -v --ignore=tests/e2e --cov=app --cov-report=term-missing --cov-fail-under=90
```

### End-to-End (E2E) Tests

Install the required dependencies and Playwright browser:

```bash
python -m pip install -r requirements.txt
python -m playwright install chromium
```

Start the Flask application in one terminal:

```bash
python run.py
```

In a separate terminal, run the E2E tests:

```bash
python -m pytest tests/e2e -v --headed
```

The E2E tests cover:
- Adding a member successfully.
- Adding a book successfully.
- Attempting to check out an unavailable book.
- Attempting to check out a nonexistent book.

### Docker

Ensure Docker Desktop is installed and running.

Build the Docker image:

```bash
docker build -t cisc327-a4 .
```

Run the Docker container:

```bash
docker run --rm -p 5000:5000 cisc327-a4
```

Open http://127.0.0.1:5000/ in a web browser.

With the Docker container running, execute the E2E tests
from a separate terminal:

```bash
python -m pytest tests/e2e -v --headed
```

Stop the container using Ctrl+C.

### Continuous Integration

GitHub Actions automatically runs the existing tests
with a minimum code coverage requirement of 90%,
installs Chromium, starts the Flask application,
and executes the E2E tests.