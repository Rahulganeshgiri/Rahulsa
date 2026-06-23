# Tasks CRUD App (FastAPI + Azure SQL)

A simple CRUD application built with FastAPI, backed by an Azure SQL Database,
with a plain HTML/JS frontend. Designed to be deployed on an Azure VM.

## Stack
- **Backend**: FastAPI (Python)
- **Database**: Azure SQL Database (via `pyodbc`)
- **Frontend**: Vanilla HTML/CSS/JS (served as static files by FastAPI)

## Project structure
```
crud-app/
├── main.py            # FastAPI app + REST endpoints
├── database.py        # Azure SQL connection logic + table creation
├── models.py           # Pydantic request/response schemas
├── static/
│   └── index.html      # Frontend UI
├── requirements.txt
├── .env.example        # Template for DB credentials (copy to .env)
└── .gitignore
```

## Setup

1. Clone the repo:
   ```bash
   git clone <your-repo-url>
   cd crud-app
   ```

2. Create a virtual environment and install dependencies:
   ```bash
   python3 -m venv venv
   source venv/bin/activate   # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env` and fill in your real Azure SQL credentials:
   ```bash
   cp .env.example .env
   ```
   ```
   DB_SERVER=your-sql-server-name.database.windows.net
   DB_NAME=cruddb
   DB_USER=sqladmin
   DB_PASSWORD=YourStrongP@ssw0rd123!
   DB_DRIVER={ODBC Driver 18 for SQL Server}
   ```

4. Run the app locally:
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   ```

5. Visit `http://localhost:8000` in your browser.

## API Endpoints

| Method | Endpoint | Description |
|--------|---------------------|---------------------------|
| GET | `/api/tasks` | List all tasks |
| GET | `/api/tasks/{id}` | Get a single task |
| POST | `/api/tasks` | Create a new task |
| PUT | `/api/tasks/{id}` | Update an existing task |
| DELETE | `/api/tasks/{id}` | Delete a task |

## Deployment

See the deployment guide (VM setup, systemd service, nginx reverse proxy)
shared alongside this repo, or adapt `main.py`'s `uvicorn` command into a
systemd unit for production use.

## Security notes
- `.env` is gitignored — never commit real credentials.
- Restrict your Azure SQL firewall to only the IP(s) that need access (e.g., your VM's public IP).
