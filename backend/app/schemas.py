from datetime import date, datetime
from typing import Optional, List

from pydantic import BaseModel, Field, field_validator

from .constants import (
    CODIGOS_P_VALIDOS, CODIGOS_R_VALIDOS, RESULTADOS_MP_VALIDOS,
    TIPOS_EVENTO, ESTADOS_EQUIPO, ESTADOS_PENDIENTE,
)


class EquipoBase(BaseModel):
    id: int
    id_planilla: Optional[int] = None
    n_carpeta: Optional[str] = None
    n_inventario: Optional[str] = None
    equipo: Optional[str] = None
    servicio: Optional[str] = None
    unidad: Optional[str] = None
    ubicacion: Optional[str] = None
    procedencia: Optional[str] = None
    marca: Optional[str] = None
    modelo: Optional[str] = None
    serie: Optional[str] = None
    anio_instalacion: Optional[str] = None
    vida_util_residual: Optional[str] = None
    clasificacion: Optional[str] = None
    enu_baja: Optional[str] = None
    frecuencia_mp: Optional[str] = None
    familia: Optional[str] = None
    es_slot_vacio: bool = False

    model_config = {"from_attributes": True}


class ProgramacionMensualOut(BaseModel):
    anio: int
    mes: int
    codigo_p: Optional[str] = None
    codigo_r: Optional[str] = None

    model_config = {"from_attributes": True}


class EventoOut(BaseModel):
    id: int
    equipo_id: int
    tipo: str
    fecha: date
    resultado: Optional[str] = None
    ejecutor: Optional[str] = None
    observacion: Optional[str] = None
    estado_equipo: Optional[str] = None
    numero_envio: Optional[str] = None
    empresa: Optional[str] = None
    folio_solicitud: Optional[str] = None
    folio_guia_despacho: Optional[str] = None
    comentario: Optional[str] = None
    mes_origen: Optional[int] = None
    anio_origen: Optional[int] = None
    mes_destino: Optional[int] = None
    anio_destino: Optional[int] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class PendienteOut(BaseModel):
    id: int
    equipo_id: int
    fecha: date
    descripcion: str
    ejecutor: Optional[str] = None
    fecha_compromiso: Optional[date] = None
    estado: str

    model_config = {"from_attributes": True}


class EquipoFicha(EquipoBase):
    programacion: List[ProgramacionMensualOut] = []
    eventos: List[EventoOut] = []
    pendientes: List[PendienteOut] = []


class EquipoListItem(EquipoBase):
    pass


# --- Eventos: entrada ---

class EventoMPIn(BaseModel):
    tipo: str = Field(default="MP")
    equipo_id: int
    fecha: date
    resultado: str
    ejecutor: str
    observacion: Optional[str] = None
    estado_equipo: Optional[str] = None  # solo si resultado=Si
    anio: int
    mes: int

    @field_validator("resultado")
    @classmethod
    def _v_resultado(cls, v: str) -> str:
        if v not in RESULTADOS_MP_VALIDOS:
            raise ValueError(f"Resultado inválido: {v}")
        return v

    @field_validator("estado_equipo")
    @classmethod
    def _v_estado(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and v != "" and v not in ESTADOS_EQUIPO:
            raise ValueError(f"Estado de equipo inválido: {v}")
        return v

    @field_validator("mes")
    @classmethod
    def _v_mes(cls, v: int) -> int:
        if not (1 <= v <= 12):
            raise ValueError("mes debe estar en 1..12")
        return v


class EventoEnvioSTIn(BaseModel):
    tipo: str = Field(default="EnvioST")
    equipo_id: int
    fecha: date
    numero_envio: str
    empresa: str
    ejecutor: str
    comentario: Optional[str] = None
    estado_equipo: str  # estado del equipo en ST
    folio_solicitud: str

    @field_validator("estado_equipo")
    @classmethod
    def _v_estado(cls, v: str) -> str:
        if v not in ESTADOS_EQUIPO:
            raise ValueError(f"Estado de equipo inválido: {v}")
        return v


class EventoSolicitudTrabajoIn(BaseModel):
    tipo: str = Field(default="SolicitudTrabajo")
    equipo_id: int
    fecha: date
    ejecutor: str
    folio_solicitud: str
    comentario: Optional[str] = None


class EventoRecepcionIn(BaseModel):
    tipo: str = Field(default="Recepcion")
    equipo_id: int
    fecha: date
    numero_envio: str
    folio_guia_despacho: str
    estado_equipo: str

    @field_validator("estado_equipo")
    @classmethod
    def _v_estado(cls, v: str) -> str:
        if v not in ESTADOS_EQUIPO:
            raise ValueError(f"Estado de equipo inválido: {v}")
        return v


class EventoReparacionIn(BaseModel):
    tipo: str = Field(default="Reparacion")
    equipo_id: int
    fecha: date
    estado_equipo: str

    @field_validator("estado_equipo")
    @classmethod
    def _v_estado(cls, v: str) -> str:
        if v not in ESTADOS_EQUIPO:
            raise ValueError(f"Estado de equipo inválido: {v}")
        return v


# --- Pendientes ---

class PendienteIn(BaseModel):
    equipo_id: int
    fecha: date
    descripcion: str
    ejecutor: Optional[str] = None
    fecha_compromiso: Optional[date] = None
    estado: str = "abierto"

    @field_validator("estado")
    @classmethod
    def _v_estado(cls, v: str) -> str:
        if v not in ESTADOS_PENDIENTE:
            raise ValueError(f"Estado de pendiente inválido: {v}")
        return v


class PendienteUpdate(BaseModel):
    fecha: Optional[date] = None
    descripcion: Optional[str] = None
    ejecutor: Optional[str] = None
    fecha_compromiso: Optional[date] = None
    estado: Optional[str] = None

    @field_validator("estado")
    @classmethod
    def _v_estado(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and v not in ESTADOS_PENDIENTE:
            raise ValueError(f"Estado de pendiente inválido: {v}")
        return v


# --- Carga ---

class CargaResultado(BaseModel):
    archivo: str
    equipos_creados: int
    equipos_actualizados: int
    slots_vacios: int
    programacion_filas: int
    advertencias: List[str] = []


# --- Dashboard ---

class DashboardOut(BaseModel):
    total_equipos: int
    total_slots_vacios: int
    mp_programadas_mes: int
    mp_realizadas_mes: int
    mp_reprogramadas_mes: int
    pendientes_vencidos: int
    anio: int
    mes: int
