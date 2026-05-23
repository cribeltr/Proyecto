import { Routes, Route, NavLink, Navigate } from 'react-router-dom';
import Dashboard from './pages/Dashboard.jsx';
import Carga from './pages/Carga.jsx';
import Equipo from './pages/Equipo.jsx';
import EventoNuevo from './pages/EventoNuevo.jsx';
import Pendientes from './pages/Pendientes.jsx';

const navItems = [
  { to: '/', label: 'Dashboard', end: true },
  { to: '/carga', label: 'Carga maestro' },
  { to: '/eventos/nuevo', label: 'Nuevo evento' },
  { to: '/pendientes', label: 'Pendientes' },
];

export default function App() {
  return (
    <div className="min-h-screen flex flex-col">
      <header className="bg-brand-700 text-white shadow">
        <div className="mx-auto max-w-7xl px-4 py-3 flex items-center gap-6 flex-wrap">
          <h1 className="text-lg font-semibold tracking-tight">
            Gestión MP — Equipos biomédicos HHHA
          </h1>
          <nav className="flex gap-1 ml-auto">
            {navItems.map((n) => (
              <NavLink
                key={n.to}
                to={n.to}
                end={n.end}
                className={({ isActive }) =>
                  `rounded px-3 py-1.5 text-sm transition ${
                    isActive ? 'bg-white text-brand-700' : 'hover:bg-brand-600'
                  }`
                }
              >
                {n.label}
              </NavLink>
            ))}
          </nav>
        </div>
      </header>

      <main className="flex-1 mx-auto w-full max-w-7xl px-4 py-6">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/carga" element={<Carga />} />
          <Route path="/equipo/:id" element={<Equipo />} />
          <Route path="/eventos/nuevo" element={<EventoNuevo />} />
          <Route path="/pendientes" element={<Pendientes />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>

      <footer className="border-t bg-white text-xs text-slate-500 py-2 text-center">
        Aplicación local · SQLite · FastAPI · React
      </footer>
    </div>
  );
}
