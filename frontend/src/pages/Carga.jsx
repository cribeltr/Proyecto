import { useState } from 'react';
import { api } from '../api.js';

export default function Carga() {
  const [file, setFile] = useState(null);
  const [resultado, setResultado] = useState(null);
  const [error, setError] = useState(null);
  const [cargando, setCargando] = useState(false);

  async function onSubmit(e) {
    e.preventDefault();
    if (!file) return;
    setCargando(true);
    setError(null);
    setResultado(null);
    try {
      const r = await api.cargar(file);
      setResultado(r);
    } catch (err) {
      setError(err.message);
    } finally {
      setCargando(false);
    }
  }

  return (
    <div className="space-y-6 max-w-3xl">
      <div className="card">
        <h2 className="text-lg font-semibold mb-2">Carga del archivo maestro</h2>
        <p className="text-sm text-slate-600 mb-4">
          Suba el archivo <code>ProgramaciónMP_2026.xlsm</code>. Se leen las hojas{' '}
          <strong>PMP_2026</strong> y <strong>Registro_MP-2026</strong>. Las columnas{' '}
          <em>Responsable MP</em> y <em>Observación</em> se ignoran. Se importan todas las
          filas, incluyendo slots vacíos.
        </p>
        <form onSubmit={onSubmit} className="space-y-3">
          <input
            type="file"
            accept=".xlsm"
            onChange={(e) => setFile(e.target.files?.[0] ?? null)}
            className="block w-full text-sm file:mr-3 file:rounded-md file:border-0
                       file:bg-brand-600 file:text-white file:px-4 file:py-2
                       file:hover:bg-brand-700 file:cursor-pointer"
          />
          <button className="btn-primary" disabled={!file || cargando}>
            {cargando ? 'Cargando…' : 'Cargar archivo'}
          </button>
        </form>
      </div>

      {error && <div className="card bg-red-50 text-red-700 ring-red-200">{error}</div>}

      {resultado && (
        <div className="card space-y-3">
          <h3 className="font-semibold text-green-700">Carga completada</h3>
          <ul className="text-sm space-y-1">
            <li><strong>Archivo:</strong> {resultado.archivo}</li>
            <li><strong>Equipos creados:</strong> {resultado.equipos_creados}</li>
            <li><strong>Slots vacíos preservados:</strong> {resultado.slots_vacios}</li>
            <li><strong>Filas de programación:</strong> {resultado.programacion_filas}</li>
          </ul>
          {resultado.advertencias?.length > 0 && (
            <details className="text-sm">
              <summary className="cursor-pointer text-amber-700 font-medium">
                Advertencias ({resultado.advertencias.length})
              </summary>
              <ul className="list-disc ml-6 mt-2 space-y-0.5">
                {resultado.advertencias.map((a, i) => <li key={i}>{a}</li>)}
              </ul>
            </details>
          )}
        </div>
      )}
    </div>
  );
}
