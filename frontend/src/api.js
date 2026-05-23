const BASE = '/api';

async function request(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
    ...options,
  });
  if (!res.ok) {
    let detail;
    try {
      detail = (await res.json()).detail;
    } catch {
      detail = res.statusText;
    }
    throw new Error(typeof detail === 'string' ? detail : JSON.stringify(detail));
  }
  if (res.status === 204) return null;
  return res.json();
}

export const api = {
  // Equipos
  buscarEquipos: (q, exacto = false) =>
    request(`/equipos/buscar?q=${encodeURIComponent(q)}&exacto=${exacto}`),
  listarEquipos: (params = {}) => {
    const qs = new URLSearchParams(params).toString();
    return request(`/equipos/${qs ? `?${qs}` : ''}`);
  },
  fichaEquipo: (id) => request(`/equipos/${id}`),

  // Eventos
  crearEventoMP: (data) => request('/eventos/mp', { method: 'POST', body: JSON.stringify(data) }),
  crearEventoEnvioST: (data) =>
    request('/eventos/envio-st', { method: 'POST', body: JSON.stringify(data) }),
  crearEventoSolicitudTrabajo: (data) =>
    request('/eventos/solicitud-trabajo', { method: 'POST', body: JSON.stringify(data) }),
  crearEventoRecepcion: (data) =>
    request('/eventos/recepcion', { method: 'POST', body: JSON.stringify(data) }),
  crearEventoReparacion: (data) =>
    request('/eventos/reparacion', { method: 'POST', body: JSON.stringify(data) }),

  // Pendientes
  listarPendientes: (params = {}) => {
    const qs = new URLSearchParams(params).toString();
    return request(`/pendientes/${qs ? `?${qs}` : ''}`);
  },
  crearPendiente: (data) =>
    request('/pendientes/', { method: 'POST', body: JSON.stringify(data) }),
  actualizarPendiente: (id, data) =>
    request(`/pendientes/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  eliminarPendiente: (id) => request(`/pendientes/${id}`, { method: 'DELETE' }),

  // Dashboard
  dashboard: () => request('/dashboard/'),

  // Catálogos
  ejecutores: () => request('/catalogos/ejecutores'),
  causales: () => request('/catalogos/causales'),
  familias: () => request('/catalogos/familias'),
  resultadosMP: () => request('/catalogos/resultados-mp'),
  servicios: () => request('/catalogos/servicios'),

  // Carga
  cargar: async (file) => {
    const fd = new FormData();
    fd.append('archivo', file);
    const res = await fetch('/api/carga/', { method: 'POST', body: fd });
    if (!res.ok) {
      const t = await res.text();
      throw new Error(t || res.statusText);
    }
    return res.json();
  },
};
