// SIGESAT - Main JavaScript

/**
 * Fetch consolidated report data from /reportes/datos.
 * @param {Object} filtros - { cliente_id, servicio_id, fecha_desde, fecha_hasta }
 * @returns {Promise<Array>} Array of dimension objects with promedios
 */
function cargarReportes(filtros) {
    var params = new URLSearchParams();
    if (filtros.cliente_id) params.set('cliente_id', filtros.cliente_id);
    if (filtros.servicio_id) params.set('servicio_id', filtros.servicio_id);
    if (filtros.fecha_desde) params.set('fecha_desde', filtros.fecha_desde);
    if (filtros.fecha_hasta) params.set('fecha_hasta', filtros.fecha_hasta);
    return fetch('/reportes/datos?' + params.toString()).then(function (r) { return r.json(); });
}

/**
 * Fetch trend data from /reportes/tendencias/datos.
 * @param {Object} filtros - { servicio_id, meses }
 * @returns {Promise<Array>} Array of { periodo, prom_importancia, prom_satisfaccion }
 */
function cargarTendencias(filtros) {
    var params = new URLSearchParams();
    if (filtros.servicio_id) params.set('servicio_id', filtros.servicio_id);
    params.set('meses', filtros.meses || '12');
    return fetch('/reportes/tendencias/datos?' + params.toString()).then(function (r) { return r.json(); });
}
