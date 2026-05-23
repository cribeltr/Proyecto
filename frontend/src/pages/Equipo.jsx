import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { api } from '../api.js';

const MESES = ['Ene','Feb','Mar','Abr','May','Jun','Jul','Ago','Sep','Oct','Nov','Dic'];

function codigoColor(c) {
  if (!c) return 'bg-slate-100 text-slate-500';
  if (c === 'Si' || c === 'Si-RA') return 'bg-green-100 text-green-700';
  if (c === 'No') return 'bg-red-100 text-red-700';
  if (c.startsWith('C')) return 'bg-amber-100 text-amber-700';
  if (c === 'X' || c === 'PM') return 'bg-brand-100 text-brand-700';
  if (c === 'R' || c === 'RA') return 'bg-purple-100 text-purple-700';
  if (c === 'FS' || c === 'Baja' || c === 'NU') return 'bg-slate-200 text-slate-700';
  return 'bg-slate-100 text-slate-700';
}

export default function Equipo() {
  const { id } = useParams();
  const [eq, setEq] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    api.fichaEquipo(id).then(setEq).catch((e) => setError(e.message));
  }, [id]);

  if (error) return <div className="card bg-red-50 text-red-700 ring-red-200">{error}</div>;
  if (!eq) return <div className="card">Cargando…</div>;

  // Programación por (anio, mes) -> {p, r}
  const progMap = new Map();
  for (const p of eq.programacion) {
    progMap.set(`${p.anio}-${p.mes}`, p);
  }
  const anios = Array.from(new Set(eq.programacion.map((p) => p.anio))).sort();

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-start gap-4 flex-wrap">
        <div>
          <Link to="/" className="text-sm text-brand-600 hover:underline">← Volver al dashboard</Link>
          <h2 className="text-2xl font-bold mt-1">
            {eq.equipo || 'Slot vacío'} {eq.es_slot_vacio && <span className="badge bg-slate-200 text-slate-700 align-middle">slot</span>}
          </h2>
          <p className="text-slate-600">
            N° Inventario: <strong>{eq.n_inventario || '—'}</strong> · Serie: <strong>{eq.serie || '—'}</strong>
          </p>
        </div>
        <Link to={`/eventos/nuevo?equipo=${eq.id}`} className="btn-primary">+ Nuevo evento</Link>
      </div>

      <section className="card grid grid-cols-2 md:grid-cols-4 gap-3 text-sm">
        <Field label="ID planilla" value={eq.id_planilla} />
        <Field label="N° Carpeta" value={eq.n_carpeta} />
        <Field label="Servicio" value={eq.servicio} />
        <Field label="Unidad" value={eq.unidad} />
        <Field label="Ubicación" value={eq.ubicacion} />
        <Field label="Procedencia" value={eq.procedencia} />
        <Field label="Marca" value={eq.marca} />
        <Field label="Modelo" value={eq.modelo} />
        <Field label="Año instalación" value={eq.anio_instalacion} />
        <Field label="Vida útil residual" value={eq.vida_util_residual} />
        <Field label="Clasificación" value={eq.clasificacion} />
        <Field label="ENU/Baja" value={eq.enu_baja} />
        <Field label="Frecuencia MP" value={eq.frecuencia_mp} />
        <Field label="Familia" value={eq.familia} />
      </section>

      <section className="card">
        <h3 className="font-semibold mb-3">Programación anual</h3>
        {anios.length === 0 && <p className="text-sm text-slate-500">Sin programación cargada.</p>}
        {anios.map((anio) => (
          <div key={anio} className="mb-4">
            <h4 className="text-sm font-medium mb-2">{anio}</h4>
            <div className="grid grid-cols-12 gap-1">
              {MESES.map((m, i) => {
                const k = `${anio}-${i + 1}`;
                const p = progMap.get(k);
                return (
                  <div key={k} className="rounded border bg-slate-50 p-1.5 text-center text-xs">
                    <div className="font-medium text-slate-600">{m}</div>
                    <div className="mt-1 flex flex-col gap-0.5">
                      <span className={`badge justify-center ${codigoColor(p?.codigo_p)}`}>
                        P: {p?.codigo_p || '—'}
                      </span>
                      <span className={`badge justify-center ${codigoColor(p?.codigo_r)}`}>
                        R: {p?.codigo_r || '—'}
                      </span>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        ))}
      </section>

      <section className="card">
        <h3 className="font-semibold mb-3">Historial de eventos ({eq.eventos.length})</h3>
        {eq.eventos.length === 0 && <p className="text-sm text-slate-500">Sin eventos.</p>}
        {eq.eventos.length > 0 && (
          <table className="min-w-full text-sm">
            <thead className="bg-slate-100 text-xs uppercase text-slate-600">
              <tr>
                <th className="px-2 py-1.5 text-left">Fecha</th>
                <th className="px-2 py-1.5 text-left">Tipo</th>
                <th className="px-2 py-1.5 text-left">Resultado / Detalle</th>
                <th className="px-2 py-1.5 text-left">Ejecutor</th>
                <th className="px-2 py-1.5 text-left">Estado equipo</th>
                <th className="px-2 py-1.5 text-left">Reprog.</th>
                <th className="px-2 py-1.5 text-left">Observación</th>
              </tr>
            </thead>
            <tbody>
              {eq.eventos.map((e) => (
                <tr key={e.id} className="border-t">
                  <td className="px-2 py-1.5">{e.fecha}</td>
                  <td className="px-2 py-1.5">{e.tipo}</td>
                  <td className="px-2 py-1.5">
                    {e.tipo === 'MP' && e.resultado}
                    {e.tipo === 'EnvioST' && `Envío #${e.numero_envio} · ${e.empresa || ''} · Folio ${e.folio_solicitud}`}
                    {e.tipo === 'SolicitudTrabajo' && `Folio ${e.folio_solicitud}`}
                    {e.tipo === 'Recepcion' && `Envío #${e.numero_envio} · GD ${e.folio_guia_despacho}`}
                    {e.tipo === 'Reparacion' && '—'}
                  </td>
                  <td className="px-2 py-1.5">{e.ejecutor || '—'}</td>
                  <td className="px-2 py-1.5">{e.estado_equipo || '—'}</td>
                  <td className="px-2 py-1.5">
                    {e.mes_destino ? `${MESES[e.mes_destino - 1]}/${e.anio_destino}` : '—'}
                  </td>
                  <td className="px-2 py-1.5 text-slate-600">{e.observacion || e.comentario || ''}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>

      <section className="card">
        <h3 className="font-semibold mb-3">Pendientes abiertos</h3>
        {eq.pendientes.filter((p) => p.estado === 'abierto').length === 0 && (
          <p className="text-sm text-slate-500">Sin pendientes abiertos.</p>
        )}
        <ul className="space-y-2 text-sm">
          {eq.pendientes
            .filter((p) => p.estado === 'abierto')
            .map((p) => (
              <li key={p.id} className="border rounded p-2">
                <div className="font-medium">{p.descripcion}</div>
                <div className="text-xs text-slate-600">
                  Fecha: {p.fecha} · Compromiso: {p.fecha_compromiso || '—'} · Ejecutor: {p.ejecutor || '—'}
                </div>
              </li>
            ))}
        </ul>
      </section>
    </div>
  );
}

function Field({ label, value }) {
  return (
    <div>
      <div className="text-xs uppercase text-slate-500">{label}</div>
      <div className="font-medium">{value || '—'}</div>
    </div>
  );
}
