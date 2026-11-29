import json
import sqlite3
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from . import auth, db, model
from .config import BASE_DIR, MAX_INPUT_CHARS, MODEL_PATH

templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.init_db()
    model.load_model()
    size_kb = MODEL_PATH.stat().st_size / 1024
    print(f"[startup] DB initialized & model loaded: {MODEL_PATH} ({size_kb:.1f} KB)")
    yield


app = FastAPI(title="PHISHGUARD_AI", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")


def render(request: Request, name: str, context: dict | None = None, status_code: int = 200):
    ctx = {
        "request": request,
        "user": auth.get_current_user(request),
    }
    if context:
        ctx.update(context)
    return templates.TemplateResponse(name, ctx, status_code=status_code)


def require_admin(request: Request):
    user = auth.get_current_user(request)
    if not user:
        raise HTTPException(status_code=403, detail="admin only")
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="admin only")
    return user


@app.get("/")
def root(request: Request):
    user = auth.get_current_user(request)
    return RedirectResponse("/dashboard" if user else "/login", status_code=302)


@app.get("/login")
def login_page(request: Request):
    if auth.get_current_user(request):
        return RedirectResponse("/dashboard", status_code=302)
    return render(request, "login.html")


@app.post("/login")
def login_submit(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
):
    conn = db.get_conn()
    row = conn.execute(
        """
        SELECT id, username, password_hash, role, is_active
        FROM users
        WHERE username = ?
        """,
        (username,),
    ).fetchone()
    conn.close()

    if (
        row is None
        or row["is_active"] != 1
        or not auth.verify_password(password, row["password_hash"])
    ):
        return templates.TemplateResponse(
            "login.html",
            {"request": request, "error": "invalid credentials"},
            status_code=401,
        )

    token = auth.create_session(row["id"])
    response = RedirectResponse("/dashboard", status_code=302)
    response.set_cookie(
        "session_token",
        token,
        max_age=auth.session_max_age(),
        httponly=True,
        samesite="lax",
    )
    return response


@app.get("/logout")
def logout(request: Request):
    token = request.cookies.get("session_token")
    if token:
        auth.delete_session(token)

    response = RedirectResponse("/login", status_code=302)
    response.delete_cookie("session_token")
    return response


@app.get("/dashboard")
def dashboard(request: Request):
    user = auth.get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    return render(request, "dashboard.html")


@app.get("/arena")
def arena_page(request: Request):
    return render(request, "arena.html")


class PredictRequest(BaseModel):
    content: str
    content_type: str = "auto"


@app.post("/predict")
def predict_endpoint(payload: PredictRequest, request: Request):
    user = auth.get_current_user(request)
    if not user:
        return JSONResponse({"error": "unauthorized"}, status_code=401)

    content = payload.content.strip()
    if not content:
        return JSONResponse({"error": "empty input"}, status_code=400)

    if len(content) > MAX_INPUT_CHARS:
        return JSONResponse({"error": "input too large"}, status_code=413)

    verdict, confidence, features, resolved_type = model.predict(content, payload.content_type)

    now = datetime.now(timezone.utc).isoformat()
    conn = db.get_conn()
    conn.execute(
        """
        INSERT INTO scans (
            user_id, username, input_type, content, verdict,
            confidence, features_json, created_at, flagged
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0)
        """,
        (
            user["id"],
            user["username"],
            resolved_type,
            content,
            verdict,
            confidence,
            json.dumps(features),
            now,
        ),
    )
    conn.commit()
    conn.close()

    return {
        "verdict": verdict,
        "confidence": confidence,
        "input_type": resolved_type,
        "features": features,
    }


@app.get("/admin")
def admin_page(request: Request):
    user = auth.get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)

    if user["role"] != "admin":
        return render(request, "forbidden.html", status_code=403)

    conn = db.get_conn()

    stats = {
        "total": conn.execute("SELECT COUNT(*) AS c FROM scans").fetchone()["c"],
        "phishing": conn.execute(
            "SELECT COUNT(*) AS c FROM scans WHERE verdict = 'phishing'"
        ).fetchone()["c"],
        "safe": conn.execute(
            "SELECT COUNT(*) AS c FROM scans WHERE verdict = 'safe'"
        ).fetchone()["c"],
        "flagged": conn.execute(
            "SELECT COUNT(*) AS c FROM scans WHERE flagged = 1"
        ).fetchone()["c"],
        "users": conn.execute("SELECT COUNT(*) AS c FROM users").fetchone()["c"],
    }

    corrected_rows = conn.execute(
        """
        SELECT verdict, corrected_label
        FROM scans
        WHERE corrected_label IS NOT NULL
        """
    ).fetchall()

    accuracy = None
    if corrected_rows:
        correct = sum(1 for row in corrected_rows if row["verdict"] == row["corrected_label"])
        accuracy = round((correct / len(corrected_rows)) * 100, 1)

    scans = conn.execute(
        """
        SELECT
            id, username, input_type, content, verdict,
            confidence, created_at, flagged, corrected_label
        FROM scans
        ORDER BY id DESC
        LIMIT 100
        """
    ).fetchall()

    users = conn.execute(
        """
        SELECT id, username, role, is_active, created_at
        FROM users
        ORDER BY id
        """
    ).fetchall()

    conn.close()

    return render(
        request,
        "admin.html",
        {
            "stats": stats,
            "accuracy": accuracy,
            "scans": scans,
            "users": users,
        },
    )


@app.post("/admin/scan/{scan_id}/flag")
def flag_scan(
    scan_id: int,
    request: Request,
    corrected_label: str = Form(...),
):
    require_admin(request)

    if corrected_label not in ("safe", "phishing"):
        raise HTTPException(status_code=400, detail="invalid corrected_label")

    conn = db.get_conn()
    conn.execute(
        """
        UPDATE scans
        SET flagged = 1,
            corrected_label = ?
        WHERE id = ?
        """,
        (corrected_label, scan_id),
    )
    conn.commit()
    conn.close()

    return RedirectResponse("/admin", status_code=303)


@app.post("/admin/user/create")
def admin_create_user(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    role: str = Form("user"),
):
    require_admin(request)

    username = username.strip()
    if len(username) < 3:
        raise HTTPException(status_code=400, detail="username too short")
    if len(password) < 8:
        raise HTTPException(status_code=400, detail="password too short")
    if role not in ("user", "admin"):
        raise HTTPException(status_code=400, detail="invalid role")

    now = datetime.now(timezone.utc).isoformat()
    conn = db.get_conn()

    try:
        conn.execute(
            """
            INSERT INTO users (username, password_hash, role, is_active, created_at)
            VALUES (?, ?, ?, 1, ?)
            """,
            (username, auth.hash_password(password), role, now),
        )
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        raise HTTPException(status_code=400, detail="username already exists")

    conn.close()
    return RedirectResponse("/admin", status_code=303)


@app.post("/admin/user/{user_id}")
def admin_update_user(
    user_id: int,
    request: Request,
    role: str = Form(...),
    is_active: int = Form(0),
):
    admin_user = require_admin(request)

    if role not in ("user", "admin"):
        raise HTTPException(status_code=400, detail="invalid role")

    is_active = 1 if is_active else 0

    if user_id == admin_user["id"] and (role != "admin" or is_active != 1):
        raise HTTPException(status_code=400, detail="cannot demote or disable yourself")

    conn = db.get_conn()
    conn.execute(
        """
        UPDATE users
        SET role = ?,
            is_active = ?
        WHERE id = ?
        """,
        (role, is_active, user_id),
    )
    conn.commit()
    conn.close()

    return RedirectResponse("/admin", status_code=303)