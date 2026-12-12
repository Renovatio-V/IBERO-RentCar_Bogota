(function () {
  'use strict';

  var API_BASE_URL = 'http://127.0.0.1:5000/api';

  async function apiRequest(method, path, jsonBody, expectedStatus) {
    method = String(method || 'GET').toUpperCase();
    if (method !== 'GET' && method !== 'POST' && method !== 'PUT' && method !== 'DELETE') {
      throw new Error('El método de la solicitud debe ser GET, POST, PUT o DELETE.');
    }
    if (method === 'GET' && jsonBody !== undefined) {
      throw new Error('Las solicitudes GET no pueden incluir un cuerpo JSON.');
    }

    var options = {
      method: method,
      credentials: 'include',
      headers: {}
    };
    if (jsonBody !== undefined) {
      options.headers['Content-Type'] = 'application/json';
      options.body = JSON.stringify(jsonBody);
    }

    var response;
    try {
      response = await fetch(API_BASE_URL + '/' + String(path || '').replace(/^\/+/, ''), options);
    } catch (error) {
      throw new Error('No se pudo conectar con el servidor de RENTCAR. Verifica que el backend esté ejecutándose en http://127.0.0.1:5000.');
    }

    var data = null;
    try {
      data = await response.json();
    } catch (error) {
      data = null;
    }

    if (data && Object.prototype.hasOwnProperty.call(data, 'error')) {
      var apiError = new Error(String(data.error) + ' (HTTP ' + response.status + ')');
      apiError.status = response.status;
      apiError.apiMessage = String(data.error);
      throw apiError;
    }
    if (!response.ok) {
      var httpError = new Error('La solicitud a la API falló (HTTP ' + response.status + ').');
      httpError.status = response.status;
      throw httpError;
    }
    if (expectedStatus && response.status !== expectedStatus) {
      var unexpectedStatusError = new Error('La API respondió con un estado inesperado (HTTP ' + response.status + ').');
      unexpectedStatusError.status = response.status;
      throw unexpectedStatusError;
    }
    return data;
  }

  window.apiRequest = apiRequest;
}());
