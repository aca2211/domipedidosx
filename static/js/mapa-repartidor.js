(() => {
    const CENTRO_CALI = [3.4516, -76.5320]; // Cali, Valle del Cauca

    function parseCoord(valor) {
        if (!valor) return NaN;
        return parseFloat(String(valor).trim().replace(',', '.'));
    }

    function obtenerCsrf() {
        const cookie = document.cookie.split('; ').find(r => r.startsWith('csrftoken='));
        if (cookie) return decodeURIComponent(cookie.split('=')[1]);
        const input = document.querySelector('input[name="csrfmiddlewaretoken"]');
        return input ? input.value : '';
    }

    function agregarCapaMapa(mapa) {
        L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}', {
            maxZoom: 19,
            attribution: '&copy; OpenStreetMap &copy; Esri',
        }).addTo(mapa);
    }

    function iconoMoto() {
        return L.divIcon({
            className: 'domi-pin-repartidor',
            html: '<div style="background:#dc3545;color:#fff;width:36px;height:36px;border-radius:50%;display:flex;align-items:center;justify-content:center;border:3px solid #fff;box-shadow:0 2px 8px rgba(0,0,0,.35);font-size:18px;"><i class="bi bi-bicycle"></i></div>',
            iconSize: [36, 36],
            iconAnchor: [18, 18],
        });
    }

    // 1. MAPA EN LA PANTALLA DEL CLIENTE
    let mapaCliente = null;
    let marcadorCliente = null;
    let timerCliente = null;
    let pedidoActualId = null;

    function iniciarMapaCliente() {
        const contenedor = document.getElementById('mapa-repartidor-cliente');
        if (!contenedor || typeof L === 'undefined') {
            if (timerCliente) {
                clearTimeout(timerCliente);
                timerCliente = null;
            }
            mapaCliente = null;
            marcadorCliente = null;
            pedidoActualId = null;
            return;
        }

        const url = contenedor.dataset.url;
        const estadoTexto = document.getElementById('mapa-repartidor-estado');
        const idContenedor = contenedor.dataset.pedidoId;

        if (mapaCliente && pedidoActualId === idContenedor) return;

        if (mapaCliente) {
            mapaCliente.remove();
            mapaCliente = null;
            marcadorCliente = null;
        }
        pedidoActualId = idContenedor;

        const latInicial = parseCoord(contenedor.dataset.lat);
        const lngInicial = parseCoord(contenedor.dataset.lng);
        const tieneInicial = !Number.isNaN(latInicial) && !Number.isNaN(lngInicial);
        const centro = tieneInicial ? [latInicial, lngInicial] : CENTRO_CALI;

        mapaCliente = L.map(contenedor).setView(centro, tieneInicial ? 16 : 14);
        agregarCapaMapa(mapaCliente);
        setTimeout(() => mapaCliente && mapaCliente.invalidateSize(), 200);

        if (tieneInicial) {
            marcadorCliente = L.marker([latInicial, lngInicial], { icon: iconoMoto() })
                .addTo(mapaCliente)
                .bindPopup('Repartidor en camino');
        }

        async function refrescarUbicacion() {
            if (!document.getElementById('mapa-repartidor-cliente')) return;
            try {
                if (!document.hidden) {
                    const resp = await fetch(url, { cache: 'no-store' });
                    if (resp.ok) {
                        const data = await resp.json();
                        if (data.tiene_ubicacion) {
                            const pos = [Number(data.lat), Number(data.lng)];
                            if (!marcadorCliente) {
                                marcadorCliente = L.marker(pos, { icon: iconoMoto() })
                                    .addTo(mapaCliente)
                                    .bindPopup('Repartidor en camino');
                                mapaCliente.setView(pos, 16);
                            } else {
                                marcadorCliente.setLatLng(pos);
                                mapaCliente.panTo(pos, { animate: true });
                            }
                            if (estadoTexto) {
                                estadoTexto.textContent = `Última actualización: ${data.actualizado_en}`;
                            }
                        } else if (estadoTexto) {
                            estadoTexto.textContent = 'Esperando señal GPS del repartidor...';
                        }
                    }
                }
            } catch {
                // Reintento silencioso
            } finally {
                if (document.getElementById('mapa-repartidor-cliente')) {
                    timerCliente = window.setTimeout(refrescarUbicacion, 5000);
                }
            }
        }

        refrescarUbicacion();
    }

    // 2. CONTROLES GPS / SIMULACIÓN EN PANEL DEL REPARTIDOR
    function iniciarPanelRepartidor() {
        const tarjetas = document.querySelectorAll('[data-repartidor-mapa]');
        if (!tarjetas.length || typeof L === 'undefined') return;

        tarjetas.forEach(bloque => {
            const url = bloque.dataset.url;
            const mapDiv = bloque.querySelector('.mapa-mini-repartidor');
            const badge = bloque.querySelector('.estado-gps-repartidor');
            const btnGps = bloque.querySelector('.btn-activar-gps');
            const btnSim = bloque.querySelector('.btn-simular-ruta');

            let lat = parseCoord(bloque.dataset.lat);
            let lng = parseCoord(bloque.dataset.lng);
            if (Number.isNaN(lat) || Number.isNaN(lng)) {
                [lat, lng] = CENTRO_CALI;
            }

            const mapa = L.map(mapDiv).setView([lat, lng], 15);
            agregarCapaMapa(mapa);
            setTimeout(() => mapa.invalidateSize(), 200);

            const marcador = L.marker([lat, lng], { icon: iconoMoto(), draggable: true })
                .addTo(mapa)
                .bindPopup('Mi ubicación (arrástrame o usa GPS)');

            let watchId = null;
            let simTimer = null;

            async function enviarCoordenadas(nuevaLat, nuevaLng, origen) {
                lat = Number(nuevaLat);
                lng = Number(nuevaLng);
                marcador.setLatLng([lat, lng]);
                mapa.panTo([lat, lng], { animate: true });

                try {
                    const resp = await fetch(url, {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                            'X-CSRFToken': obtenerCsrf(),
                        },
                        body: JSON.stringify({ lat, lng }),
                    });
                    if (resp.ok) {
                        const data = await resp.json();
                        badge.className = 'badge bg-success estado-gps-repartidor';
                        badge.textContent = `${origen} · ${data.actualizado_en}`;
                    }
                } catch {
                    badge.className = 'badge bg-warning text-dark estado-gps-repartidor';
                    badge.textContent = 'Error de red al enviar ubicación';
                }
            }

            marcador.on('dragend', () => {
                const pos = marcador.getLatLng();
                enviarCoordenadas(pos.lat, pos.lng, 'Pin manual');
            });
            mapa.on('click', e => {
                enviarCoordenadas(e.latlng.lat, e.latlng.lng, 'Mapa');
            });

            if (btnGps) {
                btnGps.addEventListener('click', () => {
                    if (simTimer) {
                        clearInterval(simTimer);
                        simTimer = null;
                    }
                    if (!navigator.geolocation) {
                        badge.textContent = 'Este navegador no soporta GPS';
                        return;
                    }
                    badge.className = 'badge bg-info text-dark estado-gps-repartidor';
                    badge.textContent = 'Obteniendo GPS...';
                    if (watchId !== null) navigator.geolocation.clearWatch(watchId);

                    watchId = navigator.geolocation.watchPosition(
                        pos => enviarCoordenadas(pos.coords.latitude, pos.coords.longitude, 'GPS activo'),
                        () => {
                            badge.className = 'badge bg-warning text-dark estado-gps-repartidor';
                            badge.textContent = 'Permiso GPS denegado (usa Simular o clic en mapa)';
                        },
                        { enableHighAccuracy: true, maximumAge: 3000 }
                    );
                });
            }

            if (btnSim) {
                btnSim.addEventListener('click', () => {
                    if (watchId !== null && navigator.geolocation) {
                        navigator.geolocation.clearWatch(watchId);
                        watchId = null;
                    }
                    if (simTimer) {
                        clearInterval(simTimer);
                        simTimer = null;
                        btnSim.innerHTML = '<i class="bi bi-play-fill me-1"></i>Simular ruta';
                        badge.textContent = 'Simulación pausada';
                        return;
                    }
                    if (Math.abs(lat - CENTRO_CALI[0]) > 0.2 || Math.abs(lng - CENTRO_CALI[1]) > 0.2) {
                        [lat, lng] = CENTRO_CALI;
                    }
                    btnSim.innerHTML = '<i class="bi bi-pause-fill me-1"></i>Pausar ruta';
                    enviarCoordenadas(lat + 0.0004, lng + 0.0004, 'Ruta simulada');
                    simTimer = setInterval(() => {
                        enviarCoordenadas(lat + 0.0004, lng + 0.0004, 'Ruta simulada');
                    }, 4000);
                });
            }
        });
    }

    document.addEventListener('DOMContentLoaded', () => {
        iniciarMapaCliente();
        iniciarPanelRepartidor();
    });

    const observador = new MutationObserver(() => iniciarMapaCliente());
    observador.observe(document.body, { childList: true, subtree: true });
})();