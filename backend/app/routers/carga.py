from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from ..database import get_db
from ..excel_loader import cargar_archivo_maestro
from ..logging_config import logger
from ..schemas import CargaResultado

router = APIRouter(prefix="/api/carga", tags=["carga"])

UPLOAD_DIR = Path(__file__).resolve().parent.parent.parent / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)


@router.post("/", response_model=CargaResultado)
async def cargar_excel(
    archivo: UploadFile = File(...),
    db: Session = Depends(get_db),
) -> CargaResultado:
    nombre = archivo.filename or "ProgramaciónMP_2026.xlsm"
    if not nombre.lower().endswith(".xlsm"):
        raise HTTPException(status_code=400, detail="Solo se aceptan archivos .xlsm")

    ruta = UPLOAD_DIR / nombre
    contenido = await archivo.read()
    ruta.write_bytes(contenido)
    logger.info("Archivo recibido: %s (%d bytes)", ruta, len(contenido))

    try:
        resultado = cargar_archivo_maestro(db, ruta)
    except Exception as exc:
        logger.exception("Error al cargar archivo")
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return CargaResultado(archivo=nombre, **resultado)
