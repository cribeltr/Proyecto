from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from .. import crud
from ..database import get_db
from ..schemas import EquipoFicha, EquipoListItem

router = APIRouter(prefix="/api/equipos", tags=["equipos"])


@router.get("/", response_model=list[EquipoListItem])
def listar(
    familia: Optional[str] = None,
    servicio: Optional[str] = None,
    incluir_vacios: bool = False,
    db: Session = Depends(get_db),
):
    return crud.listar_equipos(db, familia=familia, servicio=servicio, incluir_vacios=incluir_vacios)


@router.get("/buscar", response_model=list[EquipoListItem])
def buscar(q: str = Query(..., min_length=1), exacto: bool = False, db: Session = Depends(get_db)):
    return crud.buscar_equipos(db, q, exacto=exacto)


@router.get("/{equipo_id}", response_model=EquipoFicha)
def ficha(equipo_id: int, db: Session = Depends(get_db)):
    eq = crud.get_equipo(db, equipo_id)
    if not eq:
        raise HTTPException(status_code=404, detail="Equipo no encontrado")
    return eq
