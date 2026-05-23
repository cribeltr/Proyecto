"""Fixtures de tests con base SQLite en memoria."""
import os
import sys
from pathlib import Path

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Asegurar que se importa el paquete app/
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# Apuntar el logger a un archivo temporal antes de importar la app
os.environ.setdefault("APP_LOG_PATH", "/tmp/mp_test.log")

from app.database import Base  # noqa: E402
from app.models import Equipo  # noqa: E402,F401
from app.seed import seed_catalogos  # noqa: E402


@pytest.fixture
def db():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    sesion = SessionLocal()
    seed_catalogos(sesion)
    try:
        yield sesion
    finally:
        sesion.close()
