from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import crud
from ..database import get_db
from ..models import Equipo
from ..schemas import PendienteIn, PendienteOut, PendienteUpdate

router = APIRouter(prefix="/api/pendientes", tags=["pendientes"])


@router.get("/", response_model=list[PendienteOut])
def listar(
    ejecutor: Optional[str] = None,
    equipo_id: Optional[int] = None,
    servicio: Optional[str] = None,
    solo_vencidos: bool = False,
    estado: Optional[str] = None,
    db: Session = Depends(get_db),
):
    return crud.listar_pendientes(
        db, ejecutor=ejecutor, equipo_id=equipo_id, servicio=servicio,
        solo_vencidos=solo_vencidos, estado=estado,
    )


@router.post("/", response_model=PendienteOut)
def crear(data: PendienteIn, db: Session = Depends(get_db)):
    if db.get(Equipo, data.equipo_id) is None:
        raise HTTPException(status_code=404, detail="Equipo no encontrado")
    return crud.crear_pendiente(db, data)


@router.put("/{pendiente_id}", response_model=PendienteOut)
def actualizar(pendiente_id: int, data: PendienteUpdate, db: Session = Depends(get_db)):
    p = crud.actualizar_pendiente(db, pendiente_id, data)
    if not p:
        raise HTTPException(status_code=404, detail="Pendiente no encontrado")
    return p


@router.delete("/{pendiente_id}")
def eliminar(pendiente_id: int, db: Session = Depends(get_db)):
    ok = crud.eliminar_pendiente(db, pendiente_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Pendiente no encontrado")
    return {"ok": True}
