/* RENTCAR — JS mínimo: navegación básica, modal de reserva, filtros y contador */
(function () {
  'use strict';

  var CARS = {
    duster: { name: 'Renault Duster', meta: 'SUV · Gris', rating: '4.9', trips: '64 viajes', price: 185000, img: 'img/renault-duster.jpg', images: [
      { src: 'img/renault-duster.jpg', alt: 'Renault Duster 2024, vista frontal' },
      { src: 'img/duster-rear-angle.jpg', alt: 'Renault Duster 2024, vista trasera' },
      { src: 'img/duster-front-angle.jpg', alt: 'Renault Duster 2024, vista frontal lateral' }
    ], seats: '5 puestos', transmission: 'Automático', mileage: 'Ilimitados', year: '2024', fuel: 'Gasolina' },
    cx30:   { name: 'Mazda CX-30',    meta: 'SUV · Plata', rating: '4.8', trips: '47 viajes', price: 230000, img: 'img/mazda-cx30.jpg', images: [
      { src: 'img/mazda-cx30.jpg', alt: 'Mazda CX-30, vista frontal' },
      { src: 'img/mazda-cx30-rear.jpg', alt: 'Mazda CX-30, vista trasera' },
      { src: 'img/mazda-cx30-front-angle.jpg', alt: 'Mazda CX-30, vista frontal lateral' }
    ], seats: '5 puestos', transmission: 'Automático', mileage: '250 km/día', year: '2024', fuel: 'Gasolina' },
    onix:   { name: 'Chevrolet Onix', meta: 'Compacto · Negro', rating: '4.7', trips: '81 viajes', price: 145000, img: 'img/chevrolet-onix.jpg', images: [
      { src: 'img/chevrolet-onix.jpg', alt: 'Chevrolet Onix 2023, vista frontal' },
      { src: 'img/chevrolet-onix-angle.jpg', alt: 'Chevrolet Onix, vista frontal lateral' },
      { src: 'img/chevrolet-onix-2022.jpg', alt: 'Chevrolet Onix, vista lateral' }
    ], seats: '5 puestos', transmission: 'Mecánico', mileage: '200 km/día', year: '2023', fuel: 'Gasolina' },
    mini:   { name: 'MINI Cooper',    meta: 'Premium · Blanco', rating: '4.9', trips: '32 viajes', price: 275000, img: 'img/mini-cooper.jpg', images: [
      { src: 'img/mini-cooper.jpg', alt: 'MINI Cooper 2024, vista frontal' },
      { src: 'img/mini-cooper-rear.jpg', alt: 'MINI Cooper 2024, vista trasera' },
      { src: 'img/mini-cooper-angle.jpg', alt: 'MINI Cooper, vista lateral' }
    ], seats: '4 puestos', transmission: 'Automático', mileage: '200 km/día', year: '2024', fuel: 'Gasolina' }
  };
  var catalogVehicles = Object.create(null);
  var SERVICE_RATE = 0.08, DELIVERY_FEE = 25000;
  var LOGIN_EMAIL_STORAGE_KEY = 'rentcar-login-email';

  function rememberLoginEmail(email, remember) {
    if (remember) {
      window.localStorage.setItem(LOGIN_EMAIL_STORAGE_KEY, email);
    } else {
      window.localStorage.removeItem(LOGIN_EMAIL_STORAGE_KEY);
    }
  }

  function syncRememberedLoginEmail(email) {
    if (window.localStorage.getItem(LOGIN_EMAIL_STORAGE_KEY)) {
      window.localStorage.setItem(LOGIN_EMAIL_STORAGE_KEY, email);
    }
  }

  function fmt(n) {
    return '$' + Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, '.');
  }
  function parseDateOnly(value) {
    var parts = String(value).split('-').map(Number);
    return new Date(Date.UTC(parts[0], parts[1] - 1, parts[2]));
  }
  function formatDateOnly(value, month) {
    return new Intl.DateTimeFormat('es-CO', {
      day: 'numeric',
      month: month || 'short',
      year: 'numeric',
      timeZone: 'UTC'
    }).format(parseDateOnly(value));
  }
  function formatDateRange(start, end) {
    return formatDateOnly(start) + ' – ' + formatDateOnly(end);
  }
  function icon(path, size) {
    size = size || 20;
    return '<svg width="' + size + '" height="' + size + '" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + path + '</svg>';
  }
  var I = {
    star: '<path d="m12 3 2.7 5.5 6.1.9-4.4 4.3 1 6.1-5.4-2.9-5.4 2.9 1-6.1-4.4-4.3 6.1-.9Z"></path>',
    check: '<path d="m5 12 4 4L19 6"></path>',
    close: '<path d="m6 6 12 12M18 6 6 18"></path>',
    pin: '<path d="M20 10c0 5-8 11-8 11S4 15 4 10a8 8 0 1 1 16 0Z"></path><circle cx="12" cy="10" r="2.5"></circle>',
    car: '<path d="M5 17h14l1-5-2-5H6l-2 5 1 5Z"></path><path d="M7 7l1-3h8l1 3M7 17v3M17 17v3M4 12h16"></path>',
    shield: '<path d="M12 3 4 6v6c0 5 3.5 8 8 10 4.5-2 8-5 8-10V6Z"></path><path d="m8.5 12 2.2 2.2 4.8-5"></path>',
    arrow: '<path d="m5 12 14 0m-5-5 5 5-5 5"></path>',
    trash: '<path d="M3 6h18"></path><path d="M8 6V4h8v2"></path><path d="m19 6-1 14H6L5 6"></path><path d="M10 11v5M14 11v5"></path>'
  };

  var notificationToggle = document.getElementById('notification-toggle'),
      notificationPanel = document.getElementById('notifications-panel');
  if (notificationToggle && notificationPanel) {
    var notificationTabs = Array.prototype.slice.call(notificationPanel.querySelectorAll('[role="tab"]')),
        notificationBadge = notificationToggle.querySelector('.notification-badge');

    function updateInboxCount(panelId, tab) {
      var unreadCount = notificationPanel.querySelectorAll('#' + panelId + ' [data-inbox-item].is-unread').length,
          count = tab.querySelector('.notification-tab-count');
      count.textContent = unreadCount;
      if (panelId === 'notifications-content') {
        notificationBadge.textContent = unreadCount;
        notificationBadge.hidden = unreadCount === 0;
        notificationToggle.setAttribute('aria-label', unreadCount ?
          'Notificaciones, ' + unreadCount + ' sin leer' : 'Notificaciones');
      }
    }

    function selectNotificationTab(selectedTab, moveFocus) {
      notificationTabs.forEach(function (tab) {
        var selected = tab === selectedTab;
        tab.setAttribute('aria-selected', selected);
        tab.tabIndex = selected ? 0 : -1;
        notificationPanel.querySelector('#' + tab.getAttribute('aria-controls')).hidden = !selected;
      });
      if (moveFocus) selectedTab.focus();
    }

    function closeNotifications(restoreFocus) {
      notificationPanel.hidden = true;
      notificationToggle.setAttribute('aria-expanded', 'false');
      if (restoreFocus) notificationToggle.focus();
    }

    notificationToggle.addEventListener('click', function () {
      var opening = notificationPanel.hidden;
      notificationPanel.hidden = !opening;
      notificationToggle.setAttribute('aria-expanded', opening ? 'true' : 'false');
      if (opening) notificationTabs.find(function (tab) {
        return tab.getAttribute('aria-selected') === 'true';
      }).focus();
    });
    notificationPanel.querySelector('.notification-close').addEventListener('click', function () {
      closeNotifications(true);
    });
    notificationPanel.addEventListener('click', function (e) {
      var item = e.target.closest('[data-inbox-item]');
      if (item) {
        item.classList.remove('is-unread');
        item.querySelector('.notification-unread').removeAttribute('aria-label');
        notificationTabs.forEach(function (tab) {
          updateInboxCount(tab.getAttribute('aria-controls'), tab);
        });
      }
      if (e.target.closest('[data-mark-all]')) {
        notificationPanel.querySelectorAll('#notifications-content [data-inbox-item].is-unread').forEach(function (unreadItem) {
          unreadItem.classList.remove('is-unread');
          unreadItem.querySelector('.notification-unread').removeAttribute('aria-label');
        });
        updateInboxCount('notifications-content', notificationTabs[0]);
      }
    });
    notificationTabs.forEach(function (tab) {
      tab.addEventListener('click', function () { selectNotificationTab(tab, false); });
      tab.addEventListener('keydown', function (e) {
        var index = notificationTabs.indexOf(tab), nextIndex;
        if (e.key === 'ArrowRight') nextIndex = (index + 1) % notificationTabs.length;
        else if (e.key === 'ArrowLeft') nextIndex = (index + notificationTabs.length - 1) % notificationTabs.length;
        else if (e.key === 'Home') nextIndex = 0;
        else if (e.key === 'End') nextIndex = notificationTabs.length - 1;
        else return;
        e.preventDefault();
        selectNotificationTab(notificationTabs[nextIndex], true);
      });
    });
    document.addEventListener('click', function (e) {
      if (!notificationPanel.hidden && !e.target.closest('.notification-menu')) closeNotifications(false);
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && !notificationPanel.hidden) closeNotifications(true);
    });
  }

  function showToast(title, sub) {
    var root = document.getElementById('toast-root');
    if (!root) return;
    root.innerHTML =
      '<div class="toast" role="status"><span>' + icon(I.check) + '</span>' +
      '<div><b>' + title + '</b><small>' + sub + '</small></div>' +
      '<button type="button" aria-label="Cerrar" onclick="this.parentNode.remove()">' + icon(I.close, 16) + '</button></div>';
    setTimeout(function () { root.innerHTML = ''; }, 6000);
  }

  function openDetail(key, vehicleId) {
    var car = CARS[key];
    var catalogVehicle = catalogVehicles[key];
    var root = document.getElementById('modal-root');
    if (!car || !root) return;
    if (catalogVehicle) car = Object.assign({}, car, { price: catalogVehicle.tarifa_dia });
    var images = (car.images || [{ src: car.img, alt: car.name }]).map(function (image) {
      return { src: image.src, alt: image.alt };
    });
    if (catalogVehicle && images.length) {
      images[0].src = catalogVehicle.imagen_url;
    }

    root.innerHTML =
      '<div class="modal-backdrop"><section class="car-detail-modal" role="dialog" aria-modal="true" aria-label="Detalles de ' + car.name + '">' +
        '<button class="close-button" type="button" aria-label="Cerrar" id="detail-close">' + icon(I.close) + '</button>' +
        '<div class="detail-gallery">' +
          '<button class="detail-main-image" type="button" id="detail-image" aria-label="Ver imagen completa">' +
            '<img alt="' + images[0].alt + '" src="' + images[0].src + '">' +
          '</button>' +
          '<div class="detail-thumbnails" aria-label="Galería del vehículo">' +
            images.map(function (image, index) {
              return '<button type="button" class="detail-thumbnail' + (index === 0 ? ' selected' : '') + '" data-index="' + index + '" aria-label="Vista ' + (index + 1) + ' de ' + car.name + '" aria-pressed="' + (index === 0) + '">' +
                '<img alt="" src="' + image.src + '"></button>';
            }).join('') +
          '</div>' +
        '</div>' +
        '<div class="detail-content">' +
          '<div class="detail-heading"><div><span class="overline">' + car.meta + '</span><h2>' + car.name + '</h2></div>' +
            '<div class="rating">' + icon(I.star, 14) + car.rating + ' <small>' + car.trips + '</small></div></div>' +
          '<div class="detail-spec-grid">' +
            '<div><small>PUESTOS</small><strong>' + car.seats + '</strong></div>' +
            '<div><small>CAJA</small><strong>' + car.transmission + '</strong></div>' +
            '<div><small>KILOMETRAJE</small><strong>' + car.mileage + '</strong></div>' +
            '<div><small>AÑO</small><strong>' + car.year + '</strong></div>' +
            '<div><small>COMBUSTIBLE</small><strong>' + car.fuel + '</strong></div>' +
            '<div><small>TIPO</small><strong>' + car.meta.split(' · ')[0] + '</strong></div>' +
          '</div>' +
          '<div class="detail-footer"><div><small>DESDE</small><strong>' + fmt(car.price) + '</strong><span> / día</span></div>' +
            '<button class="primary" type="button" id="detail-book">Alquilar vehículo ' + icon(I.arrow) + '</button></div>' +
        '</div></section></div>';

    var backdrop = root.firstElementChild;
    var modal = backdrop.firstElementChild;
    var activeImageIndex = 0;
    var mainImage = backdrop.querySelector('#detail-image img');
    var close = function () { root.innerHTML = ''; };

    backdrop.querySelector('#detail-close').onclick = close;
    backdrop.onclick = function (e) { if (e.target === backdrop) close(); };
    backdrop.querySelectorAll('.detail-thumbnail').forEach(function (thumb) {
      thumb.onclick = function () {
        activeImageIndex = Number(thumb.dataset.index);
        mainImage.src = images[activeImageIndex].src;
        mainImage.alt = images[activeImageIndex].alt;
        backdrop.querySelectorAll('.detail-thumbnail').forEach(function (item) {
          var selected = item === thumb;
          item.classList.toggle('selected', selected);
          item.setAttribute('aria-pressed', selected);
        });
      };
    });
    backdrop.querySelector('#detail-book').onclick = function () {
      close();
      openBooking(key, Number(vehicleId));
    };
    backdrop.querySelector('#detail-image').onclick = function () {
      var imageModal = document.createElement('div');
      imageModal.className = 'image-lightbox';
      imageModal.setAttribute('role', 'dialog');
      imageModal.setAttribute('aria-modal', 'true');
      imageModal.innerHTML = '<button type="button" aria-label="Cerrar imagen">' + icon(I.close) + '</button><img alt="' + images[activeImageIndex].alt + '" src="' + images[activeImageIndex].src + '">';
      backdrop.appendChild(imageModal);
      imageModal.querySelector('button').onclick = function () { imageModal.remove(); };
      imageModal.onclick = function (e) { if (e.target === imageModal) imageModal.remove(); };
    };
  }

  function openBooking(key, vehicleId) {
    var car = CARS[key];
    var root = document.getElementById('modal-root');
    if (!car || !root) return;
    if (!Number.isInteger(vehicleId) || vehicleId < 1) {
      console.error('La reserva no puede continuar porque el vehículo no tiene un ID válido.');
      return;
    }

    function dateValue(date) {
      return date.getFullYear() + '-' +
        String(date.getMonth() + 1).padStart(2, '0') + '-' +
        String(date.getDate()).padStart(2, '0');
    }
    function followingDate(value) {
      var parts = value.split('-');
      return dateValue(new Date(Number(parts[0]), Number(parts[1]) - 1, Number(parts[2]) + 1));
    }
    var now = new Date();
    var today = dateValue(new Date(now.getFullYear(), now.getMonth(), now.getDate()));
    var tomorrow = followingDate(today);

    root.innerHTML =
      '<div class="modal-backdrop"><section class="booking-modal" role="dialog" aria-modal="true">' +
        '<button class="close-button" type="button" aria-label="Cerrar" id="bk-close">' + icon(I.close) + '</button>' +
        '<div class="booking-car"><div class="booking-photo"><img alt="' + car.name + '" src="' + car.img + '"></div>' +
        '<div><span class="overline">' + car.meta + '</span><h2>' + car.name + '</h2>' +
        '<div class="rating">' + icon(I.star, 14) + car.rating + ' <small>' + car.trips + '</small></div></div></div>' +
        '<div class="booking-grid"><div class="booking-options">' +
          '<span class="overline">1. ELIGE LAS FECHAS</span>' +
          '<div class="two-fields">' +
            '<label>Recogida<input type="date" id="bk-from" min="' + today + '" value="' + today + '" required></label>' +
            '<label>Devolución<input type="date" id="bk-to" min="' + tomorrow + '" value="' + tomorrow + '" required></label>' +
          '</div>' +
          '<span class="overline">2. ¿DÓNDE LO RECIBES?</span>' +
          '<button class="delivery-option selected" type="button" data-fee="' + DELIVERY_FEE + '" data-delivery="DOMICILIO">' +
            '<span>' + icon(I.pin) + '</span><div><b>En mi ubicación actual</b><small>Calle 85 #11–53, Bogotá</small></div><i>' + icon(I.check, 14) + '</i></button>' +
          '<button class="delivery-option" type="button" data-fee="0" data-delivery="SEDE">' +
            '<span>' + icon(I.car) + '</span><div><b>Recoger en sede</b><small>Calle 93B #13–30 · Sin costo</small></div><i></i></button>' +
          '<div class="included">' + icon(I.shield) + '<p><b>Protección esencial incluida</b><br><small>Asistencia 24/7 y cobertura básica.</small></p></div>' +
        '</div>' +
        '<aside class="estimate">' +
          '<span class="overline">ESTIMADO DEL ALQUILER</span>' +
          '<div class="estimate-days"><strong id="est-days">3</strong><span>días<small id="est-range"></small></span></div>' +
          '<div class="estimate-line"><span id="est-mult"></span><b id="est-base"></b></div>' +
          '<div class="estimate-line"><span>Tarifa de servicio</span><b id="est-service"></b></div>' +
          '<div class="estimate-line"><span>Entrega</span><b id="est-delivery"></b></div>' +
          '<div class="estimate-total"><span>Total estimado</span><strong id="est-total"></strong></div>' +
          '<p class="auth-error" id="bk-error" role="alert" hidden></p>' +
          '<button class="primary wide" type="button" id="bk-confirm">Confirmar alquiler ' + icon(I.arrow) + '</button>' +
          '<small class="fine-print">Este valor es solo un estimado; el total final lo calcula el servidor. No se procesan pagos aquí.</small>' +
        '</aside></div></section></div>';

    var bd = root.firstElementChild;
    var from = bd.querySelector('#bk-from'), to = bd.querySelector('#bk-to');
    var bookingError = bd.querySelector('#bk-error');

    function fee() {
      var s = bd.querySelector('.delivery-option.selected');
      return s ? +s.dataset.fee : 0;
    }
    function recalc() {
      var days = Math.max(1, Math.round((new Date(to.value) - new Date(from.value)) / 86400000) || 1);
      var base = car.price * days, service = base * SERVICE_RATE, f = fee();
      bd.querySelector('#est-days').textContent = days;
      bd.querySelector('#est-range').textContent = from.value + ' — ' + to.value;
      bd.querySelector('#est-mult').textContent = fmt(car.price) + ' × ' + days + (days === 1 ? ' día' : ' días');
      bd.querySelector('#est-base').textContent = fmt(base);
      bd.querySelector('#est-service').textContent = fmt(service);
      bd.querySelector('#est-delivery').textContent = f ? fmt(f) : 'Gratis';
      bd.querySelector('#est-total').textContent = fmt(base + service + f);
    }
    function clearBookingError() {
      bookingError.hidden = true;
      bookingError.textContent = '';
    }
    function close() { root.innerHTML = ''; }

    bd.querySelector('#bk-close').onclick = close;
    bd.onclick = function (e) { if (e.target === bd) close(); };
    from.onchange = function () {
      if (from.value) {
        to.min = followingDate(from.value);
        if (!to.value || to.value < to.min) to.value = to.min;
      }
      clearBookingError();
      recalc();
    };
    to.onchange = function () {
      clearBookingError();
      recalc();
    };
    bd.querySelectorAll('.delivery-option').forEach(function (btn) {
      btn.onclick = function () {
        bd.querySelectorAll('.delivery-option').forEach(function (b) {
          b.classList.remove('selected'); b.querySelector('i').innerHTML = '';
        });
        btn.classList.add('selected');
        btn.querySelector('i').innerHTML = icon(I.check, 14);
        clearBookingError();
        recalc();
      };
    });
    bd.querySelector('#bk-confirm').onclick = async function () {
      clearBookingError();
      if (!from.value || !to.value || from.value < today || to.value <= from.value) {
        bookingError.textContent = 'Selecciona una fecha de recogida válida y una devolución posterior.';
        bookingError.hidden = false;
        return;
      }

      var deliveryOption = bd.querySelector('.delivery-option.selected');
      var confirmButton = bd.querySelector('#bk-confirm');
      var requestData = {
        vehiculo_id: vehicleId,
        fecha_inicio: from.value,
        fecha_devolucion: to.value,
        entrega: deliveryOption.dataset.delivery
      };
      confirmButton.disabled = true;
      confirmButton.setAttribute('aria-busy', 'true');
      try {
        var response = await window.apiRequest('POST', 'reservas', requestData, 201);
        close();
        showToast('¡Alquiler confirmado!', response.mensaje || 'La reserva fue confirmada.');
      } catch (error) {
        if (error.status === 401) {
          bookingError.textContent = 'Tu sesión expiró. ';
          var loginLink = document.createElement('a');
          loginLink.href = 'index.html';
          loginLink.className = 'link';
          loginLink.textContent = 'Inicia sesión nuevamente.';
          bookingError.appendChild(loginLink);
        } else {
          bookingError.textContent = error.apiMessage || error.message;
        }
        bookingError.hidden = false;
      } finally {
        confirmButton.disabled = false;
        confirmButton.removeAttribute('aria-busy');
      }
    };
    recalc();
  }

  /* Abrir modal al hacer clic en una tarjeta */
  function bindCarCardInteractions(container) {
    container.querySelectorAll('.car-card').forEach(function (card) {
      card.addEventListener('click', function (e) {
        if (e.target.closest('.favorite')) return;
        openDetail(card.dataset.car, card.dataset.id);
      });
      card.querySelector('.favorite').addEventListener('click', function (e) {
        e.stopPropagation();
        e.currentTarget.classList.toggle('faved');
      });
    });
  }
  bindCarCardInteractions(document);

  function createCarCard(vehicle, template) {
    var demo = CARS[vehicle.slug];
    var card = template.cloneNode(true);
    var name = vehicle.nombre || (vehicle.marca + ' ' + vehicle.modelo);
    var specs = card.querySelectorAll('.spec-row span');
    var rating = card.querySelector('.rating');
    var ratingText = rating.childNodes[1];

    card.dataset.car = vehicle.slug;
    card.dataset.id = vehicle.id;
    card.dataset.price = vehicle.tarifa_dia;
    card.dataset.type = vehicle.categoria;
    card.dataset.brand = vehicle.marca;
    card.dataset.color = vehicle.color;

    var image = card.querySelector('.car-image img');
    image.src = vehicle.imagen_url;
    image.alt = name;
    card.querySelector('.car-title .overline').textContent = vehicle.categoria;
    card.querySelector('.car-title h3').textContent = name;
    rating.replaceChild(document.createTextNode(
      demo ? demo.rating : Number(vehicle.calificacion).toFixed(1)
    ), ratingText);
    rating.querySelector('small').textContent = '(' + vehicle.numero_viajes + ')';
    specs[0].lastChild.nodeValue = vehicle.puestos;
    specs[1].lastChild.nodeValue = vehicle.transmision;
    specs[2].lastChild.nodeValue = vehicle.kilometraje;
    card.querySelector('.car-footer strong').textContent = fmt(vehicle.tarifa_dia);

    catalogVehicles[vehicle.slug] = vehicle;
    return card;
  }

  function setCatalogState(grid, state, message, role) {
    grid.hidden = true;
    state.hidden = false;
    state.setAttribute('role', role);
    state.textContent = message;
  }

  function loadVehicleCards(grid, state, template, options) {
    options = options || {};
    grid.innerHTML = '';
    grid.hidden = true;
    grid.setAttribute('aria-busy', 'true');
    state.hidden = false;
    state.setAttribute('role', 'status');
    state.textContent = 'Cargando vehículos...';

    (async function () {
      try {
        var response = await window.apiRequest('GET', 'vehiculos');
        if (!response || !Array.isArray(response.vehiculos)) {
          throw new Error('La respuesta del catálogo no tiene un formato válido.');
        }
        var vehicles = typeof options.limit === 'number' ?
          response.vehiculos.slice(0, options.limit) : response.vehiculos;
        if (vehicles.length === 0) {
          grid.setAttribute('aria-busy', 'false');
          setCatalogState(grid, state, 'No hay vehículos disponibles en este momento.', 'status');
          return;
        }
        vehicles.forEach(function (vehicle) {
          grid.appendChild(createCarCard(vehicle, template));
        });
        bindCarCardInteractions(grid);
        grid.setAttribute('aria-busy', 'false');
        if (options.onLoaded) {
          options.onLoaded(vehicles);
        } else {
          grid.hidden = false;
          state.hidden = true;
        }
      } catch (error) {
        grid.setAttribute('aria-busy', 'false');
        setCatalogState(grid, state, 'No se pudieron cargar los vehículos. ' + error.message, 'alert');
        console.error('No se pudo cargar el catálogo de vehículos:', error);
      }
    }());
  }

  var recommendedGrid = document.querySelector('.home-cars');
  if (recommendedGrid) {
    var recommendedTemplate = recommendedGrid.querySelector('.car-card').cloneNode(true);
    loadVehicleCards(
      recommendedGrid,
      document.getElementById('recommended-state'),
      recommendedTemplate,
      { limit: 3 }
    );
  }

  /* Filtros de Explorar */
  var grid = document.getElementById('car-grid');
  if (grid) {
    var ft = document.getElementById('filter-type'),
        fb = document.getElementById('filter-brand'),
        fc = document.getElementById('filter-color'),
        count = document.getElementById('result-count'),
        catalogState = document.getElementById('catalog-state'),
        cardTemplate = grid.querySelector('.car-card').cloneNode(true),
        catalogLoaded = false;

    function apply() {
      var n = 0;
      grid.querySelectorAll('.car-card').forEach(function (c) {
        var ok = (ft.value === 'Todos' || c.dataset.type === ft.value) &&
                 (fb.value === 'Todas' || c.dataset.brand === fb.value) &&
                 (fc.value === 'Todos' || c.dataset.color === fc.value);
        c.style.display = ok ? '' : 'none';
        if (ok) n++;
      });
      if (count) count.textContent = n;
      if (catalogLoaded) {
        if (n === 0) {
          setCatalogState(grid, catalogState, 'No hay vehículos que coincidan con los filtros seleccionados.', 'status');
        } else {
          grid.hidden = false;
          catalogState.hidden = true;
        }
      }
    }
    [ft, fb, fc].forEach(function (s) { if (s) s.onchange = apply; });
    var clear = document.getElementById('clear-filters');
    if (clear) clear.onclick = function () {
      ft.value = 'Todos'; fb.value = 'Todas'; fc.value = 'Todos'; apply();
    };

    loadVehicleCards(grid, catalogState, cardTemplate, {
      onLoaded: function () {
        catalogLoaded = true;
        apply();
      }
    });
  }

  var tripsContent = document.getElementById('trips-content');
  if (tripsContent) {
    var tripsState = document.getElementById('trips-state'),
        currentRentals = document.getElementById('current-rentals'),
        upcomingTrips = document.getElementById('upcoming-trips'),
        completedTrips = document.getElementById('completed-trips'),
        currentTemplate = document.getElementById('current-rental-template'),
        tripTemplate = document.getElementById('trip-row-template'),
        currentEmpty = document.getElementById('current-empty'),
        upcomingEmpty = document.getElementById('upcoming-empty'),
        completedEmpty = document.getElementById('completed-empty'),
        deliveryLabels = { DOMICILIO: 'Domicilio', SEDE: 'Sede' },
        statusLabels = {
          EN_CURSO: 'En curso',
          PENDIENTE: 'Pendiente',
          CONFIRMADA: 'Confirmada',
          COMPLETADA: 'Completada',
          CANCELADA: 'Cancelada'
        };

    function setTripData(element, reservation, vehicle) {
      element.dataset.reservationId = reservation.id;
      element.dataset.start = reservation.fecha_inicio;
      element.dataset.end = reservation.fecha_devolucion;
      element.dataset.code = reservation.codigo;
      element.dataset.delivery = reservation.entrega;
      element.dataset.state = reservation.estado;
      element.dataset.total = reservation.total_estimado;
      var image = element.querySelector('img'),
          name = element.querySelector('[data-vehicle-name]'),
          dates = element.querySelector('[data-reservation-dates]');
      image.src = vehicle.imagen_url;
      image.alt = vehicle.nombre;
      name.textContent = vehicle.nombre;
      dates.textContent = formatDateRange(reservation.fecha_inicio, reservation.fecha_devolucion);
      var code = element.querySelector('[data-reservation-code]'),
          delivery = element.querySelector('[data-reservation-delivery]');
      if (code) code.textContent = reservation.codigo;
      if (delivery) {
        delivery.textContent = deliveryLabels[reservation.entrega] || reservation.entrega;
      }
      var meta = element.querySelector('[data-reservation-meta]');
      if (meta) {
        meta.textContent = 'Reserva ' + reservation.codigo + ' · Entrega: ' +
          (deliveryLabels[reservation.entrega] || reservation.entrega);
      }
      element.querySelector('[data-reservation-status]').textContent =
        statusLabels[reservation.estado] || reservation.estado;
      element.querySelector('[data-reservation-total]').textContent =
        fmt(Number(reservation.total_estimado)) + ' COP';
    }

    function makeTripRow(reservation, vehicle, completed) {
      var row = tripTemplate.content.firstElementChild.cloneNode(true);
      setTripData(row, reservation, vehicle);
      row.classList.toggle('completed-trip', completed);
      row.classList.toggle('upcoming-trip', !completed);
      row.setAttribute('role', 'button');
      row.setAttribute('tabindex', '0');
      row.setAttribute('aria-haspopup', 'dialog');
      row.setAttribute('aria-expanded', 'false');
      row.setAttribute(
        'aria-label',
        completed ?
          'Ver resumen de la reserva completada ' + reservation.codigo :
          'Ver resumen y opciones de cancelación para la reserva ' + reservation.codigo
      );
      return row;
    }

    (async function loadTrips() {
      try {
        var responses = await Promise.all([
          window.apiRequest('GET', 'reservas'),
          window.apiRequest('GET', 'vehiculos')
        ]);
        if (!Array.isArray(responses[0].reservas) || !Array.isArray(responses[1].vehiculos)) {
          throw new Error('La respuesta de viajes no tiene el formato esperado.');
        }

        var vehiclesById = Object.create(null);
        responses[1].vehiculos.forEach(function (vehicle) {
          vehiclesById[vehicle.id] = vehicle;
        });
        var current = [],
            upcoming = [],
            completed = [];
        responses[0].reservas.forEach(function (reservation) {
          if (reservation.estado === 'EN_CURSO') current.push(reservation);
          else if (reservation.estado === 'PENDIENTE' || reservation.estado === 'CONFIRMADA') {
            upcoming.push(reservation);
          } else if (reservation.estado === 'COMPLETADA') completed.push(reservation);
        });

        function vehicleFor(reservation) {
          var vehicle = vehiclesById[reservation.vehiculo_id];
          if (!vehicle) {
            throw new Error('No se encontró el vehículo de la reserva ' + reservation.codigo + '.');
          }
          return vehicle;
        }

        current.forEach(function (reservation) {
          var card = currentTemplate.content.firstElementChild.cloneNode(true);
          setTripData(card, reservation, vehicleFor(reservation));
          var finishButton = card.querySelector('[data-finish-rent]'),
              finishError = card.querySelector('[data-finish-error]');
          finishButton.addEventListener('click', async function () {
            if (!window.confirm(
              '¿Confirmas que entregaste al propietario el vehículo de la reserva ' +
              reservation.codigo + ' al propietario?'
            )) return;

            finishButton.disabled = true;
            finishButton.setAttribute('aria-busy', 'true');
            finishError.hidden = true;
            finishError.textContent = '';
            try {
              await window.apiRequest(
                'POST', 'reservas/' + reservation.id + '/finalizar'
              );
              window.location.reload();
            } catch (error) {
              finishError.textContent = error.apiMessage || error.message;
              finishError.hidden = false;
              if (error.status === 401) {
                window.location.href = 'index.html';
              }
            } finally {
              finishButton.disabled = false;
              finishButton.removeAttribute('aria-busy');
            }
          });
          currentRentals.appendChild(card);
        });
        upcoming.forEach(function (reservation) {
          upcomingTrips.appendChild(makeTripRow(reservation, vehicleFor(reservation), false));
        });
        completed.forEach(function (reservation) {
          completedTrips.appendChild(makeTripRow(reservation, vehicleFor(reservation), true));
        });

        currentEmpty.hidden = current.length > 0;
        upcomingEmpty.hidden = upcoming.length > 0;
        completedEmpty.hidden = completed.length > 0;
        tripsState.hidden = true;
        tripsContent.hidden = false;
      } catch (error) {
        console.error('No se pudieron cargar los viajes:', error);
        tripsState.textContent = error.message || 'No se pudieron cargar tus viajes. Intenta de nuevo.';
        tripsState.classList.add('trips-error');
      }
    })();
  }

  var tripSummaryModal = document.getElementById('trip-summary-modal'),
      historyLists = document.querySelectorAll('.history-list');
  if (historyLists.length && tripSummaryModal) {
    var doneTripSummary = tripSummaryModal.querySelector('#trip-summary-done'),
        cancelTripSummary = tripSummaryModal.querySelector('#trip-summary-cancel'),
        tripSummaryError = tripSummaryModal.querySelector('#trip-summary-error'),
        upcomingTrips = document.getElementById('upcoming-trips'),
        upcomingEmpty = document.getElementById('upcoming-empty'),
        activeTrip;

    function closeTripSummaryDialog() {
      var focusTarget = activeTrip && document.contains(activeTrip) ? activeTrip : null;
      tripSummaryModal.hidden = true;
      if (focusTarget) {
        focusTarget.setAttribute('aria-expanded', 'false');
        focusTarget.focus();
      } else if (upcomingTrips) {
        upcomingTrips.focus();
      }
      activeTrip = null;
    }

    function openTripSummary(trip) {
      var startDate = parseDateOnly(trip.dataset.start),
          endDate = parseDateOnly(trip.dataset.end),
          durationDays = Math.round((endDate.getTime() - startDate.getTime()) / 86400000),
          carName = trip.querySelector('h3').textContent.trim(),
          image = trip.querySelector('img'),
          isUpcoming = trip.classList.contains('upcoming-trip');
      if (isNaN(durationDays) || durationDays < 0) {
        showToast('Resumen no disponible', 'No se pudo determinar la duración de la reserva.');
        return;
      }

      if (activeTrip && activeTrip !== trip) activeTrip.setAttribute('aria-expanded', 'false');
      activeTrip = trip;
      tripSummaryModal.querySelector('#trip-summary-image').src = image.getAttribute('src');
      tripSummaryModal.querySelector('#trip-summary-image').alt = carName;
      tripSummaryModal.querySelector('#trip-summary-title').textContent = carName;
      tripSummaryModal.querySelector('#trip-summary-badge-label').textContent =
        isUpcoming ? 'PRÓXIMO VIAJE' : 'AVENTURA COMPLETADA';
      tripSummaryModal.querySelector('[data-summary-completed-icon]').hidden = isUpcoming;
      tripSummaryModal.querySelector('[data-summary-upcoming-icon]').hidden = !isUpcoming;
      tripSummaryModal.querySelector('#trip-summary-dates').textContent =
        formatDateRange(trip.dataset.start, trip.dataset.end);
      tripSummaryModal.querySelector('#trip-summary-memory').textContent =
        (isUpcoming ? 'Reserva ' + (statusLabels[trip.dataset.state] || trip.dataset.state).toLowerCase() :
          'Reserva completada') + ' ' + trip.dataset.code + ' para el ' + carName + '.';
      tripSummaryModal.querySelector('#trip-summary-start-label').textContent =
        isUpcoming ? 'RECOGIDA PREVISTA' : 'FECHA DE ALQUILER';
      tripSummaryModal.querySelector('#trip-summary-end-label').textContent =
        isUpcoming ? 'DEVOLUCIÓN PREVISTA' : 'FIN DEL SERVICIO';
      tripSummaryModal.querySelector('#trip-summary-start-date').textContent =
        formatDateOnly(trip.dataset.start, 'long');
      tripSummaryModal.querySelector('#trip-summary-end-date').textContent =
        formatDateOnly(trip.dataset.end, 'long');
      tripSummaryModal.querySelector('#trip-summary-status').textContent =
        statusLabels[trip.dataset.state] || trip.dataset.state;
      tripSummaryModal.querySelector('#trip-summary-code').textContent = trip.dataset.code;
      tripSummaryModal.querySelector('#trip-summary-total').textContent =
        fmt(Number(trip.dataset.total)) + ' COP';
      tripSummaryModal.querySelector('#trip-summary-delivery').textContent =
        deliveryLabels[trip.dataset.delivery] || trip.dataset.delivery;
      tripSummaryModal.querySelector('#trip-summary-days').textContent =
        durationDays + (durationDays === 1 ? ' día' : ' días');
      tripSummaryModal.querySelector('#trip-summary-footer-copy').textContent =
        isUpcoming ?
          'Puedes cancelar esta reserva desde aquí. Esta demostración no procesa cobros ni reembolsos.' :
          'Resumen de la reserva completada.';
      cancelTripSummary.hidden = !isUpcoming;
      cancelTripSummary.disabled = false;
      cancelTripSummary.removeAttribute('aria-busy');
      tripSummaryError.hidden = true;
      tripSummaryError.textContent = '';
      trip.setAttribute('aria-expanded', 'true');
      tripSummaryModal.hidden = false;
      doneTripSummary.focus();
    }

    historyLists.forEach(function (list) {
      list.addEventListener('click', function (e) {
        var trip = e.target.closest('article.completed-trip, article.upcoming-trip');
        if (trip && list.contains(trip)) openTripSummary(trip);
      });
      list.addEventListener('keydown', function (e) {
        if (e.key !== 'Enter' && e.key !== ' ') return;
        var trip = e.target.closest('article.completed-trip, article.upcoming-trip');
        if (trip && list.contains(trip)) {
          e.preventDefault();
          openTripSummary(trip);
        }
      });
    });
    cancelTripSummary.addEventListener('click', async function () {
      if (!activeTrip || !activeTrip.classList.contains('upcoming-trip')) return;
      var reservationId = activeTrip.dataset.reservationId,
          reservationCode = activeTrip.dataset.code;
      if (!window.confirm(
        '¿Cancelar la reserva ' + reservationCode +
        '? Dejará de aparecer entre tus próximos viajes.'
      )) return;

      cancelTripSummary.disabled = true;
      cancelTripSummary.setAttribute('aria-busy', 'true');
      tripSummaryError.hidden = true;
      tripSummaryError.textContent = '';
      try {
        await window.apiRequest(
          'POST', 'reservas/' + encodeURIComponent(reservationId) + '/cancelar'
        );
        activeTrip.remove();
        activeTrip = null;
        upcomingEmpty.hidden =
          upcomingTrips.querySelectorAll('.upcoming-trip').length > 0;
        tripSummaryModal.hidden = true;
        upcomingTrips.focus();
        showToast(
          'Reserva cancelada',
          'La reserva ' + reservationCode + ' se canceló correctamente.'
        );
      } catch (error) {
        tripSummaryError.textContent = error.apiMessage || error.message;
        tripSummaryError.hidden = false;
        if (error.status === 401) {
          window.location.href = 'index.html';
        }
      } finally {
        if (!tripSummaryModal.hidden) {
          cancelTripSummary.disabled = false;
          cancelTripSummary.removeAttribute('aria-busy');
        }
      }
    });
    doneTripSummary.addEventListener('click', closeTripSummaryDialog);
    tripSummaryModal.addEventListener('click', function (e) {
      if (e.target === tripSummaryModal) closeTripSummaryDialog();
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && !tripSummaryModal.hidden) closeTripSummaryDialog();
    });
  }

  /* Autenticación */
  var loginForm = document.getElementById('login-form');
  if (loginForm) {
    var rememberedLoginEmail = window.localStorage.getItem(LOGIN_EMAIL_STORAGE_KEY);
    if (rememberedLoginEmail) {
      loginForm.elements.email.value = rememberedLoginEmail;
    }

    loginForm.addEventListener('submit', async function (e) {
      e.preventDefault();
      var errorMessage = loginForm.querySelector('#login-error');
      var submitButton = loginForm.querySelector('[type="submit"]');
      errorMessage.hidden = true;
      errorMessage.textContent = '';
      submitButton.disabled = true;
      var email = loginForm.elements.email.value.trim();
      try {
        await window.apiRequest('POST', 'auth/login', {
          email: email,
          contrasena: loginForm.elements.contrasena.value,
          recordarme: loginForm.elements.recordarme.checked
        });
        rememberLoginEmail(email, loginForm.elements.recordarme.checked);
        window.location.href = 'dashboard.html';
      } catch (error) {
        errorMessage.textContent = error.message;
        errorMessage.hidden = false;
      } finally {
        submitButton.disabled = false;
      }
    });
  }

  var logoutButton = document.getElementById('logout-button');
  if (logoutButton) {
    logoutButton.addEventListener('click', async function (e) {
      e.preventDefault();
      if (logoutButton.getAttribute('aria-disabled') === 'true') return;
      var errorMessage = document.getElementById('logout-error');
      errorMessage.hidden = true;
      errorMessage.textContent = '';
      logoutButton.setAttribute('aria-disabled', 'true');
      try {
        await window.apiRequest('POST', 'auth/logout');
        window.location.href = 'index.html';
      } catch (error) {
        errorMessage.textContent = error.message;
        errorMessage.hidden = false;
        logoutButton.removeAttribute('aria-disabled');
      }
    });
  }

  if (document.body.hasAttribute('data-requires-auth')) {
    window.apiRequest('GET', 'auth/me').then(function (response) {
      var user = response.usuario;
      if (!user) return;
      syncRememberedLoginEmail(user.email);
      var nameParts = String(user.nombre || '').trim().split(/\s+/),
          firstName = nameParts[0] || '';
      document.querySelectorAll('.side-profile b').forEach(function (element) {
        element.textContent = user.nombre || '';
      });
      document.querySelectorAll('.side-profile .avatar, .mini-profile .avatar')
        .forEach(function (element) {
          element.textContent = user.iniciales || '—';
        });
      document.querySelectorAll('.mini-profile b').forEach(function (element) {
        element.textContent = firstName;
      });
    }).catch(function (error) {
      if (error.status === 401) {
        window.location.href = 'index.html';
        return;
      }
      console.error('No se pudo validar la sesión:', error);
    });
  }

  /* Perfil cargado y guardado mediante la API. */
  var editProfileButton = document.getElementById('edit-profile'),
      profileEditModal = document.getElementById('profile-edit-modal');
  if (editProfileButton && profileEditModal) {
    var closeProfileEditor = profileEditModal.querySelector('#profile-edit-close'),
        cancelProfileEditor = profileEditModal.querySelector('#profile-edit-cancel'),
        profileEditForm = profileEditModal.querySelector('#profile-edit-form'),
        profileLoadError = document.getElementById('profile-load-error'),
        profileSaveError = document.getElementById('profile-save-error'),
        profileSaveButton = profileEditForm.querySelector('[type="submit"]'),
        previousFocus;

    function renderProfile(profile) {
      var nameParts = String(profile.nombre || '').trim().split(/\s+/).filter(Boolean),
          initials = nameParts.slice(0, 2).map(function (part) {
            return part.charAt(0);
          }).join('').toUpperCase(),
          documentNumber = String(profile.documento || ''),
          documentLabel = profile.tipo_documento || '';

      document.getElementById('profile-name').textContent = profile.nombre;
      document.getElementById('profile-email').textContent = profile.email;
      document.getElementById('profile-phone').textContent = profile.telefono || '—';
      document.getElementById('profile-city').textContent = profile.ciudad || '—';
      document.getElementById('profile-document').textContent =
        documentLabel + (documentNumber.length > 4
          ? ' •••••• ' + documentNumber.slice(-4)
          : (documentNumber ? ' ' + documentNumber : ''));
      document.getElementById('profile-avatar').firstChild.textContent = initials || '—';
      document.getElementById('profile-sidebar-initials').textContent = initials || '—';
      document.getElementById('profile-sidebar-name').textContent = profile.nombre;
      document.getElementById('profile-topbar-initials').textContent = initials || '—';
      document.getElementById('profile-topbar-name').textContent =
        nameParts[0] || profile.nombre;

      profileEditForm.elements.namedItem('nombre').value = profile.nombre || '';
      profileEditForm.elements.namedItem('email').value = profile.email || '';
      profileEditForm.elements.namedItem('telefono').value = profile.telefono || '';
      profileEditForm.elements.namedItem('tipo_documento').value =
        profile.tipo_documento || '';
      profileEditForm.elements.namedItem('documento').value = documentNumber;
      profileEditForm.elements.namedItem('ciudad').value = profile.ciudad || '';
    }

    async function loadProfile() {
      editProfileButton.disabled = true;
      profileLoadError.hidden = true;
      try {
        var response = await window.apiRequest('GET', 'perfil');
        renderProfile(response.perfil);
      } catch (error) {
        profileLoadError.textContent = error.message;
        profileLoadError.hidden = false;
        document.getElementById('profile-name').textContent =
          'No se pudo cargar el perfil';
        if (error.status === 401) {
          window.location.href = 'index.html';
        }
      } finally {
        editProfileButton.disabled = false;
      }
    }

    function closeProfileEdit() {
      profileEditModal.hidden = true;
      if (previousFocus) previousFocus.focus();
    }

    editProfileButton.addEventListener('click', function () {
      previousFocus = document.activeElement;
      profileEditModal.hidden = false;
      profileEditModal.querySelector('input').focus();
    });
    closeProfileEditor.addEventListener('click', closeProfileEdit);
    cancelProfileEditor.addEventListener('click', closeProfileEdit);
    profileEditModal.addEventListener('click', function (e) {
      if (e.target === profileEditModal) closeProfileEdit();
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && !profileEditModal.hidden) closeProfileEdit();
    });
    profileEditForm.addEventListener('submit', function (e) {
      e.preventDefault();
      profileSaveError.hidden = true;
      profileSaveError.textContent = '';
      profileSaveButton.disabled = true;
      profileEditForm.setAttribute('aria-busy', 'true');

      var requestData = {
        nombre: profileEditForm.elements.namedItem('nombre').value,
        email: profileEditForm.elements.namedItem('email').value,
        telefono: profileEditForm.elements.namedItem('telefono').value,
        tipo_documento: profileEditForm.elements.namedItem('tipo_documento').value,
        documento: profileEditForm.elements.namedItem('documento').value,
        ciudad: profileEditForm.elements.namedItem('ciudad').value
      };

      window.apiRequest('PUT', 'perfil', requestData).then(function (response) {
        renderProfile(response.perfil);
        syncRememberedLoginEmail(response.perfil.email);
        closeProfileEdit();
        showToast('Perfil actualizado', 'Tus datos se guardaron correctamente.');
      }).catch(function (error) {
        profileSaveError.textContent = error.message;
        profileSaveError.hidden = false;
        if (error.status === 401) {
          window.location.href = 'index.html';
        }
      }).finally(function () {
        profileSaveButton.disabled = false;
        profileEditForm.removeAttribute('aria-busy');
      });
    });

    loadProfile();
  }

  var savedAddressesToggle = document.getElementById('saved-addresses-toggle'),
      savedAddressesModal = document.getElementById('saved-addresses-modal');
  if (savedAddressesToggle && savedAddressesModal) {
    var closeSavedAddresses = savedAddressesModal.querySelector('#saved-addresses-close'),
        doneSavedAddresses = savedAddressesModal.querySelector('#saved-addresses-done'),
        previousAddressesFocus;

    function closeSavedAddressesDialog() {
      savedAddressesModal.hidden = true;
      savedAddressesToggle.setAttribute('aria-expanded', 'false');
      if (previousAddressesFocus) previousAddressesFocus.focus();
    }

    savedAddressesToggle.addEventListener('click', function () {
      previousAddressesFocus = document.activeElement;
      savedAddressesModal.hidden = false;
      savedAddressesToggle.setAttribute('aria-expanded', 'true');
      closeSavedAddresses.focus();
    });
    closeSavedAddresses.addEventListener('click', closeSavedAddressesDialog);
    doneSavedAddresses.addEventListener('click', closeSavedAddressesDialog);
    savedAddressesModal.addEventListener('click', function (e) {
      if (e.target === savedAddressesModal) closeSavedAddressesDialog();
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && !savedAddressesModal.hidden) closeSavedAddressesDialog();
    });
  }

  var securityPrivacyToggle = document.getElementById('security-privacy-toggle'),
      securityPrivacyModal = document.getElementById('security-privacy-modal');
  if (securityPrivacyToggle && securityPrivacyModal) {
    var closeSecurityPrivacy = securityPrivacyModal.querySelector('#security-privacy-close'),
        doneSecurityPrivacy = securityPrivacyModal.querySelector('#security-privacy-done'),
        previousSecurityFocus;

    function closeSecurityPrivacyDialog() {
      securityPrivacyModal.hidden = true;
      securityPrivacyToggle.setAttribute('aria-expanded', 'false');
      if (previousSecurityFocus) previousSecurityFocus.focus();
    }

    securityPrivacyToggle.addEventListener('click', function () {
      previousSecurityFocus = document.activeElement;
      securityPrivacyModal.hidden = false;
      securityPrivacyToggle.setAttribute('aria-expanded', 'true');
      closeSecurityPrivacy.focus();
    });
    closeSecurityPrivacy.addEventListener('click', closeSecurityPrivacyDialog);
    doneSecurityPrivacy.addEventListener('click', closeSecurityPrivacyDialog);
    securityPrivacyModal.addEventListener('click', function (e) {
      if (e.target === securityPrivacyModal) closeSecurityPrivacyDialog();
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && !securityPrivacyModal.hidden) closeSecurityPrivacyDialog();
    });
  }

  var paymentModalRoot = document.getElementById('modal-root'),
      addPaymentButtons = document.querySelectorAll('#add-card, #add-card-2'),
      addCardTile = document.getElementById('add-card-2'),
      walletGrid = document.getElementById('wallet-grid'),
      cardTemplate = document.getElementById('credit-card-template'),
      walletError = document.getElementById('wallet-error'),
      walletLoading = document.getElementById('wallet-loading'),
      walletRetry = document.getElementById('wallet-retry'),
      walletCardCount = document.getElementById('wallet-card-count'),
      walletEmpty = document.getElementById('wallet-empty'),
      movementError = document.getElementById('movement-error'),
      movementLoading = document.getElementById('movement-loading'),
      movementEmpty = document.getElementById('movement-empty'),
      transactionList = document.getElementById('transaction-list'),
      walletReady = false;

  function setWalletFailure(error) {
    walletLoading.hidden = true;
    movementLoading.hidden = true;
    walletError.hidden = false;
    movementError.hidden = false;
    if (error.status === 401) {
      walletError.innerHTML = 'Tu sesión expiró. <a href="index.html">Inicia sesión nuevamente</a>.';
      movementError.textContent = 'Inicia sesión para consultar tus movimientos.';
    } else {
      walletError.textContent = error.message || 'No se pudo cargar la billetera.';
      movementError.textContent = error.message || 'No se pudieron cargar los movimientos.';
    }
    walletRetry.hidden = false;
  }

  function createCardElement(savedCard) {
    var card = cardTemplate.content.firstElementChild.cloneNode(true),
        brand = String(savedCard.marca || ''),
        lastFour = String(savedCard.ultimos_cuatro || ''),
        deleteButton = card.querySelector('[data-card-delete]');

    card.dataset.cardId = savedCard.id;
    if (!savedCard.principal) card.classList.add('alternate');
    card.querySelector('[data-card-brand]').textContent = brand.toUpperCase();
    card.querySelector('[data-card-number]').textContent = '•••• •••• •••• ' + lastFour;
    card.querySelector('[data-card-holder]').textContent = savedCard.titular;
    card.querySelector('[data-card-expiry]').textContent =
      String(savedCard.mes_vencimiento).padStart(2, '0') + '/' +
      String(savedCard.anio_vencimiento).slice(-2);
    card.querySelector('[data-card-primary]').textContent =
      savedCard.principal ? 'PRINCIPAL' : 'GUARDADA';
    deleteButton.setAttribute(
      'aria-label',
      'Eliminar tarjeta ' + brand + ' que termina en ' + lastFour
    );
    deleteButton.setAttribute('data-card-delete', '');
    deleteButton.setAttribute('data-card-brand', brand);
    deleteButton.setAttribute('data-card-last-four', lastFour);
    deleteButton.setAttribute('data-card-id', savedCard.id);
    return card;
  }

  function renderCards(cards) {
    walletGrid.querySelectorAll('.credit-card').forEach(function (card) {
      card.remove();
    });
    cards.forEach(function (savedCard) {
      walletGrid.insertBefore(createCardElement(savedCard), addCardTile);
    });
    walletCardCount.textContent = cards.length + ' de 3 tarjetas guardadas.';
    walletEmpty.hidden = cards.length !== 0;
    addCardTile.hidden = cards.length >= 3;
    addPaymentButtons.forEach(function (button) {
      button.disabled = cards.length >= 3;
      button.title = cards.length >= 3 ? 'Límite de tres tarjetas alcanzado' : '';
    });
  }

  function formatMovementDate(value) {
    var dateValue = new Date(value);
    if (Number.isNaN(dateValue.getTime())) return 'Fecha no disponible';
    return new Intl.DateTimeFormat('es-CO', {
      day: 'numeric',
      month: 'long',
      year: 'numeric'
    }).format(dateValue);
  }

  function renderMovements(movements) {
    transactionList.innerHTML = '';
    movementEmpty.hidden = movements.length !== 0;
    movements.forEach(function (movement) {
      var isRefund = movement.estado === 'REEMBOLSADO',
          article = document.createElement('article'),
          movementIcon = document.createElement('span'),
          details = document.createElement('div'),
          title = document.createElement('b'),
          description = document.createElement('p'),
          amount = document.createElement('strong'),
          vehicle = [movement.vehiculo_marca, movement.vehiculo_modelo]
            .filter(Boolean).join(' '),
          paymentMethod = movement.marca_tarjeta ?
            movement.marca_tarjeta + (movement.ultimos_cuatro ?
              ' •••• ' + movement.ultimos_cuatro : '') :
            movement.metodo;

      article.appendChild(movementIcon);
      movementIcon.className = 'transaction-icon' +
        (isRefund ? ' transaction-icon--refund' : '');
      movementIcon.innerHTML = icon(isRefund ? I.arrow : I.car);
      title.textContent = (isRefund ? 'Reembolso · ' : 'Alquiler · ') +
        (vehicle || 'Vehículo');
      description.textContent =
        formatMovementDate(movement.fecha) + ' · ' + paymentMethod;
      amount.textContent = (isRefund ? '+' : '−') + fmt(movement.valor);
      if (isRefund) amount.className = 'positive';
      details.appendChild(title);
      details.appendChild(description);
      article.appendChild(details);
      article.appendChild(amount);
      transactionList.appendChild(article);
    });
  }

  async function loadWallet() {
    if (!walletGrid) return;
    walletReady = false;
    walletError.hidden = true;
    movementError.hidden = true;
    walletRetry.hidden = true;
    walletLoading.hidden = false;
    movementLoading.hidden = false;
    addPaymentButtons.forEach(function (button) {
      button.disabled = true;
    });

    try {
      var responses = await Promise.all([
        window.apiRequest('GET', 'tarjetas'),
        window.apiRequest('GET', 'movimientos')
      ]);
      if (!responses[0] || !Array.isArray(responses[0].tarjetas) ||
          !responses[1] || !Array.isArray(responses[1].movimientos)) {
        throw new Error('El servidor devolvió datos de billetera con un formato no válido.');
      }
      renderCards(responses[0].tarjetas);
      renderMovements(responses[1].movimientos);
      walletReady = true;
      walletLoading.hidden = true;
      movementLoading.hidden = true;
    } catch (error) {
      setWalletFailure(error);
    }
  }

  function openDeleteCardConfirmation(card, deleteButton) {
    if (!paymentModalRoot) return;
    var brand = deleteButton.getAttribute('data-card-brand'),
        lastFour = deleteButton.getAttribute('data-card-last-four'),
        cardId = deleteButton.getAttribute('data-card-id'),
        holder = card.querySelector('[data-card-holder]'),
        expiry = card.querySelector('[data-card-expiry]'),
        wasPrimary = card.querySelector('[data-card-primary]').textContent === 'PRINCIPAL',
        hasReplacement = walletGrid.querySelectorAll('.credit-card').length > 1,
        previousFocus = deleteButton;

    paymentModalRoot.innerHTML =
      '<div class="modal-backdrop payment-backdrop card-delete-backdrop">' +
        '<section class="profile-edit-dialog payment-dialog card-delete-dialog" role="dialog" aria-modal="true" aria-labelledby="delete-card-title" aria-describedby="delete-card-description delete-card-impact">' +
          '<button class="close-button" type="button" aria-label="Cerrar ventana" data-delete-card-close>' + icon(I.close) + '</button>' +
          '<header class="profile-edit-header">' +
            '<span class="profile-edit-icon delete-card-icon">' + icon(I.trash) + '</span>' +
            '<div><span class="overline">GESTIÓN DE TARJETAS</span><h2 id="delete-card-title">¿Eliminar este método de pago?</h2>' +
              '<p id="delete-card-description">Revisa la tarjeta antes de quitarla de tu billetera.</p></div>' +
          '</header>' +
          '<div class="delete-card-preview">' +
            '<div class="delete-card-preview-top"><b data-delete-card-brand></b><span data-delete-card-primary>PRINCIPAL</span></div>' +
            '<strong data-delete-card-number></strong>' +
            '<div class="delete-card-preview-details">' +
              '<span><small>TITULAR</small><b data-delete-card-holder></b></span>' +
              '<span><small>VENCE</small><b data-delete-card-expiry></b></span>' +
            '</div>' +
          '</div>' +
          '<p class="delete-card-impact" id="delete-card-impact"></p>' +
          '<p class="auth-error" data-delete-card-error role="alert" hidden></p>' +
          '<footer class="profile-edit-actions">' +
            '<button class="outline-button" type="button" data-delete-card-close>Conservar tarjeta</button>' +
            '<button class="delete-card-confirm" type="button">Eliminar tarjeta</button>' +
          '</footer>' +
        '</section>' +
      '</div>';

    var backdrop = paymentModalRoot.firstElementChild,
        dialog = backdrop.querySelector('.card-delete-dialog'),
        primaryBadge = dialog.querySelector('[data-delete-card-primary]'),
        errorMessage = dialog.querySelector('[data-delete-card-error]'),
        confirmButton = dialog.querySelector('.delete-card-confirm'),
        impact = wasPrimary ?
          (hasReplacement ?
            'Esta es tu tarjeta principal. Otra tarjeta guardada pasará a ser la principal. Tus movimientos anteriores se conservarán.' :
            'Esta es tu tarjeta principal. Al eliminarla, no quedarán métodos de pago guardados. Tus movimientos anteriores se conservarán.') :
          'La tarjeta se quitará de tu billetera. Tus movimientos anteriores se conservarán.';

    dialog.querySelector('[data-delete-card-brand]').textContent = brand;
    dialog.querySelector('[data-delete-card-number]').textContent =
      '•••• •••• •••• ' + lastFour;
    dialog.querySelector('[data-delete-card-holder]').textContent = holder.textContent;
    dialog.querySelector('[data-delete-card-expiry]').textContent = expiry.textContent;
    dialog.querySelector('.delete-card-preview').setAttribute(
      'aria-label', 'Tarjeta ' + brand + ' que termina en ' + lastFour
    );
    primaryBadge.hidden = !wasPrimary;
    dialog.querySelector('#delete-card-impact').textContent = impact;

    function close() {
      document.removeEventListener('keydown', onDeleteCardKeydown);
      paymentModalRoot.innerHTML = '';
      var target = document.contains(previousFocus) ? previousFocus :
        walletGrid.querySelector('.card-delete') || addCardTile;
      if (target) target.focus();
    }

    async function confirmDelete() {
      confirmButton.disabled = true;
      errorMessage.hidden = true;
      try {
        await window.apiRequest('DELETE', 'tarjetas/' + encodeURIComponent(cardId));
        await loadWallet();
        close();
        showToast('Tarjeta eliminada', 'La tarjeta terminada en ' + lastFour + ' se quitó de tu billetera.');
      } catch (error) {
        errorMessage.textContent = error.apiMessage || error.message;
        errorMessage.hidden = false;
        confirmButton.disabled = false;
      }
    }

    function onDeleteCardKeydown(e) {
      if (e.key === 'Escape') {
        close();
        return;
      }
      if (e.key !== 'Tab') return;
      var focusableButtons = dialog.querySelectorAll('button:not([disabled])'),
          firstButton = focusableButtons[0],
          lastButton = focusableButtons[focusableButtons.length - 1];
      if (e.shiftKey && document.activeElement === firstButton) {
        e.preventDefault();
        lastButton.focus();
      } else if (!e.shiftKey && document.activeElement === lastButton) {
        e.preventDefault();
        firstButton.focus();
      }
    }

    backdrop.querySelectorAll('[data-delete-card-close]').forEach(function (button) {
      button.addEventListener('click', close);
    });
    confirmButton.addEventListener('click', confirmDelete);
    backdrop.addEventListener('click', function (e) {
      if (e.target === backdrop) close();
    });
    document.addEventListener('keydown', onDeleteCardKeydown);
    dialog.querySelector('[data-delete-card-close]:not(.close-button)').focus();
  }

  if (walletGrid) {
    walletGrid.addEventListener('click', function (e) {
      var deleteButton = e.target.closest('[data-card-delete]');
      if (!deleteButton || !walletGrid.contains(deleteButton)) return;
      var card = deleteButton.closest('.credit-card');
      if (card) openDeleteCardConfirmation(card, deleteButton);
    });
  }

  function detectCardBrand(digits) {
    if (/^4/.test(digits)) return 'Visa';
    if (/^(5[1-5]|2(2[2-9]|[3-6][0-9]|7[01]|720))/.test(digits)) return 'Mastercard';
    if (/^3[47]/.test(digits)) return 'American Express';
    if (/^(6011|65|64[4-9]|622)/.test(digits)) return 'Discover';
    if (/^3(0[0-5]|[68])/.test(digits)) return 'Diners Club';
    return '';
  }

  function hasValidChecksum(digits) {
    var sum = 0,
        doubleDigit = false;
    for (var index = digits.length - 1; index >= 0; index -= 1) {
      var digit = Number(digits.charAt(index));
      if (doubleDigit) {
        digit *= 2;
        if (digit > 9) digit -= 9;
      }
      sum += digit;
      doubleDigit = !doubleDigit;
    }
    return sum % 10 === 0;
  }

  function openAddPayment() {
    if (!paymentModalRoot || !walletReady || walletGrid.querySelectorAll('.credit-card').length >= 3) return;
    var previousFocus = document.activeElement,
        currentDate = new Date(),
        minimumExpiry = currentDate.getFullYear() + '-' +
          String(currentDate.getMonth() + 1).padStart(2, '0');
    paymentModalRoot.innerHTML =
      '<div class="modal-backdrop payment-backdrop">' +
        '<section class="profile-edit-dialog payment-dialog" role="dialog" aria-modal="true" aria-labelledby="payment-title" aria-describedby="payment-description">' +
          '<button class="close-button" type="button" aria-label="Cerrar ventana" data-payment-close>' + icon(I.close) + '</button>' +
          '<header class="profile-edit-header">' +
            '<span class="profile-edit-icon">' + icon('<path d="M3 7h18v10H3z"></path><path d="M3 11h18"></path>') + '</span>' +
            '<div><span class="overline">GESTIÓN DE TARJETAS</span><h2 id="payment-title">Agregar método de pago</h2>' +
              '<p id="payment-description">Guarda los datos de referencia de tu tarjeta.</p></div>' +
          '</header>' +
          '<form id="payment-form">' +
            '<div class="profile-edit-fields payment-fields">' +
              '<label class="field-wide">Nombre del titular' +
                '<input type="text" name="cardholder" autocomplete="cc-name" required minlength="2" maxlength="100" placeholder="Como aparece en la tarjeta"></label>' +
              '<label class="field-wide">Número de tarjeta' +
                '<input type="text" name="card-number" inputmode="numeric" autocomplete="off" required maxlength="23" pattern="[0-9 ]{12,23}" placeholder="0000 0000 0000 0000" aria-describedby="payment-number-help"></label>' +
              '<label>Vencimiento' +
                '<input type="month" name="expiry" autocomplete="cc-exp" required min="' + minimumExpiry + '"></label>' +
            '</div>' +
            '<p class="profile-edit-note" id="payment-number-help">El número se usa solo para identificar la marca y los últimos cuatro dígitos en esta pantalla. Nunca se envía ni se guarda completo; tampoco solicitamos CVV. No se procesan pagos.</p>' +
            '<p class="auth-error" data-payment-error role="alert" hidden></p>' +
            '<footer class="profile-edit-actions">' +
              '<button class="outline-button" type="button" data-payment-close>Cancelar</button>' +
              '<button class="primary" type="submit">Guardar tarjeta</button>' +
            '</footer>' +
          '</form>' +
        '</section>' +
      '</div>';

    var backdrop = paymentModalRoot.firstElementChild,
        form = backdrop.querySelector('#payment-form'),
        numberInput = form.elements['card-number'],
        expiryInput = form.elements.expiry,
        submitButton = form.querySelector('[type="submit"]'),
        errorMessage = form.querySelector('[data-payment-error]');

    function close() {
      document.removeEventListener('keydown', onPaymentEscape);
      numberInput.value = '';
      paymentModalRoot.innerHTML = '';
      if (previousFocus && previousFocus.focus) previousFocus.focus();
    }

    function onPaymentEscape(e) {
      if (e.key === 'Escape' && paymentModalRoot.firstElementChild === backdrop) close();
    }

    backdrop.querySelectorAll('[data-payment-close]').forEach(function (button) {
      button.addEventListener('click', close);
    });
    backdrop.addEventListener('click', function (e) {
      if (e.target === backdrop) close();
    });
    document.addEventListener('keydown', onPaymentEscape);
    numberInput.addEventListener('input', function () {
      numberInput.setCustomValidity('');
    });
    expiryInput.addEventListener('input', function () {
      expiryInput.setCustomValidity('');
    });
    form.addEventListener('submit', async function (e) {
      e.preventDefault();
      var digits = numberInput.value.replace(/\s/g, ''),
          expiryParts = expiryInput.value.split('-'),
          expiryYear = Number(expiryParts[0]),
          expiryMonth = Number(expiryParts[1]),
          expiryDate = new Date(expiryYear, expiryMonth - 1, 1),
          currentMonth = new Date(currentDate.getFullYear(), currentDate.getMonth(), 1),
          brand = detectCardBrand(digits);

      numberInput.setCustomValidity(
        digits.length >= 12 && digits.length <= 19 && brand && hasValidChecksum(digits) ?
          '' : 'Ingresa un número de tarjeta válido de una marca admitida.'
      );
      expiryInput.setCustomValidity(
        expiryParts.length === 2 && expiryDate >= currentMonth ?
          '' : 'Elige una fecha de vencimiento válida y no vencida.'
      );
      if (!form.reportValidity()) return;

      submitButton.disabled = true;
      errorMessage.hidden = true;
      try {
        await window.apiRequest('POST', 'tarjetas', {
          titular: form.elements.cardholder.value.trim(),
          marca: brand,
          ultimos_cuatro: digits.slice(-4),
          mes_vencimiento: expiryMonth,
          anio_vencimiento: expiryYear
        }, 201);
        close();
        await loadWallet();
        showToast('Método guardado', 'Tarjeta ' + brand + ' terminada en ' + digits.slice(-4) + ' guardada.');
      } catch (error) {
        errorMessage.textContent = error.apiMessage || error.message;
        errorMessage.hidden = false;
        submitButton.disabled = false;
      }
    });
    form.elements.cardholder.focus();
  }

  addPaymentButtons.forEach(function (button) {
    button.addEventListener('click', openAddPayment);
  });
  if (walletRetry) walletRetry.addEventListener('click', loadWallet);
  loadWallet();
})();
