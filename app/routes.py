from fastapi import APIRouter, Depends, HTTPException
from .database import get_db
from .auth import hash_password, verify_password, create_token, verify_token

router = APIRouter()

@router.post("/register")
def register(email: str, password: str, role: str):
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO users (email, password, role) VALUES (?, ?, ?)",
            (email, hash_password(password), role.upper())
        )
        conn.commit()
        return {"message": "Registered"}
    except:
        raise HTTPException(status_code=400, detail="User exists")
    finally:
        conn.close()

@router.post("/login")
def login(email: str, password: str):
    conn = get_db()
    cur = conn.cursor()
    user = cur.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
    conn.close()

    if not user or not verify_password(password, user["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    return {"access_token": create_token(user["email"], user["role"])}

@router.post("/tasks")
def create_task(title: str, token=Depends(verify_token)):
    conn = get_db()
    cur = conn.cursor()
    user = cur.execute("SELECT id FROM users WHERE email=?", (token["sub"],)).fetchone()

    cur.execute(
        "INSERT INTO tasks (title, status, user_id) VALUES (?, 'OPEN', ?)",
        (title, user["id"])
    )
    conn.commit()
    conn.close()
    return {"message": "Task created"}

@router.get("/tasks")
def list_tasks(token=Depends(verify_token)):
    conn = get_db()
    cur = conn.cursor()
    rows = cur.execute("SELECT * FROM tasks").fetchall()
    conn.close()
    return [dict(r) for r in rows]
