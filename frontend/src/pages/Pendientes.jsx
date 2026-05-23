import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { api } from '../api.js';

export default function Pendientes() {
  const [items, setItems] = useState([]);
  const [filtros, setFiltros] = useState({ ejecutor: '', servicio: '', solo_vencidos: false, estado: '' });
  const [ejecutores, setEjecutores] = useState([]);
  const [servicios, setServicios] = useState([]);

  const [showForm, setShowForm] = useState(false);
  const [equipoQ, setEquipoQ] = useState('');
  const [equipos, setEquipos] = useState([]);
  const [nuevo, setNuevo] = useState({
    equipo_id: '',
    fecha: new Date().toISOString().slice(0, 10),
    descripcion: '',
    ejecutor: '',
    fecha_compromiso: '',
    estado: 'abierto',
  });
  const [error, setError] = useState(null);

  useEffect(() => {
    api.ejecutores().then(setEjecutores);
    api.servicios().then(setServicios).catch(() => setServicios([]));
  }, []);

  function recargar() {
    const params = {};
    if (filtros.ejecutor) params.ejecutor = filtros.ejecutor;
    if (filtros.servicio) params.servicio = filtros.servicio;
    if (filtros.solo_vencidos) params.solo_vencidos = 'true';
    if (filtros.estado) params.estado = filtros.estado;
    api.listarPendientes(params).then(setItems).catch((e) => setError(e.message));
  }
  useEffect(recargar, [filtros.ejecutor, filtros.servicio, filtros.solo_vencidos, filtros.estado]);

  async function crear(e) {
    e.preventDefault();
    setError(null);
    try {
      await api.crearPendiente({
        ...nuevo,
        equipo_id: Number(nuevo.equipo_id),
        fecha_compromiso: nuevo.fecha_compromiso || null,
        ejecutor: nuevo.ejecutor || null,
      });
      setShowForm(false);
      setNuevo((n) => ({ ...n, descripcion: '', equipo_id: '' }));
      setEquipoQ('');
      setEquipos([]);
      recargar();
    } catch (err) {
      setError(err.message);
    }
  }

  async function buscar() {
    if (!equipoQ.trim()) return;
    const res = await api.buscarEquipos(equipoQ.trim());
    setEquipos(res);
  }

  async function cerrar(id) {
    await api.actualizarPendiente(id, { estado: 'cerrado' });
    recargar();
  }
  async function eliminar(id) {
    if (!confirm('¿Eliminar pendiente?')) return;
    await api.eliminarPendiente(id);
    recargar();
  }

  return (
    <div className="space-y-6">
      <div className="card">
        <div className="flex justify-between items-start flex-wrap gap-3">
          <h2 className="text-lg font-semibold">Pendientes</h2>
          <button className="btn-primary" onClick={() => setShowForm((v) => !v)}>
            {showForm ? 'Cancelar' : '+ Nuevo pendiente'}
          </button>
        </div>

        <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mt-4">
          <div>
            <label className="label">Ejecutor</label>
            <select className="input" value={filtros.ejecutor} onChange={(e) => setFiltros({ ...filtros, ejecutor: e.target.value })}>
              <option value="">Todos</option>
              {ejecutores.map((n) => <option key={n}>{n}</option>)}
            </select>
          </div>
          <div>
            <label className="label">Servicio</label>
            <select className="input" value={filtros.servicio} onChange={(e) => setFiltros({ ...filtros, servicio: e.target.value })}>
              <option value="">Todos</option>
              {servicios.map((s) => <option key={s}>{s}</option>)}
            </select>
          </div>
          <div>
            <label className="label">Estado</label>
            <select className="input" value={filtros.estado} onChange={(e) => setFiltros({ ...filtros, estado: e.target.value })}>
              <option value="">Todos</option>
              <option value="abierto">Abierto</option>
              <option value="cerrado">Cerrado</option>
            </select>
          </div>
          <div className="flex items-end">
            <label className="inline-flex items-center gap-2 text-sm">
              <input type="checkbox" checked={filtros.solo_vencidos} onChange={(e) => setFiltros({ ...filtros, solo_vencidos: e.target.checked })} />
              Solo vencidos
            </label>
          </div>
        </div>
      </div>

      {showForm && (
        <div className="card">
          <h3 className="font-semibold mb-3">Nuevo pendiente</h3>
          <form onSubmit={crear} className="grid grid-cols-2 gap-3">
            <div className="col-span-2">
              <label className="label">Equipo (buscar por N° Inv. o Serie)</label>
              <div className="flex gap-2">
                <input className="input" value={equipoQ} onChange={(e) => setEquipoQ(e.target.value)} placeholder="Buscar…" />
                <button type="button" className="btn-secondary" onClick={buscar}>Buscar</button>
              </div>
              {equipos.length > 0 && (
                <ul className="mt-2 border rounded divide-y text-sm max-h-40 overflow-auto">
                  {equipos.map((eq) => (
                    <li key={eq.id}>
                      <button type="button" className="w-full text-left p-2 hover:bg-slate-50" onClick={() => { setNuevo((n) => ({ ...n, equipo_id: eq.id })); setEquipos([]); setEquipoQ(`${eq.n_inventario} — ${eq.equipo}`); }}>
                        {eq.n_inventario} — {eq.equipo}
                      </button>
                    </li>
                  ))}
                </ul>
              )}
            </div>
            <div>
              <label className="label">Fecha</label>
              <input type="date" className="input" value={nuevo.fecha} onChange={(e) => setNuevo({ ...nuevo, fecha: e.target.value })} required />
            </div>
            <div>
              <label className="label">Fecha compromiso</label>
              <input type="date" className="input" value={nuevo.fecha_compromiso} onChange={(e) => setNuevo({ ...nuevo, fecha_compromiso: e.target.value })} />
            </div>
            <div>
              <label className="label">Ejecutor</label>
              <select className="input" value={nuevo.ejecutor} onChange={(e) => setNuevo({ ...nuevo, ejecutor: e.target.value })}>
                <option value="">Sin asignar</option>
                {ejecutores.map((n) => <option key={n}>{n}</option>)}
              </select>
            </div>
            <div>
              <label className="label">Estado</label>
              <select className="input" value={nuevo.estado} onChange={(e) => setNuevo({ ...nuevo, estado: e.target.value })}>
                <option value="abierto">Abierto</option>
                <option value="cerrado">Cerrado</option>
              </select>
            </div>
            <div className="col-span-2">
              <label className="label">Descripción</label>
              <textarea className="input" rows={2} value={nuevo.descripcion} onChange={(e) => setNuevo({ ...nuevo, descripcion: e.target.value })} required />
            </div>
            <div className="col-span-2">
              <button className="btn-primary" disabled={!nuevo.equipo_id}>Guardar pendiente</button>
            </div>
          </form>
        </div>
      )}

      {error && <div className="card bg-red-50 text-red-700 ring-red-200">{error}</div>}

      <div className="card overflow-x-auto">
        <table className="min-w-full text-sm">
          <thead className="bg-slate-100 text-xs uppercase text-slate-600">
            <tr>
              <th className="px-2 py-1.5 text-left">Fecha</th>
              <th className="px-2 py-1.5 text-left">Equipo</th>
              <th className="px-2 py-1.5 text-left">Descripción</th>
              <th className="px-2 py-1.5 text-left">Ejecutor</th>
              <th className="px-2 py-1.5 text-left">Compromiso</th>
              <th className="px-2 py-1.5 text-left">Estado</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {items.length === 0 && (
              <tr><td colSpan={7} className="text-center text-slate-500 py-6">Sin pendientes.</td></tr>
            )}
            {items.map((p) => {
              const vencido = p.estado === 'abierto' && p.fecha_compromiso && p.fecha_compromiso < new Date().toISOString().slice(0, 10);
              return (
                <tr key={p.id} className={`border-t ${vencido ? 'bg-red-50' : ''}`}>
                  <td className="px-2 py-1.5">{p.fecha}</td>
                  <td className="px-2 py-1.5">
                    <Link to={`/equipo/${p.equipo_id}`} className="text-brand-600 hover:underline">#{p.equipo_id}</Link>
                  </td>
                  <td className="px-2 py-1.5">{p.descripcion}</td>
                  <td className="px-2 py-1.5">{p.ejecutor || '—'}</td>
                  <td className="px-2 py-1.5">{p.fecha_compromiso || '—'}</td>
                  <td className="px-2 py-1.5">
                    <span className={`badge ${p.estado === 'abierto' ? (vencido ? 'bg-red-100 text-red-700' : 'bg-amber-100 text-amber-700') : 'bg-green-100 text-green-700'}`}>
                      {p.estado}
                    </span>
                  </td>
                  <td className="px-2 py-1.5 text-right space-x-1">
                    {p.estado === 'abierto' && (
                      <button className="btn-secondary !py-1 !px-2 text-xs" onClick={() => cerrar(p.id)}>Cerrar</button>
                    )}
                    <button className="btn-danger !py-1 !px-2 text-xs" onClick={() => eliminar(p.id)}>Eliminar</button>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
