import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

load_dotenv()

from backend.app import models
from backend.app.database import Base, SessionLocal, engine, run_light_migrations
from backend.app.routers import addresses, admin, agent, auth, cart, customer_inquiries, orders, products, users
from backend.app.seed import seed_products


ROOT_DIR = Path(__file__).resolve().parents[2]
FRONTEND_DIR = ROOT_DIR / "frontend"

DEFAULT_CORS_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
]

# 배포된 프론트 도메인(예: GitHub Pages, Vercel)은 코드 수정 없이
# 배포 플랫폼의 환경변수로 추가한다. 쉼표로 여러 개 구분 가능.
# 예: CORS_ALLOWED_ORIGINS=https://username.github.io
_extra_origins = [
    origin.strip()
    for origin in os.environ.get("CORS_ALLOWED_ORIGINS", "").split(",")
    if origin.strip()
]
ALLOWED_ORIGINS = DEFAULT_CORS_ORIGINS + _extra_origins


app = FastAPI(title="Shopping Mall Agent MVP")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(products.router)
app.include_router(cart.router)
app.include_router(orders.router)
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(addresses.router)
app.include_router(agent.router)
app.include_router(customer_inquiries.router)
app.include_router(admin.router)

if FRONTEND_DIR.exists():
    app.mount("/src", StaticFiles(directory=FRONTEND_DIR / "src"), name="src")
    app.mount("/assets", StaticFiles(directory=FRONTEND_DIR / "assets"), name="assets")


@app.on_event("startup")
def startup() -> None:
    _ = models
    Base.metadata.create_all(bind=engine)
    run_light_migrations()
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_products(db)
    finally:
        db.close()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/")
def index() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/{full_path:path}")
def spa_fallback(full_path: str) -> FileResponse:
    if full_path.startswith("api/"):
        raise RuntimeError("API route not found")
    return FileResponse(FRONTEND_DIR / "index.html")
