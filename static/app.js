// NearNow — Bengaluru Edition Client Controller

(function () {
  'use strict';

  const API_BASE = window.NEARNOW_API_BASE || '';

  // Initial State: Default to Indiranagar, Bengaluru
  const state = {
    userLat: 12.9784,
    userLng: 77.6408,
    areaName: 'Indiranagar (100ft / 12th Main)',
    radiusKm: 2.0,
    category: 'all',
    timeFilter: 'all',
    searchQuery: '',
    events: [],
    markers: new Map(),
    modalCoords: { lat: 12.9784, lng: 77.6408 },
    goingEventIds: new Set(JSON.parse(localStorage.getItem('nearnow_attending') || '[]'))
  };

  const BANGALORE_HUBS = {
    indiranagar: { lat: 12.9784, lng: 77.6408, name: 'Indiranagar (100ft / 12th Main)' },
    koramangala: { lat: 12.9352, lng: 77.6245, name: 'Koramangala (5th Block)' },
    mg_road: { lat: 12.9756, lng: 77.6066, name: 'Church Street / MG Road' },
    hsr_layout: { lat: 12.9121, lng: 77.6446, name: 'HSR Layout (27th Main)' },
    jayanagar: { lat: 12.9308, lng: 77.5838, name: 'Jayanagar (4th Block)' },
    malleshwaram: { lat: 13.0031, lng: 77.5703, name: 'Malleshwaram (8th Cross)' },
    whitefield: { lat: 12.9698, lng: 77.7499, name: 'Whitefield (ITPB)' },
    jp_nagar: { lat: 12.9063, lng: 77.5857, name: 'JP Nagar (Ranga Shankara)' }
  };

  const CATEGORY_MAP = {
    live_music: { name: 'Live Music', emoji: '🎸', color: 'pink' },
    sports: { name: 'Sports', emoji: '⚽', color: 'emerald' },
    market: { name: 'Market', emoji: '🛍️', color: 'amber' },
    exhibition: { name: 'Exhibition', emoji: '🎨', color: 'purple' },
    college: { name: 'College Fest', emoji: '🎓', color: 'blue' },
    food: { name: 'Food Fest', emoji: '🍜', color: 'red' },
    community: { name: 'Community', emoji: '🤝', color: 'teal' },
    other: { name: 'Pop-up', emoji: '📍', color: 'indigo' }
  };

  let map = null;
  let userMarker = null;
  let radiusCircle = null;
  let markersLayer = null;

  // DOM References
  const presetCitySelect = document.getElementById('preset-city-select');
  const mobileCitySelect = document.getElementById('mobile-city-select');
  const feedAreaTitle = document.getElementById('feed-area-title');
  const timeFilterSelect = document.getElementById('time-filter-select');
  const searchInput = document.getElementById('search-input');
  const eventsCountBadge = document.getElementById('events-count-badge');
  const radiusDescText = document.getElementById('radius-desc-text');
  const eventsFeedContainer = document.getElementById('events-feed-container');
  const btnLocateMe = document.getElementById('btn-locate-me');
  const btnRecenter = document.getElementById('btn-recenter');
  const btnOpenCreate = document.getElementById('btn-open-create');
  const btnCloseModal = document.getElementById('btn-close-modal');
  const createModal = document.getElementById('create-modal');
  const createEventForm = document.getElementById('create-event-form');
  const modalCoordsLabel = document.getElementById('modal-coords-label');
  const btnUseCurrentCoords = document.getElementById('btn-use-current-coords');
  const categoryChipsContainer = document.getElementById('category-chips');
  const radiusPillsContainer = document.getElementById('radius-pills-container');

  // Initialize Map
  function initMap() {
    if (typeof L === 'undefined') {
      console.warn('Leaflet not ready yet, retrying in 80ms...');
      setTimeout(initMap, 80);
      return;
    }

    const mapContainer = document.getElementById('map');
    if (!mapContainer || map) {
      return;
    }

    map = L.map('map', {
      zoomControl: false,
      attributionControl: false
    }).setView([state.userLat, state.userLng], 14);

    // Zoom control at bottom-right
    L.control.zoom({ position: 'bottomright' }).addTo(map);

    // Clean OpenStreetMap tiles (100% free, no watermark, no API key needed)
    L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '&copy; OpenStreetMap contributors',
      maxZoom: 19
    }).addTo(map);

    markersLayer = L.layerGroup().addTo(map);

    // Click anywhere on map to move search center
    map.on('click', function (e) {
      updateLocation(e.latlng.lat, e.latlng.lng, 'Custom Map Spot');
      showToast('📍 Discovery center moved to clicked pin', 'info');
    });

    renderUserLocationElements();
    fetchEvents(); // Fetch immediately on load with zero lag
  }

  // Render User/Center Marker & Radius Circle
  function renderUserLocationElements() {
    const latLng = [state.userLat, state.userLng];

    const userIcon = L.divIcon({
      className: 'user-location-marker',
      html: '<div class="user-marker-pulse"></div><div class="user-marker-dot"></div>',
      iconSize: [28, 28],
      iconAnchor: [14, 14]
    });

    if (!userMarker) {
      userMarker = L.marker(latLng, { icon: userIcon, zIndexOffset: 2000 }).addTo(map);
      userMarker.bindTooltip('<b>Discovery Center</b><br>Click anywhere to move search area', { direction: 'top' });
    } else {
      userMarker.setLatLng(latLng);
    }

    const radiusMeters = state.radiusKm * 1000;
    if (!radiusCircle) {
      radiusCircle = L.circle(latLng, {
        radius: radiusMeters,
        color: '#6366f1',
        weight: 2,
        opacity: 0.9,
        fillColor: '#818cf8',
        fillOpacity: 0.08,
        dashArray: '5, 6'
      }).addTo(map);
    } else {
      radiusCircle.setLatLng(latLng);
      radiusCircle.setRadius(radiusMeters);
    }
  }

  // Update Location Center & Refresh
  function updateLocation(lat, lng, areaName, skipFly = false) {
    state.userLat = lat;
    state.userLng = lng;
    state.areaName = areaName;
    state.modalCoords = { lat, lng };

    if (!skipFly && map) {
      map.flyTo([lat, lng], 14, { duration: 0.65 });
    }

    renderUserLocationElements();

    feedAreaTitle.textContent = areaName;
    modalCoordsLabel.textContent = `Lat: ${lat.toFixed(4)}, Lng: ${lng.toFixed(4)}`;

    // Sync dropdown value if matches a known hub
    const matchedKey = Object.keys(BANGALORE_HUBS).find(k => 
      Math.abs(BANGALORE_HUBS[k].lat - lat) < 0.005 && Math.abs(BANGALORE_HUBS[k].lng - lng) < 0.005
    );
    if (matchedKey) {
      presetCitySelect.value = matchedKey;
      if (mobileCitySelect) mobileCitySelect.value = matchedKey;
    }

    fetchEvents();
  }

  // Switch to a Bangalore Hub
  function selectHub(hubKey) {
    if (hubKey === 'current') {
      detectGeolocation();
      return;
    }

    const hub = BANGALORE_HUBS[hubKey];
    if (hub) {
      updateLocation(hub.lat, hub.lng, hub.name);
    }
  }

  // Explicit Hardware GPS Geolocation
  function detectGeolocation() {
    if (!navigator.geolocation) {
      showToast('Geolocation not supported by browser', 'warning');
      return;
    }

    showToast('📡 Acquiring GPS position...', 'info');
    navigator.geolocation.getCurrentPosition(
      (position) => {
        const { latitude, longitude } = position.coords;
        updateLocation(latitude, longitude, 'My Live Location (GPS)');
        showToast('📍 Centered on your live GPS location', 'success');
      },
      (error) => {
        showToast('GPS access denied or unavailable. Using Indiranagar.', 'warning');
        selectHub('indiranagar');
      },
      { timeout: 8000, enableHighAccuracy: true }
    );
  }

  // Fetch Nearby Events (Fast & Filtered)
  async function fetchEvents() {
    try {
      const params = new URLSearchParams({
        lat: state.userLat,
        lng: state.userLng,
        radius_km: state.radiusKm,
        category: state.category,
        time_filter: state.timeFilter
      });

      if (state.searchQuery.trim()) {
        params.append('search', state.searchQuery.trim());
      }

      const res = await fetch(`${API_BASE}/api/events?${params.toString()}`);
      if (!res.ok) throw new Error('Failed to fetch events');

      const data = await res.json();
      state.events = data.events;

      updateUI();
    } catch (err) {
      console.error(err);
      eventsFeedContainer.innerHTML = `
        <div class="p-6 text-center text-rose-400 bg-rose-950/20 rounded-2xl border border-rose-900/50">
          <p class="font-bold text-sm">Could not load local events</p>
          <p class="text-xs text-slate-400 mt-1">Make sure the NearNow backend is running.</p>
          <button id="btn-retry" class="mt-3 px-3 py-1 bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg text-xs font-semibold">Retry</button>
        </div>
      `;
      document.getElementById('btn-retry')?.addEventListener('click', fetchEvents);
    }
  }

  // Update UI Elements
  function updateUI() {
    eventsCountBadge.textContent = `${state.events.length} activities`;
    radiusDescText.textContent = `Within ${state.radiusKm} km radius • Sorted closest first`;

    renderMapMarkers();
    renderEventCards();
  }

  // Render Vibrant Map Markers
  function renderMapMarkers() {
    markersLayer.clearLayers();
    state.markers.clear();

    state.events.forEach((evt) => {
      const catClass = `pin-${evt.category || 'other'}`;
      const emoji = evt.emoji || '📍';

      const customIcon = L.divIcon({
        className: 'custom-event-pin-wrapper',
        html: `
          <div class="custom-event-pin ${catClass}" data-event-id="${evt.id}">
            <div class="custom-event-pin-inner">${emoji}</div>
          </div>
        `,
        iconSize: [44, 44],
        iconAnchor: [22, 44],
        popupAnchor: [0, -42]
      });

      const marker = L.marker([evt.latitude, evt.longitude], { icon: customIcon });

      const isGoing = state.goingEventIds.has(evt.id);
      const popupHtml = `
        <div class="space-y-2 p-1 min-w-[220px]">
          <div class="flex items-center justify-between gap-2">
            <span class="text-[10px] px-2 py-0.5 rounded-full font-bold uppercase tracking-wider ${getStatusBadgeClass(evt.status)}">
              ${evt.time_badge || 'Active'}
            </span>
            <span class="text-[11px] text-indigo-300 font-bold">📍 ${evt.distance_km} km away</span>
          </div>

          <h4 class="font-bold text-sm text-white leading-snug">${evt.emoji || '📍'} ${escapeHtml(evt.title)}</h4>
          <p class="text-xs text-slate-300 flex items-center space-x-1">
            <span class="text-indigo-400">📍</span>
            <span class="font-medium">${escapeHtml(evt.location_name)}</span>
          </p>

          ${evt.description ? `<p class="text-[11px] text-slate-400 line-clamp-2">${escapeHtml(evt.description)}</p>` : ''}

          <div class="pt-2 flex items-center justify-between border-t border-slate-700/60 mt-1">
            <span class="text-[11px] text-amber-400 font-bold" id="popup-attendees-${evt.id}">🔥 ${evt.attendees} going</span>
            <button class="px-3 py-1 text-xs rounded-xl font-bold transition popup-attend-btn ${
              isGoing ? 'bg-emerald-600 text-white shadow' : 'bg-indigo-600 hover:bg-indigo-500 text-white shadow'
            }" data-id="${evt.id}">
              ${isGoing ? '✓ Going' : "+1 I'm Going"}
            </button>
          </div>
        </div>
      `;

      marker.bindPopup(popupHtml);

      marker.on('click', () => {
        highlightEventCard(evt.id);
      });

      marker.addTo(markersLayer);
      state.markers.set(evt.id, marker);
    });

    // Delegate Popup RSVP button
    map.on('popupopen', function () {
      const btn = document.querySelector('.popup-attend-btn');
      if (btn) {
        btn.onclick = function (e) {
          e.stopPropagation();
          const evtId = this.getAttribute('data-id');
          handleAttend(evtId);
        };
      }
    });
  }

  // Render Event Cards Feed
  function renderEventCards() {
    if (state.events.length === 0) {
      eventsFeedContainer.innerHTML = `
        <div class="p-8 text-center bg-slate-900/60 rounded-3xl border border-slate-800 space-y-3 mt-4">
          <div class="text-4xl">🔍</div>
          <h3 class="font-bold text-base text-slate-200">No activities found nearby</h3>
          <p class="text-xs text-slate-400 max-w-xs mx-auto leading-relaxed">
            Try expanding your radius (e.g., 5 km or 10 km) or tap "+ Post Pop-up" to host something right here!
          </p>
          <button id="btn-seed-area" class="mt-2 px-4 py-2 bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-500 hover:to-purple-500 text-white font-bold text-xs rounded-xl shadow-lg transition">
            ✨ Seed Pop-ups for ${escapeHtml(state.areaName)}
          </button>
        </div>
      `;
      document.getElementById('btn-seed-area')?.addEventListener('click', () => {
        seedActivitiesAroundCurrent();
      });
      return;
    }

    eventsFeedContainer.innerHTML = state.events.map((evt) => {
      const isGoing = state.goingEventIds.has(evt.id);
      const catClass = `cat-glow-${evt.category || 'other'}`;
      const catInfo = CATEGORY_MAP[evt.category] || CATEGORY_MAP.other;

      return `
        <article class="glass-card ${catClass} rounded-2xl p-4 cursor-pointer relative group transition-all" id="card-${evt.id}" data-event-id="${evt.id}">
          
          <!-- Top Row: Distance & Live Status -->
          <div class="flex items-center justify-between mb-2.5">
            <span class="inline-flex items-center space-x-1.5 text-xs font-bold text-indigo-300 bg-indigo-500/15 px-2.5 py-0.5 rounded-full border border-indigo-500/25">
              <span>📍</span>
              <span>${evt.distance_km} km away</span>
            </span>

            <span class="inline-flex items-center space-x-1.5 text-[11px] px-2.5 py-0.5 rounded-full font-bold ${getStatusBadgeClass(evt.status)}">
              ${evt.status === 'ongoing' ? '<span class="live-pulse-dot"></span>' : ''}
              <span>${evt.time_badge || 'Active'}</span>
            </span>
          </div>

          <!-- Activity Title & Venue -->
          <div class="space-y-1 mb-2">
            <h3 class="font-bold text-sm sm:text-base text-white tracking-tight group-hover:text-indigo-300 transition flex items-start space-x-2">
              <span class="text-lg shrink-0">${evt.emoji || catInfo.emoji}</span>
              <span class="leading-snug">${escapeHtml(evt.title)}</span>
            </h3>
            <p class="text-xs text-slate-300 flex items-center space-x-1 font-medium">
              <svg class="w-3.5 h-3.5 text-indigo-400 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z"></path></svg>
              <span class="truncate">${escapeHtml(evt.location_name)}</span>
            </p>
          </div>

          <!-- Description -->
          ${evt.description ? `<p class="text-xs text-slate-400 line-clamp-2 mb-3 leading-relaxed">${escapeHtml(evt.description)}</p>` : ''}

          <!-- Footer Actions: Attendees & RSVP -->
          <div class="pt-2.5 border-t border-slate-800/80 flex items-center justify-between text-xs">
            <div class="flex items-center space-x-2 text-slate-400 text-[11px]">
              <span class="text-amber-400 font-bold" id="attendee-count-${evt.id}">🔥 ${evt.attendees} going</span>
              <span>•</span>
              <span class="truncate text-slate-400">By ${escapeHtml(evt.creator_name || 'Local')}</span>
            </div>

            <div class="flex items-center space-x-2">
              <button class="btn-focus-map px-2 py-1 rounded-lg text-[11px] font-semibold text-slate-300 hover:text-white bg-slate-800 hover:bg-slate-700 transition" data-id="${evt.id}" title="Focus on map">
                🗺️ Map
              </button>
              <button class="btn-attend px-3 py-1 rounded-xl text-xs font-bold transition flex items-center space-x-1.5 ${
                isGoing
                  ? 'bg-emerald-600/30 text-emerald-300 border border-emerald-500/40'
                  : 'bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-500 hover:to-purple-500 text-white shadow-md shadow-indigo-600/25'
              }" data-id="${evt.id}">
                <span>${isGoing ? '✓' : '+'}</span>
                <span>${isGoing ? 'Attending' : "I'm Going"}</span>
              </button>
            </div>
          </div>
        </article>
      `;
    }).join('');

    // Attach listeners to cards
    document.querySelectorAll('.glass-card').forEach((card) => {
      const evtId = card.getAttribute('data-event-id');

      card.addEventListener('click', (e) => {
        if (e.target.closest('.btn-attend')) return;
        focusEventOnMap(evtId);
      });

      const btnMap = card.querySelector('.btn-focus-map');
      btnMap?.addEventListener('click', (e) => {
        e.stopPropagation();
        focusEventOnMap(evtId);
      });

      const btnAttend = card.querySelector('.btn-attend');
      btnAttend?.addEventListener('click', (e) => {
        e.stopPropagation();
        handleAttend(evtId);
      });
    });
  }

  // Center & Open Popup on Map
  function focusEventOnMap(evtId) {
    const evt = state.events.find((e) => e.id === evtId);
    const marker = state.markers.get(evtId);

    if (evt && marker) {
      map.flyTo([evt.latitude, evt.longitude], 15, { duration: 0.5 });
      marker.openPopup();
      highlightEventCard(evtId);
    }
  }

  function highlightEventCard(evtId) {
    document.querySelectorAll('.glass-card').forEach((c) => c.classList.remove('active-card'));
    const targetCard = document.getElementById(`card-${evtId}`);
    if (targetCard) {
      targetCard.classList.add('active-card');
      targetCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }
  }

  // Handle RSVP
  async function handleAttend(evtId) {
    if (state.goingEventIds.has(evtId)) {
      showToast("You're already marked as attending!", 'info');
      return;
    }

    try {
      const res = await fetch(`${API_BASE}/api/events/${evtId}/attend`, { method: 'POST' });
      if (!res.ok) throw new Error('RSVP failed');

      const data = await res.json();
      state.goingEventIds.add(evtId);
      localStorage.setItem('nearnow_attending', JSON.stringify(Array.from(state.goingEventIds)));

      const evt = state.events.find((e) => e.id === evtId);
      if (evt) {
        evt.attendees = data.attendees;
      }

      showToast(`🎉 You're in! ${data.attendees} people attending.`, 'success');
      updateUI();
    } catch (err) {
      showToast('Could not register attendance', 'warning');
    }
  }

  // Seed sample activities
  async function seedActivitiesAroundCurrent() {
    try {
      showToast(`✨ Seeding activities for ${state.areaName}...`, 'info');
      const res = await fetch(`${API_BASE}/api/events/seed`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ latitude: state.userLat, longitude: state.userLng, count: 6 })
      });
      const data = await res.json();
      showToast(`🎉 ${data.message}`, 'success');
      fetchEvents();
    } catch (err) {
      showToast('Failed to seed activities', 'warning');
    }
  }

  // Badge CSS Helper
  function getStatusBadgeClass(status) {
    switch (status) {
      case 'ongoing':
        return 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30';
      case 'starting_soon':
        return 'bg-amber-500/20 text-amber-300 border border-amber-500/30';
      case 'later_today':
      case 'tomorrow':
        return 'bg-slate-700/60 text-slate-300 border border-slate-600/40';
      case 'ended':
        return 'bg-rose-950/40 text-rose-400 border border-rose-900/50';
      default:
        return 'bg-indigo-500/20 text-indigo-300 border border-indigo-500/30';
    }
  }

  // Setup Event Listeners
  function setupListeners() {
    // Area Dropdown
    if (presetCitySelect) {
      presetCitySelect.addEventListener('change', (e) => {
        selectHub(e.target.value);
      });
    }

    if (mobileCitySelect) {
      mobileCitySelect.addEventListener('change', (e) => {
        selectHub(e.target.value);
      });
    }

    // Quick Radius Pills
    if (radiusPillsContainer) {
      radiusPillsContainer.addEventListener('click', (e) => {
        const pill = e.target.closest('.radius-pill');
        if (!pill) return;

        document.querySelectorAll('.radius-pill').forEach((p) => {
          p.classList.remove('active', 'bg-indigo-600', 'text-white', 'shadow-md', 'shadow-indigo-600/30');
          p.classList.add('text-slate-400');
        });

        pill.classList.add('active', 'bg-indigo-600', 'text-white', 'shadow-md', 'shadow-indigo-600/30');
        pill.classList.remove('text-slate-400');

        state.radiusKm = parseFloat(pill.getAttribute('data-radius'));
        renderUserLocationElements();
        fetchEvents();
      });
    }

    // Time Filter
    if (timeFilterSelect) {
      timeFilterSelect.addEventListener('change', (e) => {
        state.timeFilter = e.target.value;
        fetchEvents();
      });
    }

    // Search Input with Debounce
    if (searchInput) {
      let debounceTimer;
      searchInput.addEventListener('input', (e) => {
        clearTimeout(debounceTimer);
        debounceTimer = setTimeout(() => {
          state.searchQuery = e.target.value;
          fetchEvents();
        }, 200);
      });
    }

    // Category Chips
    if (categoryChipsContainer) {
      categoryChipsContainer.addEventListener('click', (e) => {
        const pill = e.target.closest('.cat-pill');
        if (!pill) return;

        document.querySelectorAll('.cat-pill').forEach((p) => {
          p.classList.remove('active', 'bg-gradient-to-r', 'from-indigo-600', 'to-purple-600', 'text-white', 'shadow-sm');
          p.classList.add('bg-slate-800/90', 'text-slate-300');
        });

        pill.classList.add('active', 'bg-gradient-to-r', 'from-indigo-600', 'to-purple-600', 'text-white', 'shadow-sm');
        pill.classList.remove('bg-slate-800/90', 'text-slate-300');

        state.category = pill.getAttribute('data-cat');
        fetchEvents();
      });
    }

    // Buttons
    if (btnLocateMe) btnLocateMe.addEventListener('click', detectGeolocation);

    if (btnRecenter) {
      btnRecenter.addEventListener('click', () => {
        if (map) map.flyTo([state.userLat, state.userLng], 14, { duration: 0.5 });
      });
    }

    // Modal
    if (btnOpenCreate) {
      btnOpenCreate.addEventListener('click', () => {
        state.modalCoords = { lat: state.userLat, lng: state.userLng };
        if (modalCoordsLabel) modalCoordsLabel.textContent = `Lat: ${state.userLat.toFixed(4)}, Lng: ${state.userLng.toFixed(4)}`;
        if (createModal) createModal.classList.remove('hidden');
      });
    }

    if (btnCloseModal) {
      btnCloseModal.addEventListener('click', () => {
        if (createModal) createModal.classList.add('hidden');
        if (createEventForm) createEventForm.reset();
      });
    }

    if (createModal) {
      createModal.addEventListener('click', (e) => {
        if (e.target === createModal) {
          createModal.classList.add('hidden');
          if (createEventForm) createEventForm.reset();
        }
      });
    }

    if (btnUseCurrentCoords) {
      btnUseCurrentCoords.addEventListener('click', () => {
        state.modalCoords = { lat: state.userLat, lng: state.userLng };
        if (modalCoordsLabel) modalCoordsLabel.textContent = `Lat: ${state.userLat.toFixed(4)}, Lng: ${state.userLng.toFixed(4)}`;
        showToast('Coordinates locked to current discovery pin', 'info');
      });
    }

    // Submit Event
    if (createEventForm) {
      createEventForm.addEventListener('submit', async (e) => {
      e.preventDefault();

      const title = document.getElementById('event-title').value.trim();
      const locationName = document.getElementById('event-location-name').value.trim();
      const description = document.getElementById('event-description').value.trim();
      const creatorName = document.getElementById('event-creator').value.trim() || 'Bangalore Neighbor';
      const category = document.querySelector('input[name="modal-category"]:checked')?.value || 'other';
      const startPreset = document.getElementById('event-start-preset').value;
      const durationMinutes = parseInt(document.getElementById('event-duration-preset').value, 10);

      const now = new Date();
      let startTime = new Date(now);

      if (startPreset === '30m') {
        startTime.setMinutes(startTime.getMinutes() + 30);
      } else if (startPreset === '1h') {
        startTime.setHours(startTime.getHours() + 1);
      } else if (startPreset === 'tonight') {
        startTime.setHours(19, 0, 0, 0);
        if (startTime <= now) startTime.setHours(20, 0, 0, 0);
      } else if (startPreset === 'tomorrow') {
        startTime.setDate(startTime.getDate() + 1);
        startTime.setHours(14, 0, 0, 0);
      }

      const endTime = new Date(startTime.getTime() + durationMinutes * 60000);

      const payload = {
        title,
        location_name: locationName,
        description,
        creator_name: creatorName,
        category,
        emoji: CATEGORY_MAP[category]?.emoji || '📍',
        latitude: state.modalCoords ? state.modalCoords.lat : state.userLat,
        longitude: state.modalCoords ? state.modalCoords.lng : state.userLng,
        starts_at: startTime.toISOString().slice(0, 19),
        ends_at: endTime.toISOString().slice(0, 19)
      };

      try {
        const res = await fetch(`${API_BASE}/api/events`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload)
        });

        if (!res.ok) throw new Error('Failed to create activity');
        const newEvent = await res.json();

        createModal.classList.add('hidden');
        createEventForm.reset();
        showToast('🚀 Pop-up published to Bengaluru live map!', 'success');

        state.goingEventIds.add(newEvent.id);
        localStorage.setItem('nearnow_attending', JSON.stringify(Array.from(state.goingEventIds)));

        await fetchEvents();
        focusEventOnMap(newEvent.id);
      } catch (err) {
        showToast('Error publishing activity', 'warning');
      }
    });
    }
  }

  // Toast Helper
  function showToast(message, type = 'info') {
    const container = document.getElementById('toast-container');
    const toast = document.createElement('div');
    toast.className = `px-4 py-2.5 rounded-2xl text-xs font-bold shadow-2xl flex items-center space-x-2 animate-slide-up pointer-events-auto border backdrop-blur-xl ${
      type === 'success'
        ? 'bg-emerald-950/95 text-emerald-300 border-emerald-500/50 shadow-emerald-950/50'
        : type === 'warning'
        ? 'bg-amber-950/95 text-amber-300 border-amber-500/50 shadow-amber-950/50'
        : 'bg-slate-900/95 text-slate-100 border-slate-700/80 shadow-slate-950/60'
    }`;
    toast.innerHTML = `<span>${message}</span>`;
    container.appendChild(toast);

    setTimeout(() => {
      toast.style.opacity = '0';
      toast.style.transition = 'opacity 0.25s';
      setTimeout(() => toast.remove(), 250);
    }, 3200);
  }

  function escapeHtml(str) {
    return (str || '').replace(/[&<>"']/g, (m) => ({
      '&': '&amp;',
      '<': '&lt;',
      '>': '&gt;',
      '"': '&quot;',
      "'": '&#39;'
    })[m]);
  }

  // Startup: Default to Indiranagar, Bengaluru immediately
  document.addEventListener('DOMContentLoaded', () => {
    initMap();
    setupListeners();
  });

})();
