from datetime import date, timedelta
from typing import Optional

from sqlalchemy import or_, and_
from sqlalchemy.orm import Session

from .constants import CAUSALES_REPROGRAMA_30D, CAUSALES_SIN_FECHA, RESULTADOS_MP_VALIDOS
from .logging_config import logger
from .models import Equipo, Evento, Pendiente, ProgramacionMensual


def buscar_equipos(db: Session, query: str, exacto: bool = False) -> list[Equipo]:
    q = query.strip()
    if not q:
        return []
    if exacto:
        return (
            db.query(Equipo)
            .filter(or_(Equipo.n_inventario == q, Equipo.serie == q))
            .all()
        )
    like = f"%{q}%"
    return (
        db.query(Equipo)
        .filter(or_(Equipo.n_inventario.ilike(like), Equipo.serie.ilike(like)))
        .order_by(Equipo.n_inventario)
        .limit(50)
        .all()
    )


def listar_equipos(
    db: Session,
    familia: Optional[str] = None,
    servicio: Optional[str] = None,
    incluir_vacios: bool = False,
    limit: int = 500,
) -> list[Equipo]:
    q = db.query(Equipo)
    if not incluir_vacios:
        q = q.filter(Equipo.es_slot_vacio == False)  # noqa: E712
    if familia:
        q = q.filter(Equipo.familia == familia)
    if servicio:
        q = q.filter(Equipo.servicio == servicio)
    return q.order_by(Equipo.id_planilla).limit(limit).all()


def get_equipo(db: Session, equipo_id: int) -> Optional[Equipo]:
    return db.get(Equipo, equipo_id)


def _proximo_mes(anio: int, mes: int) -> tuple[int, int]:
    if mes == 12:
        return anio + 1, 1
    return anio, mes + 1


def _upsert_programacion(
    db: Session, equipo_id: int, anio: int, mes: int,
    codigo_p: Optional[str] = None, codigo_r: Optional[str] = None,
) -> ProgramacionMensual:
    prog = (
        db.query(ProgramacionMensual)
        .filter(
            ProgramacionMensual.equipo_id == equipo_id,
            ProgramacionMensual.anio == anio,
            ProgramacionMensual.mes == mes,
        )
        .first()
    )
    if prog is None:
        prog = ProgramacionMensual(
            equipo_id=equipo_id, anio=anio, mes=mes,
            codigo_p=codigo_p, codigo_r=codigo_r,
        )
        db.add(prog)
        db.flush()  # evita doble-insert si se llama dos veces para el mismo mes
    else:
        if codigo_p is not None:
            prog.codigo_p = codigo_p
        if codigo_r is not None:
            prog.codigo_r = codigo_r
    return prog


def crear_evento_mp(db: Session, data) -> Evento:
    if data.resultado not in RESULTADOS_MP_VALIDOS:
        raise ValueError(f"Resultado MP inválido: {data.resultado}")

    estado_equipo = data.estado_equipo if data.resultado == "Si" else None

    ev = Evento(
        equipo_id=data.equipo_id,
        tipo="MP",
        fecha=data.fecha,
        resultado=data.resultado,
        ejecutor=data.ejecutor,
        observacion=data.observacion,
        estado_equipo=estado_equipo,
        anio_origen=data.anio,
        mes_origen=data.mes,
    )

    # Actualizar mes origen: codigo_r = resultado
    _upsert_programacion(
        db, data.equipo_id, data.anio, data.mes,
        codigo_r=data.resultado,
    )

    # Reprogramación
    if data.resultado in CAUSALES_REPROGRAMA_30D:
        # Mes origen conserva X en P y la causal en R; mes destino lleva R en P
        _upsert_programacion(
            db, data.equipo_id, data.anio, data.mes, codigo_p="X",
        )
        fecha_destino = data.fecha + timedelta(days=30)
        anio_d, mes_d = fecha_destino.year, fecha_destino.month
        _upsert_programacion(
            db, data.equipo_id, anio_d, mes_d, codigo_p="R",
        )
        ev.anio_destino = anio_d
        ev.mes_destino = mes_d
    elif data.resultado in CAUSALES_SIN_FECHA:
        # No fija fecha destino. La MP se registra en el mes real de ejecución (ya hecho).
        pass

    db.add(ev)
    db.commit()
    db.refresh(ev)
    logger.info(
        "Evento MP creado: equipo=%s mes=%s resultado=%s destino=%s/%s",
        data.equipo_id, data.mes, data.resultado, ev.anio_destino, ev.mes_destino,
    )
    return ev


def crear_evento_envio_st(db: Session, data) -> Evento:
    ev = Evento(
        equipo_id=data.equipo_id,
        tipo="EnvioST",
        fecha=data.fecha,
        numero_envio=data.numero_envio,
        empresa=data.empresa,
        ejecutor=data.ejecutor,
        comentario=data.comentario,
        estado_equipo=data.estado_equipo,
        folio_solicitud=data.folio_solicitud,
    )
    db.add(ev)
    db.commit()
    db.refresh(ev)
    logger.info("Evento EnvioST creado: equipo=%s envio=%s", data.equipo_id, data.numero_envio)
    return ev


def crear_evento_solicitud_trabajo(db: Session, data) -> Evento:
    ev = Evento(
        equipo_id=data.equipo_id,
        tipo="SolicitudTrabajo",
        fecha=data.fecha,
        ejecutor=data.ejecutor,
        folio_solicitud=data.folio_solicitud,
        comentario=data.comentario,
        estado_equipo="no operativo",
    )
    db.add(ev)
    db.commit()
    db.refresh(ev)
    logger.info("Evento SolicitudTrabajo creado: equipo=%s folio=%s", data.equipo_id, data.folio_solicitud)
    return ev


def crear_evento_recepcion(db: Session, data) -> Evento:
    ev = Evento(
        equipo_id=data.equipo_id,
        tipo="Recepcion",
        fecha=data.fecha,
        numero_envio=data.numero_envio,
        folio_guia_despacho=data.folio_guia_despacho,
        estado_equipo=data.estado_equipo,
    )
    db.add(ev)
    db.commit()
    db.refresh(ev)
    logger.info("Evento Recepcion creado: equipo=%s envio=%s", data.equipo_id, data.numero_envio)
    return ev


def crear_evento_reparacion(db: Session, data) -> Evento:
    ev = Evento(
        equipo_id=data.equipo_id,
        tipo="Reparacion",
        fecha=data.fecha,
        estado_equipo=data.estado_equipo,
    )
    db.add(ev)
    db.commit()
    db.refresh(ev)
    logger.info("Evento Reparacion creado: equipo=%s", data.equipo_id)
    return ev


# Pendientes
def crear_pendiente(db: Session, data) -> Pendiente:
    p = Pendiente(
        equipo_id=data.equipo_id,
        fecha=data.fecha,
        descripcion=data.descripcion,
        ejecutor=data.ejecutor,
        fecha_compromiso=data.fecha_compromiso,
        estado=data.estado,
    )
    db.add(p)
    db.commit()
    db.refresh(p)
    logger.info("Pendiente creado: equipo=%s estado=%s", data.equipo_id, data.estado)
    return p


def actualizar_pendiente(db: Session, pendiente_id: int, data) -> Optional[Pendiente]:
    p = db.get(Pendiente, pendiente_id)
    if not p:
        return None
    for field in ("fecha", "descripcion", "ejecutor", "fecha_compromiso", "estado"):
        v = getattr(data, field, None)
        if v is not None:
            setattr(p, field, v)
    db.commit()
    db.refresh(p)
    logger.info("Pendiente actualizado: id=%s", pendiente_id)
    return p


def eliminar_pendiente(db: Session, pendiente_id: int) -> bool:
    p = db.get(Pendiente, pendiente_id)
    if not p:
        return False
    db.delete(p)
    db.commit()
    logger.info("Pendiente eliminado: id=%s", pendiente_id)
    return True


def listar_pendientes(
    db: Session,
    ejecutor: Optional[str] = None,
    equipo_id: Optional[int] = None,
    servicio: Optional[str] = None,
    solo_vencidos: bool = False,
    estado: Optional[str] = None,
) -> list[Pendiente]:
    q = db.query(Pendiente).join(Equipo, Pendiente.equipo_id == Equipo.id)
    if ejecutor:
        q = q.filter(Pendiente.ejecutor == ejecutor)
    if equipo_id:
        q = q.filter(Pendiente.equipo_id == equipo_id)
    if servicio:
        q = q.filter(Equipo.servicio == servicio)
    if estado:
        q = q.filter(Pendiente.estado == estado)
    if solo_vencidos:
        hoy = date.today()
        q = q.filter(
            and_(
                Pendiente.estado == "abierto",
                Pendiente.fecha_compromiso.isnot(None),
                Pendiente.fecha_compromiso < hoy,
            )
        )
    return q.order_by(Pendiente.fecha_compromiso.asc().nulls_last()).all()


def dashboard_metrics(db: Session, anio: int, mes: int) -> dict:
    total_equipos = (
        db.query(Equipo).filter(Equipo.es_slot_vacio == False).count()  # noqa: E712
    )
    total_slots = db.query(Equipo).filter(Equipo.es_slot_vacio == True).count()  # noqa: E712

    base_prog = db.query(ProgramacionMensual).filter(
        ProgramacionMensual.anio == anio, ProgramacionMensual.mes == mes,
    )
    mp_programadas = base_prog.filter(
        ProgramacionMensual.codigo_p.in_(["X", "PM", "RA", "R"])
    ).count()
    mp_realizadas = base_prog.filter(
        ProgramacionMensual.codigo_r.in_(["Si", "Si-RA"])
    ).count()
    mp_reprogramadas = base_prog.filter(
        ProgramacionMensual.codigo_r.in_(list(CAUSALES_REPROGRAMA_30D | CAUSALES_SIN_FECHA))
    ).count()

    hoy = date.today()
    pendientes_vencidos = (
        db.query(Pendiente)
        .filter(
            Pendiente.estado == "abierto",
            Pendiente.fecha_compromiso.isnot(None),
            Pendiente.fecha_compromiso < hoy,
        )
        .count()
    )

    return {
        "total_equipos": total_equipos,
        "total_slots_vacios": total_slots,
        "mp_programadas_mes": mp_programadas,
        "mp_realizadas_mes": mp_realizadas,
        "mp_reprogramadas_mes": mp_reprogramadas,
        "pendientes_vencidos": pendientes_vencidos,
        "anio": anio,
        "mes": mes,
    }
