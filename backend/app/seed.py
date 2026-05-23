from sqlalchemy.orm import Session

from .constants import CAUSALES, EJECUTORES
from .models import Causal, Ejecutor


def seed_catalogos(db: Session) -> None:
    if db.query(Ejecutor).count() == 0:
        for nombre in EJECUTORES:
            db.add(Ejecutor(nombre=nombre))
    if db.query(Causal).count() == 0:
        for codigo, descripcion in CAUSALES.items():
            db.add(Causal(codigo=codigo, descripcion=descripcion))
    db.commit()
