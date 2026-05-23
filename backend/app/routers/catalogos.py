from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..constants import FAMILIAS, RESULTADOS_MP_VALIDOS
from ..database import get_db
from ..models import Causal, Ejecutor, Equipo

router = APIRouter(prefix="/api/catalogos", tags=["catalogos"])


@router.get("/ejecutores")
def ejecutores(db: Session = Depends(get_db)):
    return [e.nombre for e in db.query(Ejecutor).order_by(Ejecutor.nombre).all()]


@router.get("/causales")
def causales(db: Session = Depends(get_db)):
    return [
        {"codigo": c.codigo, "descripcion": c.descripcion}
        for c in db.query(Causal).order_by(Causal.codigo).all()
    ]


@router.get("/familias")
def familias():
    return FAMILIAS


@router.get("/resultados-mp")
def resultados_mp():
    return sorted(RESULTADOS_MP_VALIDOS)


@router.get("/servicios")
def servicios(db: Session = Depends(get_db)):
    rows = (
        db.query(Equipo.servicio)
        .filter(Equipo.servicio.isnot(None), Equipo.servicio != "")
        .distinct()
        .order_by(Equipo.servicio)
        .all()
    )
    return [r[0] for r in rows]
