import { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { api } from '../api.js';

const MESES = ['Ene','Feb','Mar','Abr','May','Jun','Jul','Ago','Sep','Oct','Nov','Dic'];

function Tile({ label, value, color = 'brand' }) {
  const colors = {
    brand: 'bg-brand-50 text-brand-700 ring-brand-100',
    green: 'bg-green-50 text-green-700 ring-green-100',
    amber: 'bg-amber-50 text-amber-700 ring-amber-100',
    red: 'bg-red-50 text-red-700 ring-red-100',
    slate: 'bg-slate-100 text-slate-700 ring-slate-200',
  };
  return (
    <div className={`card ring-1 ${colors[color]}`}>
      <div className="text-xs uppercase tracking-wide opacity-80">{label}</div>
      <div className="text-3xl font-bold mt-1">{value ?? '—'}</div>
    </div>
  );
}

export default function Dashboard() {
  const navigate = useNavigate();
  const [metrics, setMetrics] = useState(null);
  const [equipos, setEquipos] = useState([]);
  const [familias, setFamilias] = useState([]);
  const [servicios, setServicios] = useState([]);
  const [ejecutores, setEjecutores] = useState([]);
  const [filtros, setFiltros] = useState({ familia: '', servicio: '', ejecutor: '' });
  const [q, setQ] = useState('');
  const [error, setError] = useState(null);

  useEffect(() => {
    Promise.all([
      api.dashboard(),
      api.familias(),
      api.servicios().catch(() => []),
      api.ejecutores(),
    ])
      .then(([m, f, s, e]) => {
        setMetrics(m);
        setFamilias(f);
        setServicios(s);
        setEjecutores(e);
      })
      .catch((err) => setError(err.message));
  }, []);

  useEffect(() => {
    const params = {};
    if (filtros.familia) params.familia = filtros.familia;
    if (filtros.servicio) params.servicio = filtros.servicio;
    api.listarEquipos(params).then(setEquipos).catch((e) => setError(e.message));
  }, [filtros.familia, filtros.servicio]);

  async function buscar(e) {
    e.preventDefault();
    if (!q.trim()) return;
    try {
      const res = await api.buscarEquipos(q.trim());
      if (res.length === 1) navigate(`/equipo/${res[0].id}`);
      else setEquipos(res);
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div className="space-y-6">
      {error && (
        <div className="card bg-red-50 text-red-700 ring-red-200">{error}</div>
      )}

      <section className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
        <Tile label="Total equipos" value={metrics?.total_equipos} />
        <Tile label="Slots vacíos" value={metrics?.total_slots_vacios} color="slate" />
        <Tile
          label={`MP programadas ${metrics ? MESES[metrics.mes - 1] : ''}`}
          value={metrics?.mp_programadas_mes}
          color="brand"
        />
        <Tile label="MP realizadas" value={metrics?.mp_realizadas_mes} color="green" />
        <Tile label="MP reprogramadas" value={metrics?.mp_reprogramadas_mes} color="amber" />
        <Tile label="Pendientes vencidos" value={metrics?.pendientes_vencidos} color="red" />
      </section>

      <section className="card">
        <form onSubmit={buscar} className="flex flex-wrap gap-3 items-end">
          <div className="flex-1 min-w-[240px]">
            <label className="label">Buscar equipo (N° Inventario o N° Serie)</label>
            <input
              className="input"
              placeholder="Ej. 12345 o 5BX..."
              value={q}
              onChange={(e) => setQ(e.target.value)}
            />
          </div>
          <button className="btn-primary" type="submit">Buscar</button>
          <div className="w-px h-10 bg-slate-200 mx-2" />
          <div>
            <label className="label">Familia</label>
            <select
              className="input"
              value={filtros.familia}
              onChange={(e) => setFiltros((f) => ({ ...f, familia: e.target.value }))}
            >
              <option value="">Todas</option>
              {familias.map((f) => <option key={f}>{f}</option>)}
            </select>
          </div>
          <div>
            <label className="label">Servicio</label>
            <select
              className="input"
              value={filtros.servicio}
              onChange={(e) => setFiltros((f) => ({ ...f, servicio: e.target.value }))}
            >
              <option value="">Todos</option>
              {servicios.map((s) => <option key={s}>{s}</option>)}
            </select>
          </div>
        </form>
      </section>

      <section className="card overflow-x-auto">
        <h2 className="font-semibold mb-3">Equipos ({equipos.length})</h2>
        <table className="min-w-full text-sm">
          <thead className="bg-slate-100 text-slate-600 uppercase text-xs">
            <tr>
              <th className="px-2 py-1.5 text-left">ID</th>
              <th className="px-2 py-1.5 text-left">N° Inv.</th>
              <th className="px-2 py-1.5 text-left">Equipo</th>
              <th className="px-2 py-1.5 text-left">Servicio</th>
              <th className="px-2 py-1.5 text-left">Ubicación</th>
              <th className="px-2 py-1.5 text-left">Marca/Modelo</th>
              <th className="px-2 py-1.5 text-left">Serie</th>
              <th className="px-2 py-1.5 text-left">Familia</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {equipos.length === 0 && (
              <tr><td colSpan={9} className="text-center text-slate-500 py-6">
                Sin equipos para mostrar. Use el filtro o cargue el archivo maestro.
              </td></tr>
            )}
            {equipos.map((e) => (
              <tr key={e.id} className="border-t hover:bg-slate-50">
                <td className="px-2 py-1.5">{e.id_planilla ?? e.id}</td>
                <td className="px-2 py-1.5 font-medium">{e.n_inventario}</td>
                <td className="px-2 py-1.5">{e.equipo}</td>
                <td className="px-2 py-1.5">{e.servicio}</td>
                <td className="px-2 py-1.5">{e.ubicacion}</td>
                <td className="px-2 py-1.5">{[e.marca, e.modelo].filter(Boolean).join(' / ')}</td>
                <td className="px-2 py-1.5">{e.serie}</td>
                <td className="px-2 py-1.5">{e.familia}</td>
                <td className="px-2 py-1.5 text-right">
                  <Link to={`/equipo/${e.id}`} className="text-brand-600 hover:underline">
                    Ver ficha →
                  </Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </div>
  );
}
