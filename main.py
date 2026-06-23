from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from database import get_connection, init_db
from models import Task, TaskCreate, TaskUpdate

app = FastAPI(title="Crud App - Azure SQL Demo")

# Allow the frontend (served from same host or elsewhere) to call the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    init_db()


# ---------- API ROUTES ----------

@app.get("/api/tasks", response_model=list[Task])
def get_tasks():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, description, is_done, created_at FROM tasks ORDER BY id DESC")
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return [
        Task(id=r[0], title=r[1], description=r[2], is_done=bool(r[3]), created_at=r[4])
        for r in rows
    ]


@app.get("/api/tasks/{task_id}", response_model=Task)
def get_task(task_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, title, description, is_done, created_at FROM tasks WHERE id = ?",
        task_id,
    )
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Task not found")
    return Task(id=row[0], title=row[1], description=row[2], is_done=bool(row[3]), created_at=row[4])


@app.post("/api/tasks", response_model=Task, status_code=201)
def create_task(task: TaskCreate):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO tasks (title, description, is_done) OUTPUT INSERTED.id, INSERTED.created_at VALUES (?, ?, ?)",
        task.title, task.description, task.is_done,
    )
    row = cursor.fetchone()
    conn.commit()
    new_id, created_at = row[0], row[1]
    cursor.close()
    conn.close()
    return Task(id=new_id, title=task.title, description=task.description, is_done=task.is_done, created_at=created_at)


@app.put("/api/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, task: TaskUpdate):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id, title, description, is_done FROM tasks WHERE id = ?", task_id)
    existing = cursor.fetchone()
    if not existing:
        cursor.close()
        conn.close()
        raise HTTPException(status_code=404, detail="Task not found")

    new_title = task.title if task.title is not None else existing[1]
    new_description = task.description if task.description is not None else existing[2]
    new_is_done = task.is_done if task.is_done is not None else bool(existing[3])

    cursor.execute(
        "UPDATE tasks SET title = ?, description = ?, is_done = ? WHERE id = ?",
        new_title, new_description, new_is_done, task_id,
    )
    conn.commit()

    cursor.execute("SELECT id, title, description, is_done, created_at FROM tasks WHERE id = ?", task_id)
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    return Task(id=row[0], title=row[1], description=row[2], is_done=bool(row[3]), created_at=row[4])


@app.delete("/api/tasks/{task_id}", status_code=204)
def delete_task(task_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM tasks WHERE id = ?", task_id)
    if not cursor.fetchone():
        cursor.close()
        conn.close()
        raise HTTPException(status_code=404, detail="Task not found")
    cursor.execute("DELETE FROM tasks WHERE id = ?", task_id)
    conn.commit()
    cursor.close()
    conn.close()
    return None


# ---------- SERVE FRONTEND ----------
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
def serve_frontend():
    return FileResponse("static/index.html")
