import { useEffect, useMemo, useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { api } from '../api.js';

const TIPOS = [
  { value: 'MP', label: 'Mantención preventiva' },
  { value: 'EnvioST', label: 'Envío a servicio técnico' },
  { value: 'SolicitudTrabajo', label: 'Solicitud de trabajo' },
  { value: 'Recepcion', label: 'Recepción' },
  { value: 'Reparacion', label: 'Reparación' },
];

const ESTADOS = ['operativo', 'no operativo'];

export default function EventoNuevo() {
  const [params] = useSearchParams();
  const equipoIdParam = params.get('equipo') || '';
  const navigate = useNavigate();

  const [tipo, setTipo] = useState('MP');
  const [equipoQ, setEquipoQ] = useState('');
  const [equipos, setEquipos] = useState([]);
  const [equipoId, setEquipoId] = useState(equipoIdParam);
  const [equipoSel, setEquipoSel] = useState(null);

  const [ejecutores, setEjecutores] = useState([]);
  const [resultadosMP, setResultadosMP] = useState([]);

  const today = new Date().toISOString().slice(0, 10);
  const [form, setForm] = useState({
    fecha: today,
    resultado: 'Si',
    ejecutor: '',
    observacion: '',
    estado_equipo: 'operativo',
    numero_envio: '',
    empresa: '',
    folio_solicitud: '',
    folio_guia_despacho: '',
    comentario: '',
    anio: new Date().getFullYear(),
    mes: new Date().getMonth() + 1,
  });

  const [error, setError] = useState(null);
  const [ok, setOk] = useState(null);
  const [enviando, setEnviando] = useState(false);

  useEffect(() => {
    api.ejecutores().then(setEjecutores);
    api.resultadosMP().then(setResultadosMP);
  }, []);

  useEffect(() => {
    if (equipoIdParam) {
      api.fichaEquipo(equipoIdParam).then((eq) => {
        setEquipoSel(eq);
        setEquipoId(eq.id);
      });
    }
  }, [equipoIdParam]);

  async function buscarEquipo() {
    if (!equipoQ.trim()) return;
    const res = await api.buscarEquipos(equipoQ.trim());
    setEquipos(res);
  }

  function elegirEquipo(eq) {
    setEquipoSel(eq);
    setEquipoId(eq.id);
    setEquipos([]);
  }

  function up(k, v) {
    setForm((f) => ({ ...f, [k]: v }));
  }

  async function submit(e) {
    e.preventDefault();
    setError(null);
    setOk(null);
    if (!equipoId) {
      setError('Debe seleccionar un equipo');
      return;
    }
    setEnviando(true);
    try {
      const base = { equipo_id: Number(equipoId), fecha: form.fecha };
      let ev;
      if (tipo === 'MP') {
        ev = await api.crearEventoMP({
          ...base,
          resultado: form.resultado,
          ejecutor: form.ejecutor,
          observacion: form.observacion || null,
          estado_equipo: form.resultado === 'Si' ? form.estado_equipo : null,
          anio: Number(form.anio),
          mes: Number(form.mes),
        });
      } else if (tipo === 'EnvioST') {
        ev = await api.crearEventoEnvioST({
          ...base,
          numero_envio: form.numero_envio,
          empresa: form.empresa,
          ejecutor: form.ejecutor,
          comentario: form.comentario || null,
          estado_equipo: form.estado_equipo,
          folio_solicitud: form.folio_solicitud,
        });
      } else if (tipo === 'SolicitudTrabajo') {
        ev = await api.crearEventoSolicitudTrabajo({
          ...base,
          ejecutor: form.ejecutor,
          folio_solicitud: form.folio_solicitud,
          comentario: form.comentario || null,
        });
      } else if (tipo === 'Recepcion') {
        ev = await api.crearEventoRecepcion({
          ...base,
          numero_envio: form.numero_envio,
          folio_guia_despacho: form.folio_guia_despacho,
          estado_equipo: form.estado_equipo,
        });
      } else if (tipo === 'Reparacion') {
        ev = await api.crearEventoReparacion({
          ...base,
          estado_equipo: form.estado_equipo,
        });
      }
      setOk(`Evento creado (ID ${ev.id})`);
      setTimeout(() => navigate(`/equipo/${equipoId}`), 800);
    } catch (err) {
      setError(err.message);
    } finally {
      setEnviando(false);
    }
  }

  return (
    <div className="space-y-6 max-w-3xl">
      <div className="card">
        <h2 className="text-lg font-semibold mb-3">Nuevo evento</h2>

        <div className="mb-4">
          <label className="label">Tipo de evento</label>
          <select className="input" value={tipo} onChange={(e) => setTipo(e.target.value)}>
            {TIPOS.map((t) => <option key={t.value} value={t.value}>{t.label}</option>)}
          </select>
        </div>

        <div className="mb-4">
          <label className="label">Equipo</label>
          {equipoSel ? (
            <div className="flex items-center gap-3 border rounded p-2 bg-slate-50">
              <div className="flex-1 text-sm">
                <div className="font-medium">{equipoSel.equipo || 'Slot vacío'}</div>
                <div className="text-slate-600">
                  Inv: {equipoSel.n_inventario || '—'} · Serie: {equipoSel.serie || '—'}
                </div>
              </div>
              <button type="button" className="btn-secondary" onClick={() => { setEquipoSel(null); setEquipoId(''); }}>
                Cambiar
              </button>
            </div>
          ) : (
            <>
              <div className="flex gap-2">
                <input
                  className="input"
                  placeholder="Buscar por N° Inventario o N° Serie"
                  value={equipoQ}
                  onChange={(e) => setEquipoQ(e.target.value)}
                  onKeyDown={(e) => e.key === 'Enter' && (e.preventDefault(), buscarEquipo())}
                />
                <button type="button" className="btn-secondary" onClick={buscarEquipo}>Buscar</button>
              </div>
              {equipos.length > 0 && (
                <ul className="mt-2 border rounded divide-y text-sm max-h-48 overflow-auto">
                  {equipos.map((eq) => (
                    <li key={eq.id}>
                      <button
                        type="button"
                        onClick={() => elegirEquipo(eq)}
                        className="w-full text-left p-2 hover:bg-slate-50"
                      >
                        <span className="font-medium">{eq.n_inventario}</span> — {eq.equipo} · {eq.serie}
                      </button>
                    </li>
                  ))}
                </ul>
              )}
            </>
          )}
        </div>

        <form onSubmit={submit} className="grid grid-cols-2 gap-3">
          <div>
            <label className="label">Fecha</label>
            <input type="date" className="input" value={form.fecha} onChange={(e) => up('fecha', e.target.value)} required />
          </div>

          {tipo === 'MP' && (
            <>
              <div>
                <label className="label">Resultado</label>
                <select className="input" value={form.resultado} onChange={(e) => up('resultado', e.target.value)}>
                  {resultadosMP.map((r) => <option key={r}>{r}</option>)}
                </select>
              </div>
              <div>
                <label className="label">Ejecutor</label>
                <select className="input" value={form.ejecutor} onChange={(e) => up('ejecutor', e.target.value)} required>
                  <option value="">Seleccione…</option>
                  {ejecutores.map((n) => <option key={n}>{n}</option>)}
                </select>
              </div>
              <div>
                <label className="label">Año</label>
                <input type="number" className="input" value={form.anio} onChange={(e) => up('anio', e.target.value)} />
              </div>
              <div>
                <label className="label">Mes (1-12)</label>
                <input type="number" min="1" max="12" className="input" value={form.mes} onChange={(e) => up('mes', e.target.value)} />
              </div>
              {form.resultado === 'Si' && (
                <div>
                  <label className="label">Estado del equipo</label>
                  <select className="input" value={form.estado_equipo} onChange={(e) => up('estado_equipo', e.target.value)}>
                    {ESTADOS.map((e) => <option key={e}>{e}</option>)}
                  </select>
                </div>
              )}
              <div className="col-span-2">
                <label className="label">Observación</label>
                <textarea className="input" rows={2} value={form.observacion} onChange={(e) => up('observacion', e.target.value)} />
              </div>
            </>
          )}

          {tipo === 'EnvioST' && (
            <>
              <div><label className="label">N° Envío</label>
                <input className="input" value={form.numero_envio} onChange={(e) => up('numero_envio', e.target.value)} required /></div>
              <div><label className="label">Empresa</label>
                <input className="input" value={form.empresa} onChange={(e) => up('empresa', e.target.value)} required /></div>
              <div><label className="label">Ejecutor</label>
                <select className="input" value={form.ejecutor} onChange={(e) => up('ejecutor', e.target.value)} required>
                  <option value="">Seleccione…</option>
                  {ejecutores.map((n) => <option key={n}>{n}</option>)}
                </select></div>
              <div><label className="label">Folio solicitud</label>
                <input className="input" value={form.folio_solicitud} onChange={(e) => up('folio_solicitud', e.target.value)} required /></div>
              <div><label className="label">Estado equipo (en ST)</label>
                <select className="input" value={form.estado_equipo} onChange={(e) => up('estado_equipo', e.target.value)}>
                  {ESTADOS.map((e) => <option key={e}>{e}</option>)}
                </select></div>
              <div className="col-span-2"><label className="label">Comentario</label>
                <textarea className="input" rows={2} value={form.comentario} onChange={(e) => up('comentario', e.target.value)} /></div>
            </>
          )}

          {tipo === 'SolicitudTrabajo' && (
            <>
              <div><label className="label">Ejecutor asignado</label>
                <select className="input" value={form.ejecutor} onChange={(e) => up('ejecutor', e.target.value)} required>
                  <option value="">Seleccione…</option>
                  {ejecutores.map((n) => <option key={n}>{n}</option>)}
                </select></div>
              <div><label className="label">Folio solicitud</label>
                <input className="input" value={form.folio_solicitud} onChange={(e) => up('folio_solicitud', e.target.value)} required /></div>
              <div className="col-span-2"><label className="label">Comentario</label>
                <textarea className="input" rows={2} value={form.comentario} onChange={(e) => up('comentario', e.target.value)} /></div>
              <div className="col-span-2 text-sm text-slate-600">
                Estado del equipo: <strong>no operativo</strong> (fijo)
              </div>
            </>
          )}

          {tipo === 'Recepcion' && (
            <>
              <div><label className="label">N° Envío</label>
                <input className="input" value={form.numero_envio} onChange={(e) => up('numero_envio', e.target.value)} required /></div>
              <div><label className="label">Folio guía de despacho</label>
                <input className="input" value={form.folio_guia_despacho} onChange={(e) => up('folio_guia_despacho', e.target.value)} required /></div>
              <div><label className="label">Estado equipo</label>
                <select className="input" value={form.estado_equipo} onChange={(e) => up('estado_equipo', e.target.value)}>
                  {ESTADOS.map((e) => <option key={e}>{e}</option>)}
                </select></div>
            </>
          )}

          {tipo === 'Reparacion' && (
            <div><label className="label">Estado equipo</label>
              <select className="input" value={form.estado_equipo} onChange={(e) => up('estado_equipo', e.target.value)}>
                {ESTADOS.map((e) => <option key={e}>{e}</option>)}
              </select></div>
          )}

          <div className="col-span-2 flex gap-3 mt-2">
            <button className="btn-primary" disabled={enviando}>{enviando ? 'Guardando…' : 'Guardar evento'}</button>
            {ok && <span className="text-green-700 text-sm self-center">{ok}</span>}
          </div>
        </form>

        {error && <div className="mt-3 text-red-700 text-sm">{error}</div>}
      </div>
    </div>
  );
}
