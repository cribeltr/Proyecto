from datetime import date

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import crud
from ..database import get_db
from ..schemas import DashboardOut

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/", response_model=DashboardOut)
def metrics(anio: int | None = None, mes: int | None = None, db: Session = Depends(get_db)):
    hoy = date.today()
    return crud.dashboard_metrics(db, anio or hoy.year, mes or hoy.month)
