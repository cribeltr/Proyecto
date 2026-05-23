from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import Base, SessionLocal, engine
from .logging_config import logger
from .routers import carga, catalogos, dashboard, equipos, eventos, pendientes
from .seed import seed_catalogos


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_catalogos(db)
    finally:
        db.close()
    logger.info("App iniciada")
    yield
    logger.info("App detenida")


app = FastAPI(
    title="Gestión MP — Equipos biomédicos HHHA",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(carga.router)
app.include_router(equipos.router)
app.include_router(eventos.router)
app.include_router(pendientes.router)
app.include_router(dashboard.router)
app.include_router(catalogos.router)


@app.get("/api/health")
def health():
    return {"status": "ok"}
