"""Carga del archivo maestro ProgramaciónMP_2026.xlsm.

Lee dos hojas:
- PMP_2026: catálogo de equipos + 12 columnas mensuales (Ene–Dic) con código P.
- Registro_MP-2026: sub-columnas P (real) y R (resultado) para cada mes.

Detecta encabezados buscando una fila que contenga "N° Inventario" y "Serie".
Ignora columnas "Responsable MP" y "Observación".
Carga todas las filas, incluyendo slots vacíos (sin N° Inventario).
"""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path
from typing import Optional

from openpyxl import load_workbook
from sqlalchemy.orm import Session

from .constants import (
    CODIGOS_P_VALIDOS, CODIGOS_R_VALIDOS, FAMILIAS, MESES, MESES_LARGO,
)
from .logging_config import logger
from .models import Equipo, ProgramacionMensual


HOJA_PMP = "PMP_2026"
HOJA_REGISTRO = "Registro_MP-2026"
AÑO_DEFECTO = 2026

IGNORAR_COLUMNAS = {"responsable mp", "observacion", "observación"}

# Mapa nombre normalizado -> atributo del modelo
COLUMNAS_EQUIPO = {
    "id": "id_planilla",
    "n carpeta": "n_carpeta",
    "no carpeta": "n_carpeta",
    "n° carpeta": "n_carpeta",
    "n inventario": "n_inventario",
    "n° inventario": "n_inventario",
    "no inventario": "n_inventario",
    "equipo": "equipo",
    "servicio": "servicio",
    "unidad": "unidad",
    "ubicacion": "ubicacion",
    "ubicación": "ubicacion",
    "procedencia": "procedencia",
    "marca": "marca",
    "modelo": "modelo",
    "serie": "serie",
    "año instalacion": "anio_instalacion",
    "año instalación": "anio_instalacion",
    "ano instalacion": "anio_instalacion",
    "vida util residual": "vida_util_residual",
    "vida útil residual": "vida_util_residual",
    "clasificacion": "clasificacion",
    "clasificación": "clasificacion",
    "enu/baja": "enu_baja",
    "enu baja": "enu_baja",
    "frecuencia mp": "frecuencia_mp",
}


def _norm(s: object) -> str:
    if s is None:
        return ""
    txt = str(s).strip().lower()
    txt = unicodedata.normalize("NFKD", txt)
    txt = "".join(c for c in txt if not unicodedata.combining(c))
    txt = re.sub(r"\s+", " ", txt)
    return txt


def _to_str(v: object) -> Optional[str]:
    if v is None:
        return None
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    s = str(v).strip()
    return s or None


def _to_int(v: object) -> Optional[int]:
    if v is None or v == "":
        return None
    try:
        return int(float(v))
    except (ValueError, TypeError):
        return None


def _detect_familia(equipo: Optional[str]) -> Optional[str]:
    if not equipo:
        return None
    txt = _norm(equipo)
    mapping = {
        "monitor": "Monitores",
        "ventilador": "Ventiladores",
        "desfibrilador": "Desfibriladores",
        "anestesia": "M Anestesia",
        "incubadora": "Incubadoras",
        "dialisis": "M Diálisis",
        "diálisis": "M Diálisis",
    }
    for k, fam in mapping.items():
        if k in txt:
            return fam
    return None


def _buscar_fila_encabezado(ws, max_filas: int = 25) -> int:
    """Busca la primera fila que contenga 'N° Inventario' y 'Serie'."""
    for r in range(1, min(max_filas, ws.max_row) + 1):
        valores = [_norm(c.value) for c in ws[r]]
        joined = " | ".join(valores)
        tiene_inv = "n inventario" in joined or "n° inventario" in joined or "no inventario" in joined
        tiene_serie = any(v == "serie" for v in valores)
        if tiene_inv and tiene_serie:
            return r
    raise ValueError("No se encontró fila de encabezados (N° Inventario + Serie) en la hoja")


def _mapear_columnas_pmp(ws, fila_header: int):
    """Devuelve {col_idx: ('campo'|'mes', valor)} y meses por índice."""
    mapping: dict[int, tuple[str, object]] = {}
    headers = [(_norm(c.value), c.column) for c in ws[fila_header]]
    meses_norm = {_norm(m): i + 1 for i, m in enumerate(MESES)}
    meses_norm.update({_norm(m): i + 1 for i, m in enumerate(MESES_LARGO)})

    for nombre, col in headers:
        if not nombre or nombre in IGNORAR_COLUMNAS:
            continue
        if nombre in COLUMNAS_EQUIPO:
            mapping[col] = ("campo", COLUMNAS_EQUIPO[nombre])
        elif nombre in meses_norm:
            mapping[col] = ("mes", meses_norm[nombre])
    return mapping


def _mapear_columnas_registro(ws, fila_header_meses: int):
    """En Registro_MP-2026 los meses suelen ocupar dos columnas (P, R) por mes.
    Se asume que la fila de encabezados tiene los nombres de mes en celdas
    fusionadas y la fila siguiente contiene 'P' y 'R' como sub-encabezados.
    Devuelve dict[mes_num] = (col_p, col_r).
    """
    meses_norm = {_norm(m): i + 1 for i, m in enumerate(MESES)}
    meses_norm.update({_norm(m): i + 1 for i, m in enumerate(MESES_LARGO)})

    # Recolectar bloques de mes en la fila de encabezados (con merge handling)
    bloques: dict[int, list[int]] = {}
    actual_mes: Optional[int] = None
    for c in ws[fila_header_meses]:
        nm = _norm(c.value)
        if nm in meses_norm:
            actual_mes = meses_norm[nm]
            bloques.setdefault(actual_mes, []).append(c.column)
        elif actual_mes is not None and c.value is None:
            # extender el bloque del mes anterior (merge)
            bloques[actual_mes].append(c.column)
        else:
            actual_mes = None

    # Mapear sub-encabezados P/R en la fila siguiente
    sub_fila = fila_header_meses + 1
    sub_headers = {c.column: _norm(c.value) for c in ws[sub_fila]}

    resultado: dict[int, tuple[Optional[int], Optional[int]]] = {}
    for mes, cols in bloques.items():
        col_p = col_r = None
        for c in cols:
            tag = sub_headers.get(c, "")
            if tag == "p" and col_p is None:
                col_p = c
            elif tag == "r" and col_r is None:
                col_r = c
        if col_p is None and len(cols) >= 1:
            col_p = cols[0]
        if col_r is None and len(cols) >= 2:
            col_r = cols[1]
        resultado[mes] = (col_p, col_r)
    return resultado


def _codigo_p_valido(v: Optional[str]) -> Optional[str]:
    if v is None:
        return None
    val = v.strip()
    if val == "":
        return None
    if val in CODIGOS_P_VALIDOS:
        return val
    # Normalización tolerante
    upper = val.upper()
    if upper in CODIGOS_P_VALIDOS:
        return upper
    return None


def _codigo_r_valido(v: Optional[str]) -> Optional[str]:
    if v is None:
        return None
    val = v.strip()
    if val == "":
        return None
    if val in CODIGOS_R_VALIDOS:
        return val
    # Aceptar Cn con espacios o minúsculas
    upper = val.upper().replace(" ", "")
    if upper in CODIGOS_R_VALIDOS:
        return upper
    # "si" -> "Si"
    title = val.title()
    if title in CODIGOS_R_VALIDOS:
        return title
    return None


def cargar_archivo_maestro(db: Session, ruta_xlsm: Path, anio: int = AÑO_DEFECTO) -> dict:
    """Carga el archivo y persiste equipos + programación mensual.

    Estrategia: borra y recarga TODO. Mantenemos eventos/pendientes existentes
    relinkeando por id_planilla si coincide, pero por simplicidad ante un
    archivo maestro: borrado total. Documentado en README.
    """
    if not ruta_xlsm.exists():
        raise FileNotFoundError(f"No existe el archivo: {ruta_xlsm}")

    logger.info("Cargando archivo %s", ruta_xlsm)
    wb = load_workbook(ruta_xlsm, data_only=True, keep_vba=True)

    if HOJA_PMP not in wb.sheetnames:
        raise ValueError(f"Falta hoja {HOJA_PMP}")
    ws_pmp = wb[HOJA_PMP]

    fila_header_pmp = _buscar_fila_encabezado(ws_pmp)
    mapa_pmp = _mapear_columnas_pmp(ws_pmp, fila_header_pmp)

    advertencias: list[str] = []
    equipos_creados = 0
    slots_vacios = 0
    programacion_filas = 0

    # Limpieza completa antes de recargar (las FK con CASCADE limpian programacion)
    db.query(ProgramacionMensual).delete()
    db.query(Equipo).delete()
    db.flush()

    # Indexar equipos por id_planilla para posterior cruce con registro
    equipos_por_id_planilla: dict[int, Equipo] = {}

    for r in range(fila_header_pmp + 1, ws_pmp.max_row + 1):
        fila = {col: ws_pmp.cell(row=r, column=col).value for col in mapa_pmp.keys()}
        if all(v is None or str(v).strip() == "" for v in fila.values()):
            continue

        eq = Equipo()
        prog_mes: dict[int, str] = {}
        for col, (tipo, target) in mapa_pmp.items():
            valor = fila.get(col)
            if tipo == "campo":
                if target == "id_planilla":
                    setattr(eq, target, _to_int(valor))
                else:
                    setattr(eq, target, _to_str(valor))
            elif tipo == "mes":
                cod = _codigo_p_valido(_to_str(valor))
                if cod:
                    prog_mes[target] = cod
                elif valor not in (None, ""):
                    advertencias.append(
                        f"Fila {r}: código P inválido '{valor}' en mes {target}"
                    )

        eq.es_slot_vacio = not eq.n_inventario
        eq.familia = _detect_familia(eq.equipo)

        if eq.es_slot_vacio:
            slots_vacios += 1

        db.add(eq)
        db.flush()  # obtener id
        equipos_creados += 1
        if eq.id_planilla is not None:
            equipos_por_id_planilla[eq.id_planilla] = eq

        for mes, cod_p in prog_mes.items():
            db.add(ProgramacionMensual(
                equipo_id=eq.id, anio=anio, mes=mes, codigo_p=cod_p, codigo_r=None,
            ))
            programacion_filas += 1

    # Hoja de Registro: agregar codigo_r (y override de codigo_p si hay)
    if HOJA_REGISTRO in wb.sheetnames:
        ws_reg = wb[HOJA_REGISTRO]
        try:
            fila_header_reg = _buscar_fila_encabezado(ws_reg)
        except ValueError:
            advertencias.append(f"Hoja {HOJA_REGISTRO}: no se detectó encabezado")
            fila_header_reg = None

        if fila_header_reg is not None:
            mapa_reg_equipo = _mapear_columnas_pmp(ws_reg, fila_header_reg)

            # Para los meses: buscar una fila por encima/igual con nombres de mes
            fila_meses = None
            for r_try in range(max(1, fila_header_reg - 3), fila_header_reg + 1):
                vals = [_norm(c.value) for c in ws_reg[r_try]]
                if any(v in {_norm(m) for m in MESES} | {_norm(m) for m in MESES_LARGO} for v in vals):
                    fila_meses = r_try
                    break
            mapa_meses_reg: dict[int, tuple[Optional[int], Optional[int]]] = {}
            if fila_meses is not None:
                mapa_meses_reg = _mapear_columnas_registro(ws_reg, fila_meses)

            # Columna que identifica al equipo: preferimos id_planilla, luego n_inventario
            col_id = next(
                (c for c, (t, n) in mapa_reg_equipo.items() if t == "campo" and n == "id_planilla"),
                None,
            )
            col_inv = next(
                (c for c, (t, n) in mapa_reg_equipo.items() if t == "campo" and n == "n_inventario"),
                None,
            )

            for r in range(fila_header_reg + 1, ws_reg.max_row + 1):
                id_pl = _to_int(ws_reg.cell(row=r, column=col_id).value) if col_id else None
                eq = equipos_por_id_planilla.get(id_pl) if id_pl is not None else None

                if eq is None and col_inv is not None:
                    inv = _to_str(ws_reg.cell(row=r, column=col_inv).value)
                    if inv:
                        eq = (
                            db.query(Equipo)
                            .filter(Equipo.n_inventario == inv)
                            .first()
                        )
                if eq is None:
                    continue

                for mes, (col_p, col_r) in mapa_meses_reg.items():
                    val_p = _to_str(ws_reg.cell(row=r, column=col_p).value) if col_p else None
                    val_r = _to_str(ws_reg.cell(row=r, column=col_r).value) if col_r else None
                    cod_p = _codigo_p_valido(val_p)
                    cod_r = _codigo_r_valido(val_r)

                    if cod_p is None and cod_r is None and val_p in (None, "") and val_r in (None, ""):
                        continue
                    if val_p not in (None, "") and cod_p is None:
                        advertencias.append(
                            f"Registro fila {r} mes {mes}: código P inválido '{val_p}'"
                        )
                    if val_r not in (None, "") and cod_r is None:
                        advertencias.append(
                            f"Registro fila {r} mes {mes}: código R inválido '{val_r}'"
                        )

                    prog = (
                        db.query(ProgramacionMensual)
                        .filter(
                            ProgramacionMensual.equipo_id == eq.id,
                            ProgramacionMensual.anio == anio,
                            ProgramacionMensual.mes == mes,
                        )
                        .first()
                    )
                    if prog is None:
                        prog = ProgramacionMensual(
                            equipo_id=eq.id, anio=anio, mes=mes,
                            codigo_p=cod_p, codigo_r=cod_r,
                        )
                        db.add(prog)
                        programacion_filas += 1
                    else:
                        if cod_p is not None:
                            prog.codigo_p = cod_p
                        if cod_r is not None:
                            prog.codigo_r = cod_r

    db.commit()
    logger.info(
        "Carga OK: %d equipos (%d slots vacíos), %d filas de programación, %d advertencias",
        equipos_creados, slots_vacios, programacion_filas, len(advertencias),
    )

    return {
        "equipos_creados": equipos_creados,
        "equipos_actualizados": 0,
        "slots_vacios": slots_vacios,
        "programacion_filas": programacion_filas,
        "advertencias": advertencias[:50],  # limitar
    }
