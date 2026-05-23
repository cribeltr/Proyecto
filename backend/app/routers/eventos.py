from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import crud
from ..database import get_db
from ..models import Ejecutor, Equipo
from ..schemas import (
    EventoEnvioSTIn, EventoMPIn, EventoOut, EventoRecepcionIn,
    EventoReparacionIn, EventoSolicitudTrabajoIn,
)

router = APIRouter(prefix="/api/eventos", tags=["eventos"])


def _validar_equipo(db: Session, equipo_id: int) -> None:
    if db.get(Equipo, equipo_id) is None:
        raise HTTPException(status_code=404, detail="Equipo no encontrado")


def _validar_ejecutor(db: Session, nombre: str) -> None:
    if not nombre:
        return
    existe = db.query(Ejecutor).filter(Ejecutor.nombre == nombre).first()
    if not existe:
        raise HTTPException(status_code=400, detail=f"Ejecutor no válido: {nombre}")


@router.post("/mp", response_model=EventoOut)
def crear_mp(data: EventoMPIn, db: Session = Depends(get_db)):
    _validar_equipo(db, data.equipo_id)
    _validar_ejecutor(db, data.ejecutor)
    try:
        return crud.crear_evento_mp(db, data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e


@router.post("/envio-st", response_model=EventoOut)
def crear_envio_st(data: EventoEnvioSTIn, db: Session = Depends(get_db)):
    _validar_equipo(db, data.equipo_id)
    _validar_ejecutor(db, data.ejecutor)
    return crud.crear_evento_envio_st(db, data)


@router.post("/solicitud-trabajo", response_model=EventoOut)
def crear_solicitud_trabajo(data: EventoSolicitudTrabajoIn, db: Session = Depends(get_db)):
    _validar_equipo(db, data.equipo_id)
    _validar_ejecutor(db, data.ejecutor)
    return crud.crear_evento_solicitud_trabajo(db, data)


@router.post("/recepcion", response_model=EventoOut)
def crear_recepcion(data: EventoRecepcionIn, db: Session = Depends(get_db)):
    _validar_equipo(db, data.equipo_id)
    return crud.crear_evento_recepcion(db, data)


@router.post("/reparacion", response_model=EventoOut)
def crear_reparacion(data: EventoReparacionIn, db: Session = Depends(get_db)):
    _validar_equipo(db, data.equipo_id)
    return crud.crear_evento_reparacion(db, data)
