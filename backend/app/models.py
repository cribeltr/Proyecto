from datetime import datetime, date
from typing import Optional

from sqlalchemy import (
    String, Integer, Boolean, Date, DateTime, ForeignKey, Text, UniqueConstraint, Index,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class Equipo(Base):
    __tablename__ = "equipos"

    id: Mapped[int] = mapped_column(primary_key=True)
    id_planilla: Mapped[Optional[int]] = mapped_column(Integer, index=True)
    n_carpeta: Mapped[Optional[str]] = mapped_column(String(64))
    n_inventario: Mapped[Optional[str]] = mapped_column(String(64), index=True)
    equipo: Mapped[Optional[str]] = mapped_column(String(255))
    servicio: Mapped[Optional[str]] = mapped_column(String(255), index=True)
    unidad: Mapped[Optional[str]] = mapped_column(String(255))
    ubicacion: Mapped[Optional[str]] = mapped_column(String(255))
    procedencia: Mapped[Optional[str]] = mapped_column(String(128))
    marca: Mapped[Optional[str]] = mapped_column(String(128))
    modelo: Mapped[Optional[str]] = mapped_column(String(128))
    serie: Mapped[Optional[str]] = mapped_column(String(128), index=True)
    anio_instalacion: Mapped[Optional[str]] = mapped_column(String(16))
    vida_util_residual: Mapped[Optional[str]] = mapped_column(String(32))
    clasificacion: Mapped[Optional[str]] = mapped_column(String(64))
    enu_baja: Mapped[Optional[str]] = mapped_column(String(32))
    frecuencia_mp: Mapped[Optional[str]] = mapped_column(String(32))
    familia: Mapped[Optional[str]] = mapped_column(String(64), index=True)
    es_slot_vacio: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    programacion: Mapped[list["ProgramacionMensual"]] = relationship(
        back_populates="equipo", cascade="all, delete-orphan"
    )
    eventos: Mapped[list["Evento"]] = relationship(
        back_populates="equipo", cascade="all, delete-orphan"
    )
    pendientes: Mapped[list["Pendiente"]] = relationship(
        back_populates="equipo", cascade="all, delete-orphan"
    )


class ProgramacionMensual(Base):
    __tablename__ = "programacion_mensual"
    __table_args__ = (
        UniqueConstraint("equipo_id", "anio", "mes", name="uq_prog_equipo_anio_mes"),
        Index("ix_prog_anio_mes", "anio", "mes"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    equipo_id: Mapped[int] = mapped_column(ForeignKey("equipos.id", ondelete="CASCADE"))
    anio: Mapped[int] = mapped_column(Integer)
    mes: Mapped[int] = mapped_column(Integer)  # 1..12
    codigo_p: Mapped[Optional[str]] = mapped_column(String(8))
    codigo_r: Mapped[Optional[str]] = mapped_column(String(8))

    equipo: Mapped[Equipo] = relationship(back_populates="programacion")


class Evento(Base):
    __tablename__ = "eventos"

    id: Mapped[int] = mapped_column(primary_key=True)
    equipo_id: Mapped[int] = mapped_column(ForeignKey("equipos.id", ondelete="CASCADE"), index=True)
    tipo: Mapped[str] = mapped_column(String(32), index=True)
    fecha: Mapped[date] = mapped_column(Date, index=True)

    # MP
    resultado: Mapped[Optional[str]] = mapped_column(String(16))
    ejecutor: Mapped[Optional[str]] = mapped_column(String(128))
    observacion: Mapped[Optional[str]] = mapped_column(Text)
    estado_equipo: Mapped[Optional[str]] = mapped_column(String(32))

    # Envío a ST / Recepción
    numero_envio: Mapped[Optional[str]] = mapped_column(String(64))
    empresa: Mapped[Optional[str]] = mapped_column(String(255))
    folio_solicitud: Mapped[Optional[str]] = mapped_column(String(64))
    folio_guia_despacho: Mapped[Optional[str]] = mapped_column(String(64))
    comentario: Mapped[Optional[str]] = mapped_column(Text)

    # Para reprogramación MP -> mes destino calculado
    mes_origen: Mapped[Optional[int]] = mapped_column(Integer)
    anio_origen: Mapped[Optional[int]] = mapped_column(Integer)
    mes_destino: Mapped[Optional[int]] = mapped_column(Integer)
    anio_destino: Mapped[Optional[int]] = mapped_column(Integer)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    equipo: Mapped[Equipo] = relationship(back_populates="eventos")


class Pendiente(Base):
    __tablename__ = "pendientes"

    id: Mapped[int] = mapped_column(primary_key=True)
    equipo_id: Mapped[int] = mapped_column(ForeignKey("equipos.id", ondelete="CASCADE"), index=True)
    fecha: Mapped[date] = mapped_column(Date)
    descripcion: Mapped[str] = mapped_column(Text)
    ejecutor: Mapped[Optional[str]] = mapped_column(String(128), index=True)
    fecha_compromiso: Mapped[Optional[date]] = mapped_column(Date, index=True)
    estado: Mapped[str] = mapped_column(String(16), default="abierto", index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    equipo: Mapped[Equipo] = relationship(back_populates="pendientes")


class Ejecutor(Base):
    __tablename__ = "ejecutores"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(128), unique=True)


class Causal(Base):
    __tablename__ = "causales"

    codigo: Mapped[str] = mapped_column(String(8), primary_key=True)
    descripcion: Mapped[str] = mapped_column(Text)
