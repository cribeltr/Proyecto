"""Tests de las reglas de reprogramación de MP."""
from datetime import date

import pytest

from app.crud import (
    buscar_equipos, crear_evento_mp, crear_pendiente, dashboard_metrics,
)
from app.models import Equipo, ProgramacionMensual
from app.schemas import EventoMPIn, PendienteIn


def _crear_equipo(db, **kwargs):
    eq = Equipo(
        n_inventario=kwargs.get("n_inventario", "INV-001"),
        serie=kwargs.get("serie", "SER-001"),
        equipo=kwargs.get("equipo", "Monitor de prueba"),
        familia=kwargs.get("familia", "Monitores"),
        servicio=kwargs.get("servicio", "UCI"),
    )
    db.add(eq)
    db.commit()
    db.refresh(eq)
    return eq


def test_mp_si_registra_resultado_sin_destino(db):
    eq = _crear_equipo(db)
    ev = crear_evento_mp(db, EventoMPIn(
        equipo_id=eq.id, fecha=date(2026, 5, 15), resultado="Si",
        ejecutor="Marco Ulloa", estado_equipo="operativo", anio=2026, mes=5,
    ))
    p = db.query(ProgramacionMensual).filter_by(equipo_id=eq.id, anio=2026, mes=5).one()
    assert p.codigo_r == "Si"
    assert ev.mes_destino is None
    assert ev.estado_equipo == "operativo"


def test_mp_c1_reprograma_30_dias_origen_X_destino_R(db):
    eq = _crear_equipo(db)
    ev = crear_evento_mp(db, EventoMPIn(
        equipo_id=eq.id, fecha=date(2026, 7, 10), resultado="C1",
        ejecutor="Marco Ulloa", anio=2026, mes=7,
    ))
    p_orig = db.query(ProgramacionMensual).filter_by(equipo_id=eq.id, anio=2026, mes=7).one()
    p_dest = db.query(ProgramacionMensual).filter_by(equipo_id=eq.id, anio=2026, mes=8).one()
    assert p_orig.codigo_p == "X"
    assert p_orig.codigo_r == "C1"
    assert p_dest.codigo_p == "R"
    assert ev.mes_destino == 8 and ev.anio_destino == 2026


def test_mp_c2_no_fija_destino(db):
    eq = _crear_equipo(db)
    ev = crear_evento_mp(db, EventoMPIn(
        equipo_id=eq.id, fecha=date(2026, 9, 5), resultado="C2",
        ejecutor="Marco Ulloa", anio=2026, mes=9,
    ))
    p = db.query(ProgramacionMensual).filter_by(equipo_id=eq.id, anio=2026, mes=9).one()
    assert p.codigo_r == "C2"
    assert ev.mes_destino is None and ev.anio_destino is None


def test_mp_reprogramacion_cruza_anio(db):
    """Diciembre + 30 días debe caer en enero del año siguiente."""
    eq = _crear_equipo(db)
    ev = crear_evento_mp(db, EventoMPIn(
        equipo_id=eq.id, fecha=date(2026, 12, 20), resultado="C5",
        ejecutor="Marco Ulloa", anio=2026, mes=12,
    ))
    assert ev.anio_destino == 2027
    assert ev.mes_destino == 1
    p_dest = db.query(ProgramacionMensual).filter_by(equipo_id=eq.id, anio=2027, mes=1).one()
    assert p_dest.codigo_p == "R"


def test_mp_resultado_invalido_rechazado_en_schema(db):
    with pytest.raises(ValueError):
        EventoMPIn(
            equipo_id=1, fecha=date(2026, 5, 1), resultado="INVALIDO",
            ejecutor="Marco Ulloa", anio=2026, mes=5,
        )


def test_busqueda_por_inventario_y_serie(db):
    _crear_equipo(db, n_inventario="ABC-100", serie="ZZZ-1")
    _crear_equipo(db, n_inventario="ABC-200", serie="YYY-2")

    assert len(buscar_equipos(db, "ABC-100", exacto=True)) == 1
    assert len(buscar_equipos(db, "ABC", exacto=False)) == 2
    assert len(buscar_equipos(db, "ZZZ", exacto=False)) == 1
    assert len(buscar_equipos(db, "NOEXISTE", exacto=True)) == 0


def test_dashboard_cuenta_metrics(db):
    eq = _crear_equipo(db)
    crear_evento_mp(db, EventoMPIn(
        equipo_id=eq.id, fecha=date(2026, 5, 15), resultado="Si",
        ejecutor="Marco Ulloa", estado_equipo="operativo", anio=2026, mes=5,
    ))
    crear_evento_mp(db, EventoMPIn(
        equipo_id=eq.id, fecha=date(2026, 5, 20), resultado="C1",
        ejecutor="Marco Ulloa", anio=2026, mes=5,
    ))
    # tras C1, mes 5 quedó con codigo_r=C1 (sobrescribió a 'Si'); 1 reprogramada.
    m = dashboard_metrics(db, 2026, 5)
    assert m["total_equipos"] == 1
    assert m["mp_reprogramadas_mes"] == 1


def test_pendiente_vencido_aparece_en_filtro(db):
    eq = _crear_equipo(db)
    crear_pendiente(db, PendienteIn(
        equipo_id=eq.id, fecha=date(2026, 1, 1),
        descripcion="Falta repuesto", ejecutor="Marco Ulloa",
        fecha_compromiso=date(2026, 1, 15), estado="abierto",
    ))
    m = dashboard_metrics(db, 2026, 5)
    assert m["pendientes_vencidos"] == 1
