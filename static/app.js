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
    currentUser: null,
    csrfToken: null,
    pendingAction: null
  };

  // Cookie reader for double-submit CSRF token
  function getCookie(name) {
    const match = document.cookie.match(new RegExp('(?:^|; )' + name + '=([^;]*)'));
    return match ? decodeURIComponent(match[1]) : '';
  }

  // Authenticated fetch wrapper (attaches credentials + CSRF header on unsafe methods)
  async function apiFetch(url, options = {}) {
    const method = (options.method || 'GET').toUpperCase();
    const headers = Object.assign({}, options.headers || {});
    if (['POST', 'PUT', 'DELETE', 'PATCH'].includes(method)) {
      const csrf = state.csrfToken || getCookie('nearnow_csrf');
      if (csrf) headers['X-CSRF-Token'] = csrf;
    }
    return fetch(url, Object.assign({}, options, {
      credentials: 'same-origin',
      headers
    }));
  }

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

  // Auth DOM References
  const btnOpenAuth = document.getElementById('btn-open-auth');
  const userMenuWrap = document.getElementById('user-menu-wrap');
  const btnUserMenu = document.getElementById('btn-user-menu');
  const userDropdown = document.getElementById('user-dropdown');
  const userAvatar = document.getElementById('user-avatar');
  const userDisplayLabel = document.getElementById('user-display-label');
  const ddUserName = document.getElementById('dd-user-name');
  const ddUserEmail = document.getElementById('dd-user-email');
  const ddUserRole = document.getElementById('dd-user-role');
  const btnOpenAccount = document.getElementById('btn-open-account');
  const btnOpenAdmin = document.getElementById('btn-open-admin');
  const btnLogout = document.getElementById('btn-logout');
  const btnLogoutAll = document.getElementById('btn-logout-all');
  const modalPostingAs = document.getElementById('modal-posting-as');

  const authModal = document.getElementById('auth-modal');
  const btnCloseAuth = document.getElementById('btn-close-auth');
  const tabLogin = document.getElementById('tab-login');
  const tabRegister = document.getElementById('tab-register');
  const authError = document.getElementById('auth-error');
  const loginForm = document.getElementById('login-form');
  const registerForm = document.getElementById('register-form');
  const regPassword = document.getElementById('reg-password');
  const pwStrengthBar = document.getElementById('pw-strength-bar');
  const pwChecklist = document.getElementById('pw-checklist');

  const accountModal = document.getElementById('account-modal');
  const btnCloseAccount = document.getElementById('btn-close-account');
  const sessionsList = document.getElementById('sessions-list');
  const btnModalLogoutAll = document.getElementById('btn-modal-logout-all');
  const changePwForm = document.getElementById('change-pw-form');
  const cpwError = document.getElementById('cpw-error');

  // Trust / Report / Admin DOM References
  const reportModal = document.getElementById('report-modal');
  const btnCloseReport = document.getElementById('btn-close-report');
  const reportForm = document.getElementById('report-form');
  const reportEventId = document.getElementById('report-event-id');
  const reportEventLabel = document.getElementById('report-event-label');
  const reportReason = document.getElementById('report-reason');
  const reportDetails = document.getElementById('report-details');

  const adminModal = document.getElementById('admin-modal');
  const btnCloseAdmin = document.getElementById('btn-close-admin');
  const adminTabFlagged = document.getElementById('admin-tab-flagged');
  const adminTabUsers = document.getElementById('admin-tab-users');
  const adminFlaggedView = document.getElementById('admin-flagged-view');
  const adminUsersView = document.getElementById('admin-users-view');

  function renderTrustBadge(evt) {
    const st = evt.trust_status || (evt.is_demo ? 'demo' : 'community');
    const icons = {
      demo: '🧪',
      verified_live: '✅',
      verified_host: '🛡️',
      flagged: '⚠️',
      hidden: '🚫',
      community: '👥',
    };
    const label = evt.trust_label || (evt.is_demo ? 'Sample Demo' : 'Community Post');
    return `<span class="trust-pill trust-${escapeHtml(st)}">${icons[st] || '👥'} ${escapeHtml(label)}</span>`;
  }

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

      const res = await apiFetch(`${API_BASE}/api/events?${params.toString()}`);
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

      const isGoing = Boolean(evt.is_user_going);
      const popupHtml = `
        <div class="space-y-2 p-1 min-w-[220px]">
          <div class="flex items-center justify-between gap-2">
            <span class="text-[10px] px-2 py-0.5 rounded-full font-bold uppercase tracking-wider ${getStatusBadgeClass(evt.status)}">
              ${evt.time_badge || 'Active'}
            </span>
            <span class="text-[11px] text-indigo-300 font-bold">📍 ${evt.distance_km} km away</span>
          </div>

          <div>${renderTrustBadge(evt)}</div>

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
            ${state.currentUser?.role === 'admin' ? `✨ Seed Pop-ups for ${escapeHtml(state.areaName)}` : '📢 Post the First Pop-up'}
          </button>
        </div>
      `;
      document.getElementById('btn-seed-area')?.addEventListener('click', () => {
        if (state.currentUser?.role === 'admin') {
          seedActivitiesAroundCurrent();
        } else {
          openCreateModalGuarded();
        }
      });
      return;
    }

    eventsFeedContainer.innerHTML = state.events.map((evt) => {
      const isGoing = Boolean(evt.is_user_going);
      const isOwner = Boolean(evt.is_owner);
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
            <div class="flex items-center justify-between gap-2">
              ${renderTrustBadge(evt)}
              ${!evt.is_demo && evt.checkin_count > 0 ? `<span class="text-[10px] text-emerald-400 font-semibold">✓ ${evt.checkin_count} on-site</span>` : ''}
            </div>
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

            <div class="flex items-center space-x-1.5">
              ${!evt.is_demo ? `<button class="btn-checkin px-2 py-1 rounded-lg text-[10.5px] font-semibold transition border ${evt.user_checked_in ? 'bg-emerald-600/25 text-emerald-300 border-emerald-500/40' : 'bg-slate-800 hover:bg-emerald-900/50 text-slate-300 hover:text-emerald-200 border-slate-700/70'}" data-id="${evt.id}" title="Confirm on-site via GPS (≤300m)">${evt.user_checked_in ? '✓ Here' : "📍 I'm Here"}</button>` : ''}
              ${!evt.is_demo && !isOwner ? `<button class="btn-report-event px-2 py-1 rounded-lg text-[10.5px] font-semibold transition border ${evt.user_reported ? 'bg-amber-900/40 text-amber-300 border-amber-500/40' : 'bg-slate-800 hover:bg-rose-950/60 text-slate-400 hover:text-rose-300 border-slate-700/70'}" data-id="${evt.id}" data-title="${escapeHtml(evt.title)}" title="Report fake or suspicious activity">🚩</button>` : ''}
              ${isOwner ? `<button class="btn-delete-event px-2 py-1 rounded-lg text-[11px] font-semibold text-rose-300 hover:text-white bg-rose-950/50 hover:bg-rose-700/70 border border-rose-500/30 transition" data-id="${evt.id}" title="Delete your activity">🗑</button>` : ''}
              <button class="btn-focus-map px-2 py-1 rounded-lg text-[11px] font-semibold text-slate-300 hover:text-white bg-slate-800 hover:bg-slate-700 transition" data-id="${evt.id}" title="Focus on map">
                🗺️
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
        if (e.target.closest('.btn-attend') || e.target.closest('.btn-delete-event') || e.target.closest('.btn-checkin') || e.target.closest('.btn-report-event')) return;
        focusEventOnMap(evtId);
      });

      const btnMap = card.querySelector('.btn-focus-map');
      btnMap?.addEventListener('click', (e) => {
        e.stopPropagation();
        focusEventOnMap(evtId);
      });

      const btnCheckin = card.querySelector('.btn-checkin');
      btnCheckin?.addEventListener('click', (e) => {
        e.stopPropagation();
        handleCheckin(evtId);
      });

      const btnReport = card.querySelector('.btn-report-event');
      btnReport?.addEventListener('click', (e) => {
        e.stopPropagation();
        openReportModal(evtId, btnReport.getAttribute('data-title') || 'Activity');
      });

      const btnDel = card.querySelector('.btn-delete-event');
      btnDel?.addEventListener('click', (e) => {
        e.stopPropagation();
        handleDeleteEvent(evtId);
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

  // Handle Server-Backed RSVP Toggle (Requires Auth)
  async function handleAttend(evtId) {
    if (!state.currentUser) {
      state.pendingAction = () => handleAttend(evtId);
      openAuthModal('login', 'Sign in to RSVP and reserve your spot.');
      return;
    }

    const evt = state.events.find((e) => e.id === evtId);
    const alreadyGoing = Boolean(evt?.is_user_going);
    const method = alreadyGoing ? 'DELETE' : 'POST';

    try {
      const res = await apiFetch(`${API_BASE}/api/events/${evtId}/attend`, { method });
      if (res.status === 401) {
        setAuthState(null, null);
        state.pendingAction = () => handleAttend(evtId);
        openAuthModal('login', 'Your session expired. Please sign in again.');
        return;
      }
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'RSVP failed');

      if (evt) {
        evt.attendees = data.attendees;
        evt.is_user_going = data.is_user_going;
      }
      showToast(data.is_user_going ? `🎉 You're in! ${data.attendees} attending.` : `RSVP removed. ${data.attendees} attending.`, 'success');
      updateUI();
    } catch (err) {
      showToast(err.message || 'Could not update attendance', 'warning');
    }
  }

  // Delete Own Event (or Admin)
  async function handleDeleteEvent(evtId) {
    if (!confirm('Delete this activity permanently?')) return;
    try {
      const res = await apiFetch(`${API_BASE}/api/events/${evtId}`, { method: 'DELETE' });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Delete failed');
      showToast('🗑 Activity deleted.', 'info');
      fetchEvents();
    } catch (err) {
      showToast(err.message || 'Could not delete activity', 'warning');
    }
  }

  // GPS On-Site Check-in (must be within 300 m of event pin)
  function handleCheckin(evtId) {
    if (!state.currentUser) {
      window.location.replace('/login?reason=rsvp');
      return;
    }
    if (!navigator.geolocation) {
      showToast('GPS is not supported by your browser.', 'warning');
      return;
    }
    showToast('📡 Verifying your GPS distance to this activity...', 'info');
    navigator.geolocation.getCurrentPosition(
      async (pos) => {
        try {
          const res = await apiFetch(`${API_BASE}/api/events/${evtId}/checkin`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ latitude: pos.coords.latitude, longitude: pos.coords.longitude })
          });
          const data = await res.json();
          if (!res.ok) {
            showToast(data.detail || 'Check-in failed.', 'warning');
            return;
          }
          showToast(`✅ ${data.message}`, 'success');
          fetchEvents();
        } catch (_) {
          showToast('Network error during check-in.', 'warning');
        }
      },
      () => {
        showToast('Enable location access to verify you are physically at the event.', 'warning');
      },
      { timeout: 8000, enableHighAccuracy: true }
    );
  }

  // Report Fake / Suspicious Activity
  function openReportModal(evtId, title) {
    if (reportEventId) reportEventId.value = evtId;
    if (reportEventLabel) reportEventLabel.textContent = title;
    if (reportDetails) reportDetails.value = '';
    if (reportReason) reportReason.value = 'fake_event';
    reportModal?.classList.remove('hidden');
  }

  // Admin Moderation Panel Loader
  async function loadAdminModeration() {
    if (!adminFlaggedView || !adminUsersView) return;
    adminFlaggedView.innerHTML = '<p class="text-slate-400">Loading flagged reports...</p>';
    adminUsersView.innerHTML = '<p class="text-slate-400">Loading users...</p>';
    try {
      const res = await apiFetch(`${API_BASE}/api/admin/moderation`);
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Failed to load moderation panel');

      if (!data.flagged_events.length) {
        adminFlaggedView.innerHTML = '<div class="p-6 text-center text-slate-400 bg-slate-900/50 rounded-2xl border border-slate-800">All clear — no flagged or hidden activities right now.</div>';
      } else {
        adminFlaggedView.innerHTML = data.flagged_events.map(ev => `
          <div class="bg-slate-900/80 border ${ev.is_hidden ? 'border-rose-500/40' : 'border-amber-500/35'} rounded-2xl p-3.5 space-y-2">
            <div class="flex items-start justify-between gap-2">
              <div class="min-w-0">
                <div class="flex items-center space-x-2">
                  <span class="font-bold text-white truncate">${escapeHtml(ev.title)}</span>
                  <span class="trust-pill ${ev.is_hidden ? 'trust-hidden' : 'trust-flagged'}">${ev.is_hidden ? 'HIDDEN' : 'FLAGGED'} · ${ev.report_count} report(s)</span>
                </div>
                <p class="text-[11px] text-slate-400 mt-0.5">${escapeHtml(ev.location_name)} · By ${escapeHtml(ev.creator_name || 'Unknown')}</p>
              </div>
              <div class="flex items-center space-x-1.5 shrink-0">
                <button type="button" class="btn-adm-restore px-2.5 py-1 rounded-lg bg-emerald-700/70 hover:bg-emerald-600 text-white font-bold text-[10.5px]" data-id="${escapeHtml(ev.id)}">Restore</button>
                <button type="button" class="btn-adm-delete px-2.5 py-1 rounded-lg bg-rose-700/70 hover:bg-rose-600 text-white font-bold text-[10.5px]" data-id="${escapeHtml(ev.id)}">Delete</button>
              </div>
            </div>
            <div class="flex flex-wrap gap-1.5">
              ${(ev.reports || []).map(r => `<span class="text-[10px] px-2 py-0.5 rounded bg-slate-800 text-slate-300 border border-slate-700">${escapeHtml(r.reason)}${r.details ? ': ' + escapeHtml(r.details) : ''}</span>`).join('')}
            </div>
          </div>
        `).join('');

        adminFlaggedView.querySelectorAll('.btn-adm-restore').forEach(b => {
          b.addEventListener('click', async () => {
            const id = b.getAttribute('data-id');
            const r = await apiFetch(`${API_BASE}/api/admin/events/${id}/restore`, { method: 'POST' });
            if (r.ok) { showToast('Activity restored & reports cleared.', 'success'); loadAdminModeration(); fetchEvents(); }
          });
        });
        adminFlaggedView.querySelectorAll('.btn-adm-delete').forEach(b => {
          b.addEventListener('click', async () => {
            if (!confirm('Permanently delete this flagged activity?')) return;
            const id = b.getAttribute('data-id');
            const r = await apiFetch(`${API_BASE}/api/events/${id}`, { method: 'DELETE' });
            if (r.ok) { showToast('Fake activity removed.', 'info'); loadAdminModeration(); fetchEvents(); }
          });
        });
      }

      adminUsersView.innerHTML = data.users.map(u => `
        <div class="bg-slate-900/80 border border-slate-800 rounded-xl p-3 flex items-center justify-between gap-2">
          <div class="min-w-0">
            <div class="flex items-center space-x-1.5">
              <span class="font-bold text-white truncate">${escapeHtml(u.display_name)}</span>
              ${u.role === 'admin' ? '<span class="text-[9px] px-1.5 py-0.5 rounded bg-amber-500/20 text-amber-300 border border-amber-500/40 font-bold">ADMIN</span>' : ''}
              ${u.is_verified ? '<span class="trust-pill trust-verified_host">🛡️ Verified Host</span>' : ''}
            </div>
            <p class="text-[10.5px] text-slate-400 truncate">${escapeHtml(u.email)} · ${u.events_created} posts · ${u.reports_received} flags</p>
          </div>
          <button type="button" class="btn-adm-verify px-2.5 py-1 rounded-lg text-[10.5px] font-bold transition shrink-0 ${u.is_verified ? 'bg-slate-800 hover:bg-slate-700 text-slate-300' : 'bg-cyan-600 hover:bg-cyan-500 text-white'}" data-uid="${escapeHtml(u.id)}">
            ${u.is_verified ? 'Revoke' : 'Verify Host'}
          </button>
        </div>
      `).join('');

      adminUsersView.querySelectorAll('.btn-adm-verify').forEach(b => {
        b.addEventListener('click', async () => {
          const uid = b.getAttribute('data-uid');
          const r = await apiFetch(`${API_BASE}/api/admin/users/${uid}/verify`, { method: 'POST' });
          const d = await r.json();
          if (r.ok) { showToast(d.message, 'success'); loadAdminModeration(); fetchEvents(); }
        });
      });
    } catch (err) {
      adminFlaggedView.innerHTML = `<p class="text-rose-400">${escapeHtml(err.message)}</p>`;
    }
  }

  // Seed sample activities (Admin only)
  async function seedActivitiesAroundCurrent() {
    try {
      showToast(`✨ Seeding activities for ${state.areaName}...`, 'info');
      const res = await apiFetch(`${API_BASE}/api/events/seed`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ latitude: state.userLat, longitude: state.userLng, count: 6 })
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Failed to seed');
      showToast(`🎉 ${data.message}`, 'success');
      fetchEvents();
    } catch (err) {
      showToast(err.message || 'Failed to seed activities', 'warning');
    }
  }

  // =====================================================================
  // AUTHENTICATION & SESSION UI CONTROLLER
  // =====================================================================

  function setAuthState(user, csrfToken) {
    state.currentUser = user || null;
    if (csrfToken !== undefined) state.csrfToken = csrfToken || null;

    if (user) {
      btnOpenAuth?.classList.add('hidden');
      userMenuWrap?.classList.remove('hidden');
      const initials = (user.display_name || user.email || 'U')
        .split(/\s+/).map(w => w[0]).join('').slice(0, 2).toUpperCase();
      if (userAvatar) userAvatar.textContent = initials;
      if (userDisplayLabel) userDisplayLabel.textContent = user.display_name;
      if (ddUserName) ddUserName.textContent = user.display_name;
      if (ddUserEmail) ddUserEmail.textContent = user.email;
      if (ddUserRole) {
        ddUserRole.textContent = (user.role || 'user').toUpperCase();
        ddUserRole.className = user.role === 'admin'
          ? 'text-[9px] uppercase font-bold tracking-wider px-1.5 py-0.5 rounded bg-amber-500/20 text-amber-300 border border-amber-500/40'
          : 'text-[9px] uppercase font-bold tracking-wider px-1.5 py-0.5 rounded bg-indigo-500/20 text-indigo-300 border border-indigo-500/30';
      }
      if (modalPostingAs) modalPostingAs.textContent = `${user.display_name} (${user.email})`;
      if (btnOpenAdmin) btnOpenAdmin.classList.toggle('hidden', user.role !== 'admin');
    } else {
      btnOpenAuth?.classList.remove('hidden');
      userMenuWrap?.classList.add('hidden');
      userDropdown?.classList.add('hidden');
      btnOpenAdmin?.classList.add('hidden');
    }
  }

  async function restoreSession() {
    try {
      const res = await apiFetch(`${API_BASE}/api/auth/me`);
      if (res.ok) {
        const data = await res.json();
        setAuthState(data.user, data.csrf_token);
        fetchEvents();
        // Auto-open Admin Moderation Panel when redirected from Admin login tab
        if (new URLSearchParams(window.location.search).get('admin') === '1' && data.user?.role === 'admin') {
          adminModal?.classList.remove('hidden');
          loadAdminModeration();
        }
      } else {
        setAuthState(null, null);
        // Protect main map page: redirect unauthenticated visitors back to login
        window.location.replace('/');
      }
    } catch (_) {
      setAuthState(null, null);
    }
  }

  function showAuthError(msg) {
    if (!authError) return;
    if (!msg) {
      authError.classList.add('hidden');
      authError.textContent = '';
      return;
    }
    authError.textContent = msg;
    authError.classList.remove('hidden');
  }

  function switchAuthTab(mode) {
    showAuthError('');
    if (mode === 'register') {
      tabRegister?.classList.add('bg-indigo-600', 'text-white', 'font-bold');
      tabRegister?.classList.remove('text-slate-400', 'font-semibold');
      tabLogin?.classList.remove('bg-indigo-600', 'text-white', 'font-bold');
      tabLogin?.classList.add('text-slate-400', 'font-semibold');
      loginForm?.classList.add('hidden');
      registerForm?.classList.remove('hidden');
    } else {
      tabLogin?.classList.add('bg-indigo-600', 'text-white', 'font-bold');
      tabLogin?.classList.remove('text-slate-400', 'font-semibold');
      tabRegister?.classList.remove('bg-indigo-600', 'text-white', 'font-bold');
      tabRegister?.classList.add('text-slate-400', 'font-semibold');
      registerForm?.classList.add('hidden');
      loginForm?.classList.remove('hidden');
    }
  }

  function openAuthModal(mode = 'login', notice = '') {
    switchAuthTab(mode);
    if (notice) showAuthError(notice);
    authModal?.classList.remove('hidden');
  }

  function closeAuthModal() {
    authModal?.classList.add('hidden');
    showAuthError('');
  }

  function openCreateModalGuarded() {
    if (!state.currentUser) {
      state.pendingAction = () => openCreateModalGuarded();
      openAuthModal('login', 'Sign in to publish a live pop-up activity.');
      return;
    }
    state.modalCoords = { lat: state.userLat, lng: state.userLng };
    if (modalCoordsLabel) modalCoordsLabel.textContent = `Lat: ${state.userLat.toFixed(4)}, Lng: ${state.userLng.toFixed(4)}`;
    if (modalPostingAs) modalPostingAs.textContent = `${state.currentUser.display_name} (${state.currentUser.email})`;
    createModal?.classList.remove('hidden');
  }

  function updatePasswordMeter(pw) {
    const checks = {
      len: pw.length >= 10,
      upper: /[A-Z]/.test(pw),
      lower: /[a-z]/.test(pw),
      digit: /\d/.test(pw),
      sym: /[^A-Za-z0-9\s]/.test(pw),
    };
    let score = 0;
    Object.entries(checks).forEach(([k, ok]) => {
      if (ok) score++;
      const li = pwChecklist?.querySelector(`[data-rule="${k}"]`);
      if (li) {
        li.classList.toggle('ok', ok);
        li.textContent = `${ok ? '✓' : '○'} ${li.textContent.slice(2)}`;
      }
    });
    if (pwStrengthBar) {
      const pct = (score / 5) * 100;
      pwStrengthBar.style.width = `${pct}%`;
      pwStrengthBar.className = `h-full transition-all duration-200 ${
        score <= 2 ? 'bg-rose-500' : score <= 4 ? 'bg-amber-400' : 'bg-emerald-400'
      }`;
    }
  }

  async function loadSessionsModal() {
    if (!sessionsList) return;
    sessionsList.innerHTML = '<p class="text-slate-400 text-[11px]">Loading active sessions...</p>';
    try {
      const res = await apiFetch(`${API_BASE}/api/auth/sessions`);
      if (!res.ok) throw new Error('Could not load sessions');
      const sessions = await res.json();
      if (!sessions.length) {
        sessionsList.innerHTML = '<p class="text-slate-400 text-[11px]">No active sessions found.</p>';
        return;
      }
      sessionsList.innerHTML = sessions.map(s => `
        <div class="bg-slate-900/80 border border-slate-800 rounded-xl p-2.5 flex items-center justify-between gap-2">
          <div class="min-w-0">
            <div class="flex items-center space-x-1.5">
              <span class="font-semibold text-slate-100 truncate">${escapeHtml((s.user_agent || 'Browser').slice(0, 46))}</span>
              ${s.is_current ? '<span class="text-[9px] px-1.5 py-0.5 rounded bg-emerald-500/20 text-emerald-300 border border-emerald-500/30 font-bold">CURRENT</span>' : ''}
            </div>
            <p class="text-[10px] text-slate-400 font-mono mt-0.5">IP: ${escapeHtml(s.ip_address || 'unknown')} • Seen: ${escapeHtml((s.last_seen_at || '').slice(0, 16).replace('T', ' '))}</p>
          </div>
          <button type="button" class="btn-revoke-session px-2.5 py-1 rounded-lg text-[10px] font-bold bg-rose-950/60 hover:bg-rose-700/70 text-rose-300 hover:text-white border border-rose-500/30 transition shrink-0" data-sid="${escapeHtml(s.id)}">
            Revoke
          </button>
        </div>
      `).join('');

      sessionsList.querySelectorAll('.btn-revoke-session').forEach(btn => {
        btn.addEventListener('click', async () => {
          const sid = btn.getAttribute('data-sid');
          const r = await apiFetch(`${API_BASE}/api/auth/sessions/${sid}`, { method: 'DELETE' });
          if (r.ok) {
            showToast('Session revoked.', 'info');
            const wasCurrent = sessions.find(x => x.id === sid)?.is_current;
            if (wasCurrent) {
              setAuthState(null, null);
              window.location.replace('/');
            } else {
              loadSessionsModal();
            }
          }
        });
      });
    } catch (err) {
      sessionsList.innerHTML = `<p class="text-rose-400 text-[11px]">${escapeHtml(err.message)}</p>`;
    }
  }

  async function doLogout(allDevices = false) {
    try {
      const endpoint = allDevices ? '/api/auth/logout-all' : '/api/auth/logout';
      await apiFetch(`${API_BASE}${endpoint}`, { method: 'POST' });
    } catch (_) { /* still clear local UI state */ }
    setAuthState(null, null);
    accountModal?.classList.add('hidden');
    window.location.replace('/');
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

    // Modal (Auth Guarded)
    if (btnOpenCreate) {
      btnOpenCreate.addEventListener('click', openCreateModalGuarded);
    }

    // Auth Controls (Link navigates to /login split-screen page; modal stays as fallback)
    btnCloseAuth?.addEventListener('click', closeAuthModal);
    authModal?.addEventListener('click', (e) => { if (e.target === authModal) closeAuthModal(); });
    tabLogin?.addEventListener('click', () => switchAuthTab('login'));
    tabRegister?.addEventListener('click', () => switchAuthTab('register'));

    // Toggle password visibility buttons
    document.querySelectorAll('.toggle-pw').forEach((btn) => {
      btn.addEventListener('click', () => {
        const inp = document.getElementById(btn.getAttribute('data-target'));
        if (!inp) return;
        const show = inp.type === 'password';
        inp.type = show ? 'text' : 'password';
        btn.textContent = show ? 'Hide' : 'Show';
      });
    });

    regPassword?.addEventListener('input', (e) => updatePasswordMeter(e.target.value));

    // User profile dropdown
    btnUserMenu?.addEventListener('click', (e) => {
      e.stopPropagation();
      userDropdown?.classList.toggle('hidden');
    });
    document.addEventListener('click', () => userDropdown?.classList.add('hidden'));

    btnOpenAccount?.addEventListener('click', () => {
      userDropdown?.classList.add('hidden');
      cpwError?.classList.add('hidden');
      accountModal?.classList.remove('hidden');
      loadSessionsModal();
    });
    btnOpenAdmin?.addEventListener('click', () => {
      userDropdown?.classList.add('hidden');
      adminModal?.classList.remove('hidden');
      loadAdminModeration();
    });
    btnCloseAdmin?.addEventListener('click', () => adminModal?.classList.add('hidden'));
    adminModal?.addEventListener('click', (e) => { if (e.target === adminModal) adminModal.classList.add('hidden'); });
    adminTabFlagged?.addEventListener('click', () => {
      adminTabFlagged.classList.add('bg-amber-600', 'text-white', 'font-bold');
      adminTabFlagged.classList.remove('text-slate-400', 'font-semibold');
      adminTabUsers?.classList.remove('bg-amber-600', 'text-white', 'font-bold');
      adminTabUsers?.classList.add('text-slate-400', 'font-semibold');
      adminFlaggedView?.classList.remove('hidden');
      adminUsersView?.classList.add('hidden');
    });
    adminTabUsers?.addEventListener('click', () => {
      adminTabUsers.classList.add('bg-amber-600', 'text-white', 'font-bold');
      adminTabUsers.classList.remove('text-slate-400', 'font-semibold');
      adminTabFlagged?.classList.remove('bg-amber-600', 'text-white', 'font-bold');
      adminTabFlagged?.classList.add('text-slate-400', 'font-semibold');
      adminUsersView?.classList.remove('hidden');
      adminFlaggedView?.classList.add('hidden');
    });

    // Report Modal Submit
    btnCloseReport?.addEventListener('click', () => reportModal?.classList.add('hidden'));
    reportModal?.addEventListener('click', (e) => { if (e.target === reportModal) reportModal.classList.add('hidden'); });
    reportForm?.addEventListener('submit', async (e) => {
      e.preventDefault();
      const id = reportEventId?.value;
      if (!id) return;
      try {
        const res = await apiFetch(`${API_BASE}/api/events/${id}/report`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            reason: reportReason?.value || 'fake_event',
            details: reportDetails?.value || ''
          })
        });
        const data = await res.json();
        if (!res.ok) {
          showToast(data.detail || 'Could not submit report.', 'warning');
          return;
        }
        reportModal?.classList.add('hidden');
        showToast(`🚩 ${data.message}`, data.is_hidden ? 'warning' : 'info');
        fetchEvents();
      } catch (_) {
        showToast('Network error submitting report.', 'warning');
      }
    });
    btnCloseAccount?.addEventListener('click', () => accountModal?.classList.add('hidden'));
    accountModal?.addEventListener('click', (e) => { if (e.target === accountModal) accountModal.classList.add('hidden'); });
    btnLogout?.addEventListener('click', () => doLogout(false));
    btnLogoutAll?.addEventListener('click', () => doLogout(true));
    btnModalLogoutAll?.addEventListener('click', () => doLogout(true));

    // Login Submit
    loginForm?.addEventListener('submit', async (e) => {
      e.preventDefault();
      showAuthError('');
      const email = document.getElementById('login-email').value.trim();
      const password = document.getElementById('login-password').value;
      try {
        const res = await apiFetch(`${API_BASE}/api/auth/login`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ email, password })
        });
        const data = await res.json();
        if (!res.ok) {
          showAuthError(data.detail || 'Sign in failed.');
          return;
        }
        setAuthState(data.user, data.csrf_token);
        loginForm.reset();
        closeAuthModal();
        showToast(`👋 Welcome back, ${data.user.display_name}!`, 'success');
        await fetchEvents();
        if (state.pendingAction) {
          const fn = state.pendingAction;
          state.pendingAction = null;
          fn();
        }
      } catch (err) {
        showAuthError('Network error. Please try again.');
      }
    });

    // Register Submit
    registerForm?.addEventListener('submit', async (e) => {
      e.preventDefault();
      showAuthError('');
      const display_name = document.getElementById('reg-name').value.trim();
      const email = document.getElementById('reg-email').value.trim();
      const password = regPassword.value;
      try {
        const res = await apiFetch(`${API_BASE}/api/auth/register`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ display_name, email, password })
        });
        const data = await res.json();
        if (!res.ok) {
          showAuthError(data.detail || 'Registration failed.');
          return;
        }
        setAuthState(data.user, data.csrf_token);
        registerForm.reset();
        updatePasswordMeter('');
        closeAuthModal();
        showToast(`🎉 Account created! Welcome, ${data.user.display_name}.`, 'success');
        await fetchEvents();
        if (state.pendingAction) {
          const fn = state.pendingAction;
          state.pendingAction = null;
          fn();
        }
      } catch (err) {
        showAuthError('Network error. Please try again.');
      }
    });

    // Change Password Submit
    changePwForm?.addEventListener('submit', async (e) => {
      e.preventDefault();
      cpwError?.classList.add('hidden');
      const current_password = document.getElementById('cpw-current').value;
      const new_password = document.getElementById('cpw-new').value;
      try {
        const res = await apiFetch(`${API_BASE}/api/auth/change-password`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ current_password, new_password })
        });
        const data = await res.json();
        if (!res.ok) {
          if (cpwError) {
            cpwError.textContent = data.detail || 'Could not update password.';
            cpwError.classList.remove('hidden');
          }
          return;
        }
        setAuthState(data.user, data.csrf_token);
        changePwForm.reset();
        showToast('🔒 Password updated. Other sessions revoked.', 'success');
        loadSessionsModal();
      } catch (_) {
        if (cpwError) {
          cpwError.textContent = 'Network error. Please try again.';
          cpwError.classList.remove('hidden');
        }
      }
    });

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
        category,
        emoji: CATEGORY_MAP[category]?.emoji || '📍',
        latitude: state.modalCoords ? state.modalCoords.lat : state.userLat,
        longitude: state.modalCoords ? state.modalCoords.lng : state.userLng,
        starts_at: startTime.toISOString().slice(0, 19),
        ends_at: endTime.toISOString().slice(0, 19)
      };

      try {
        const res = await apiFetch(`${API_BASE}/api/events`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload)
        });

        if (res.status === 401) {
          createModal.classList.add('hidden');
          setAuthState(null, null);
          openAuthModal('login', 'Session expired. Please sign in to publish.');
          return;
        }
        const newEvent = await res.json();
        if (!res.ok) throw new Error(newEvent.detail || 'Failed to create activity');

        createModal.classList.add('hidden');
        createEventForm.reset();
        showToast('🚀 Pop-up published to Bengaluru live map!', 'success');

        await fetchEvents();
        focusEventOnMap(newEvent.id);
      } catch (err) {
        showToast(err.message || 'Error publishing activity', 'warning');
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

  // Startup: Default to Indiranagar, Bengaluru immediately & restore auth session
  document.addEventListener('DOMContentLoaded', () => {
    initMap();
    setupListeners();
    restoreSession();
  });

})();
