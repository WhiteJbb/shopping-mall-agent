import os
from collections.abc import Generator
from pathlib import Path

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker


BACKEND_DIR = Path(__file__).resolve().parents[1]
DATABASE_PATH = BACKEND_DIR / "shopping_mall.db"
DEFAULT_DATABASE_URL = f"sqlite:///{DATABASE_PATH.as_posix()}"

# DATABASE_URL을 설정하면 Supabase 등 외부 Postgres를 그대로 쓸 수 있다.
# 예: postgresql+psycopg2://postgres:[PASSWORD]@db.xxxx.supabase.co:5432/postgres?sslmode=require
# 설정하지 않으면 기존 로컬 SQLite 파일을 사용한다.
DATABASE_URL = os.environ.get("DATABASE_URL", DEFAULT_DATABASE_URL)


class Base(DeclarativeBase):
    pass


_connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(
    DATABASE_URL,
    connect_args=_connect_args,
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def run_light_migrations() -> None:
    """기존 SQLite DB 스키마를 새 모델에 맞추는 가벼운 마이그레이션.

    Alembic 없이 로컬 dev DB에서 create_all()이 건드리지 못하는
    기존 테이블의 컬럼 추가/구조 변경을 처리한다. create_all() 이후,
    다시 create_all()을 호출해 여기서 드롭한 테이블을 재생성해야 한다.
    """
    inspector = inspect(engine)
    tables = set(inspector.get_table_names())

    if "orders" in tables:
        columns = {column["name"] for column in inspector.get_columns("orders")}
        if "user_id" not in columns:
            with engine.begin() as conn:
                conn.execute(text("ALTER TABLE orders ADD COLUMN user_id INTEGER"))
        if "payment_key" not in columns:
            with engine.begin() as conn:
                conn.execute(text("ALTER TABLE orders ADD COLUMN payment_key VARCHAR(200)"))
        if "paid_at" not in columns:
            # SQLite에는 있는 "DATETIME" 타입명이 Postgres에는 없어서(psycopg2.errors.UndefinedObject)
            # 배포 환경(Supabase Postgres)에서 기동 자체가 실패했다. 방언별로 실제 존재하는 타입을 쓴다.
            paid_at_type = "TIMESTAMP WITH TIME ZONE" if engine.dialect.name == "postgresql" else "TIMESTAMP"
            with engine.begin() as conn:
                conn.execute(text(f"ALTER TABLE orders ADD COLUMN paid_at {paid_at_type}"))

    if "users" in tables:
        columns = {column["name"] for column in inspector.get_columns("users")}
        if "username" not in columns:
            # 이메일 기반 mock 로그인 스키마 -> 아이디/비밀번호 스키마로 교체.
            # users/addresses는 비어 있는 dev 데이터라 안전하게 재생성한다.
            with engine.begin() as conn:
                conn.execute(text("DROP TABLE IF EXISTS addresses"))
                conn.execute(text("DROP TABLE IF EXISTS users"))

    if "customer_inquiries" in tables:
        columns = {column["name"] for column in inspector.get_columns("customer_inquiries")}
        if "session_id" not in columns:
            with engine.begin() as conn:
                conn.execute(text("ALTER TABLE customer_inquiries ADD COLUMN session_id VARCHAR(80)"))
        if "order_id" not in columns:
            with engine.begin() as conn:
                conn.execute(text("ALTER TABLE customer_inquiries ADD COLUMN order_id INTEGER"))
        if "proposed_action" not in columns:
            with engine.begin() as conn:
                conn.execute(text("ALTER TABLE customer_inquiries ADD COLUMN proposed_action VARCHAR(30)"))
        if "action_status" not in columns:
            with engine.begin() as conn:
                conn.execute(
                    text("ALTER TABLE customer_inquiries ADD COLUMN action_status VARCHAR(20) NOT NULL DEFAULT 'NONE'")
                )

    if "products" in tables:
        # GitHub Pages 서브경로 배포 대응: image_url을 절대경로("/assets/...")에서
        # <base> 태그 기준 상대경로("assets/...")로 통일. 이미 상대경로면 매치 안 되어 no-op.
        with engine.begin() as conn:
            conn.execute(
                text("UPDATE products SET image_url = SUBSTR(image_url, 2) WHERE image_url LIKE '/assets/%'")
            )
