/* ============================================
   SAFE ROUTE NAGPUR — APP LOGIC
   ============================================ */

// ─── AREA DATA (from model output) ─────────────────────────────────────────
const AREA_DATA = {
  "Dharampeth":   { lat:21.134, lng:79.061, safety_score:30.2,  danger_score:69.8,  risk_level:"High",   total_crimes:163, avg_risk_score:73.1, avg_lighting:5.4, avg_police_km:2.85, avg_hospital_km:2.67, night_crime_ratio:0.283, police_station:{name:"Dharampeth Police Station", lat:21.131, lng:79.058, phone:"0712-2552611"} },
  "Sadar":        { lat:21.147, lng:79.083, safety_score:47.6,  danger_score:52.4,  risk_level:"Medium", total_crimes:142, avg_risk_score:68.3, avg_lighting:5.9, avg_police_km:2.71, avg_hospital_km:2.54, night_crime_ratio:0.261, police_station:{name:"Sadar Police Station",       lat:21.147, lng:79.083, phone:"0712-2533100"} },
  "Sitabuldi":    { lat:21.149, lng:79.087, safety_score:55.2,  danger_score:44.8,  risk_level:"Medium", total_crimes:140, avg_risk_score:66.8, avg_lighting:6.1, avg_police_km:2.55, avg_hospital_km:2.44, night_crime_ratio:0.243, police_station:{name:"Sitabuldi Police Station",   lat:21.149, lng:79.087, phone:"0712-2722299"} },
  "Kotwali":      { lat:21.148, lng:79.090, safety_score:67.2,  danger_score:32.8,  risk_level:"Low",    total_crimes:136, avg_risk_score:62.1, avg_lighting:6.8, avg_police_km:2.30, avg_hospital_km:2.12, night_crime_ratio:0.221, police_station:{name:"Kotwali Police Station",     lat:21.148, lng:79.090, phone:"0712-2724488"} },
  "Ganeshpeth":   { lat:21.143, lng:79.094, safety_score:55.1,  danger_score:44.9,  risk_level:"Medium", total_crimes:143, avg_risk_score:67.2, avg_lighting:6.0, avg_police_km:2.58, avg_hospital_km:2.47, night_crime_ratio:0.252, police_station:{name:"Ganeshpeth Police Station",  lat:21.143, lng:79.094, phone:"0712-2723300"} },
  "Lakadganj":    { lat:21.157, lng:79.096, safety_score:33.1,  danger_score:66.8,  risk_level:"High",   total_crimes:155, avg_risk_score:71.4, avg_lighting:5.2, avg_police_km:3.10, avg_hospital_km:2.91, night_crime_ratio:0.277, police_station:{name:"Lakadganj Police Station",   lat:21.157, lng:79.096, phone:"0712-2726611"} },
  "Jaripatka":    { lat:21.181, lng:79.091, safety_score:42.2,  danger_score:57.8,  risk_level:"Medium", total_crimes:148, avg_risk_score:69.5, avg_lighting:5.6, avg_police_km:2.95, avg_hospital_km:2.73, night_crime_ratio:0.270, police_station:{name:"Jaripatka Police Station",   lat:21.179, lng:79.091, phone:"0712-2746622"} },
  "Nandanvan":    { lat:21.138, lng:79.128, safety_score:56.2,  danger_score:43.8,  risk_level:"Medium", total_crimes:139, avg_risk_score:66.5, avg_lighting:6.2, avg_police_km:2.48, avg_hospital_km:2.38, night_crime_ratio:0.237, police_station:{name:"Nandanvan Police Station",   lat:21.138, lng:79.128, phone:"0712-2443311"} },
  "Ajni":         { lat:21.123, lng:79.115, safety_score:41.8,  danger_score:58.2,  risk_level:"Medium", total_crimes:146, avg_risk_score:69.8, avg_lighting:5.7, avg_police_km:2.97, avg_hospital_km:2.77, night_crime_ratio:0.267, police_station:{name:"Ajni Police Station",        lat:21.123, lng:79.115, phone:"0712-2443400"} },
  "Pratap Nagar": { lat:21.126, lng:79.073, safety_score:26.6,  danger_score:73.5,  risk_level:"High",   total_crimes:122, avg_risk_score:74.2, avg_lighting:4.8, avg_police_km:3.35, avg_hospital_km:3.14, night_crime_ratio:0.295, police_station:{name:"Pratap Nagar Police Station",lat:21.126, lng:79.073, phone:"0712-2524400"} }
};

// Area adjacency graph (Nagpur road network approximation)
const ADJACENCY = {
  "Dharampeth":   ["Pratap Nagar","Sadar","Sitabuldi","Kotwali"],
  "Pratap Nagar": ["Dharampeth","Sadar","Ajni"],
  "Sadar":        ["Dharampeth","Pratap Nagar","Sitabuldi","Kotwali","Ajni"],
  "Sitabuldi":    ["Dharampeth","Sadar","Kotwali","Ganeshpeth"],
  "Kotwali":      ["Dharampeth","Sadar","Sitabuldi","Ganeshpeth","Lakadganj","Nandanvan"],
  "Ganeshpeth":   ["Sitabuldi","Kotwali","Lakadganj","Jaripatka"],
  "Lakadganj":    ["Kotwali","Ganeshpeth","Jaripatka","Nandanvan"],
  "Jaripatka":    ["Ganeshpeth","Lakadganj","Nandanvan"],
  "Nandanvan":    ["Kotwali","Lakadganj","Jaripatka","Ajni"],
  "Ajni":         ["Pratap Nagar","Sadar","Nandanvan"]
};

// Crime type data for charts
const CRIME_DATA = {
  "Eve Teasing":        218, "Molestation":      211,
  "Sexual Harassment":  208, "Stalking":         207,
  "Domestic Violence":  206, "Assault":          195,
  "Kidnapping":         189
};

// Time slot data
const TIME_DATA = { "Morning": 348, "Afternoon": 372, "Evening": 356, "Night": 358 };

// ─── STATE ──────────────────────────────────────────────────────────────────
let map, drawnLayers = [], areaMarkers = [], selectedRouteIdx = 0;

// ─── INIT ────────────────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  initClock();
  populateSelects();
  initMap();
  initDashboard();
});

// ─── CLOCK ──────────────────────────────────────────────────────────────────
function initClock() {
  const el = document.getElementById('headerTime');
  function tick() {
    const now = new Date();
    el.textContent = now.toLocaleTimeString('en-IN', { hour:'2-digit', minute:'2-digit', second:'2-digit' });
  }
  tick(); setInterval(tick, 1000);
}

// ─── SELECTS ────────────────────────────────────────────────────────────────
function populateSelects() {
  const areas = Object.keys(AREA_DATA).sort();
  ['sourceArea','destArea'].forEach(id => {
    const sel = document.getElementById(id);
    areas.forEach(a => {
      const opt = document.createElement('option');
      opt.value = a; opt.textContent = a;
      sel.appendChild(opt);
    });
  });
}

function onSelectionChange() {
  const src = document.getElementById('sourceArea').value;
  const dst = document.getElementById('destArea').value;
  document.getElementById('findBtn').disabled = !(src && dst && src !== dst);
}

// ─── MAP INIT ────────────────────────────────────────────────────────────────
function initMap() {
  map = L.map('map', {
    center: [21.145, 79.090],
    zoom: 13,
    zoomControl: false
  });

  // Dark tile layer (CartoDB Dark Matter)
  L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
    attribution: '© OpenStreetMap © CARTO',
    maxZoom: 19
  }).addTo(map);

  L.control.zoom({ position: 'topright' }).addTo(map);

  // Draw area circles
  Object.entries(AREA_DATA).forEach(([name, data]) => {
    const color = getRiskColor(data.risk_level);
    const glow  = getRiskGlow(data.risk_level);

    // Pulsing circle
    const circle = L.circle([data.lat, data.lng], {
      radius: 700,
      color: color, fillColor: color,
      fillOpacity: 0.18, weight: 2, opacity: 0.7
    }).addTo(map);

    // Centre dot
    const dot = L.circleMarker([data.lat, data.lng], {
      radius: 7, color: color, fillColor: color,
      fillOpacity: 0.95, weight: 2
    }).addTo(map);

    // Popup
    const popupHtml = `
      <div class="popup-area-name">${name}</div>
      <div class="popup-row"><span>Risk Level</span><span><span class="risk-pill risk-${data.risk_level.toLowerCase()}">${data.risk_level}</span></span></div>
      <div class="popup-row"><span>Safety Score</span><span>${data.safety_score}/100</span></div>
      <div class="popup-row"><span>Total Crimes</span><span>${data.total_crimes}</span></div>
      <div class="popup-row"><span>Street Lighting</span><span>${data.avg_lighting}/10</span></div>
      <div class="popup-row"><span>Police Station</span><span>${data.avg_police_km} km</span></div>
    `;

    dot.bindPopup(popupHtml, { maxWidth: 240 });
    dot.on('click', () => showAreaInfo(name, data));

    // Label
    const label = L.divIcon({
      html: `<div style="
        background:rgba(17,24,39,0.92); color:#e2e8f0;
        padding:2px 8px; border-radius:6px; font-size:11px; font-weight:600;
        border:1px solid ${color}; white-space:nowrap; font-family:Inter,sans-serif;
        box-shadow:0 2px 8px rgba(0,0,0,0.5);">
        ${name}
      </div>`,
      iconAnchor: [-8, 8], className: ''
    });
    L.marker([data.lat + 0.006, data.lng], { icon: label }).addTo(map);

    areaMarkers.push({ name, circle, dot });
  });

  // Set nearest police in SOS bar (default: Kotwali - safest)
  document.getElementById('policeText').textContent = 'Kotwali Police Station — 100';
}

function getRiskColor(level) {
  if (level === 'High')   return '#ef4444';
  if (level === 'Medium') return '#f59e0b';
  return '#10b981';
}
function getRiskGlow(level) {
  if (level === 'High')   return 'rgba(239,68,68,0.6)';
  if (level === 'Medium') return 'rgba(245,158,11,0.6)';
  return 'rgba(16,185,129,0.6)';
}

// ─── ROUTING ────────────────────────────────────────────────────────────────
function findRoutes() {
  clearRoutes();
  const src  = document.getElementById('sourceArea').value;
  const dst  = document.getElementById('destArea').value;
  const time = document.getElementById('timeSlot').value;

  // Generate 3 route paths using BFS / path variants
  const routes = generateRoutes(src, dst, time);
  if (!routes || routes.length === 0) {
    alert('No route found between these areas!'); return;
  }

  // Sort by safety (highest safety first = recommended)
  routes.sort((a, b) => b.safetyScore - a.safetyScore);

  // Draw on map
  routes.forEach((route, idx) => {
    drawRoute(route, idx);
  });

  // Show cards
  showRouteCards(routes, src, dst);

  // Fit map
  const allPoints = routes.flatMap(r => r.path.map(a => [AREA_DATA[a].lat, AREA_DATA[a].lng]));
  map.fitBounds(allPoints, { padding: [60, 60] });

  // Select first (safest)
  selectRoute(0, routes);
}

// BFS to find shortest path
function bfs(src, dst) {
  const queue = [[src]];
  const visited = new Set([src]);
  while (queue.length) {
    const path = queue.shift();
    const node = path[path.length - 1];
    if (node === dst) return path;
    for (const neighbor of (ADJACENCY[node] || [])) {
      if (!visited.has(neighbor)) {
        visited.add(neighbor);
        queue.push([...path, neighbor]);
      }
    }
  }
  return null;
}

// Generate 3 route variants
function generateRoutes(src, dst, timeSlot) {
  const routes = [];
  const nightMultiplier = timeSlot === 'Night' ? 1.3 : timeSlot === 'Evening' ? 1.1 : 1.0;

  // Route 1: Shortest (BFS)
  const path1 = bfs(src, dst);
  if (path1) routes.push({ label:'Route A', path: path1 });

  // Route 2: Avoid highest-risk area on path1
  if (path1 && path1.length > 2) {
    const highRisk = path1.slice(1,-1).filter(a => AREA_DATA[a].risk_level === 'High').sort((a,b) => AREA_DATA[b].danger_score - AREA_DATA[a].danger_score)[0];
    if (highRisk) {
      // Try alternate: skip that area
      const altPath = findAlternatePath(src, dst, highRisk);
      if (altPath && altPath.join() !== path1.join()) routes.push({ label:'Route B', path: altPath });
    }
  }

  // Route 3: Another variant (via intermediate safe area)
  const safeAreas = Object.entries(AREA_DATA)
    .filter(([n,d]) => d.risk_level==='Low' && n!==src && n!==dst)
    .map(([n]) => n);
  for (const via of safeAreas) {
    const p1 = bfs(src, via);
    const p2 = bfs(via, dst);
    if (p1 && p2) {
      const combined = [...p1, ...p2.slice(1)];
      const unique = [...new Set(combined)];
      if (unique.join() !== (routes[0]?.path.join()) && unique.join() !== (routes[1]?.path.join())) {
        routes.push({ label:'Route C', path: unique }); break;
      }
    }
  }

  // If we couldn't generate 3 distinct routes, pad with slight variants
  while (routes.length < 3 && routes.length > 0) {
    const base = routes[0].path;
    routes.push({ label: `Route ${String.fromCharCode(65+routes.length)}`, path: base });
  }

  // Compute safety scores
  routes.forEach(route => {
    const scores = route.path.map(a => {
      const d = AREA_DATA[a];
      let score = d.safety_score;
      if (timeSlot === 'Night') score *= (1 - d.night_crime_ratio * 0.4);
      else if (timeSlot === 'Evening') score *= (1 - d.night_crime_ratio * 0.15);
      return score;
    });
    route.safetyScore   = Math.round(scores.reduce((a,b) => a+b, 0) / scores.length);
    route.dangerScore   = 100 - route.safetyScore;
    route.areas         = route.path.length;
    route.highRiskCount = route.path.filter(a => AREA_DATA[a].risk_level === 'High').length;
    route.riskLevel     = route.safetyScore >= 60 ? 'Low' : route.safetyScore >= 40 ? 'Medium' : 'High';
  });

  return routes.slice(0, 3);
}

function findAlternatePath(src, dst, avoid) {
  const adj2 = {};
  Object.entries(ADJACENCY).forEach(([k,v]) => {
    if (k !== avoid) adj2[k] = v.filter(n => n !== avoid);
  });
  const queue = [[src]]; const visited = new Set([src]);
  while (queue.length) {
    const path = queue.shift();
    const node = path[path.length-1];
    if (node === dst) return path;
    for (const n of (adj2[node] || [])) {
      if (!visited.has(n)) { visited.add(n); queue.push([...path, n]); }
    }
  }
  return bfs(src, dst); // fallback
}

function scoreToBadgeClass(riskLevel) {
  if (riskLevel === 'Low') return 'safe-card badge-safe fill-safe safe';
  if (riskLevel === 'Medium') return 'moderate-card badge-moderate fill-moderate moderate';
  return 'danger-card badge-danger fill-danger danger';
}

function showRouteCards(routes, src, dst) {
  const container = document.getElementById('routeCards');
  container.innerHTML = '';

  routes.forEach((route, idx) => {
    const cls = scoreToBadgeClass(route.riskLevel);
    const [cardCls, badgeCls, fillCls, dotCls] = [
      cls.split(' ')[0], cls.split(' ')[1], cls.split(' ')[2], cls.split(' ')[3]
    ];
    const isRecommended = idx === 0;

    const card = document.createElement('div');
    card.className = `route-card ${cardCls}${idx === 0 ? ' selected' : ''}`;
    card.id = `routeCard_${idx}`;
    card.onclick = () => selectRoute(idx, routes);

    card.innerHTML = `
      ${isRecommended ? '<div class="recommended-tag"><i class="fa-solid fa-star"></i> Recommended — Safest</div>' : ''}
      <div class="route-card-top">
        <div class="route-card-name">
          <span class="legend-dot ${dotCls}"></span>
          ${route.label}
        </div>
        <span class="route-badge ${badgeCls}">${route.riskLevel} Risk</span>
      </div>
      <div class="route-card-meta">
        <div class="meta-item"><i class="fa-solid fa-map-pin"></i> ${route.path.join(' → ')}</div>
      </div>
      <div class="route-card-meta" style="margin-top:6px">
        <div class="meta-item"><i class="fa-solid fa-route"></i> ${route.areas} areas</div>
        <div class="meta-item"><i class="fa-solid fa-triangle-exclamation"></i> ${route.highRiskCount} high-risk</div>
      </div>
      <div class="safety-bar-wrap">
        <div class="safety-bar-label">
          <span>Safety Score</span>
          <span>${route.safetyScore}/100</span>
        </div>
        <div class="safety-bar">
          <div class="safety-bar-fill ${fillCls}" style="width:${route.safetyScore}%"></div>
        </div>
      </div>
    `;
    container.appendChild(card);
  });

  document.getElementById('routeResults').classList.remove('hidden');
}

function selectRoute(idx, routes) {
  selectedRouteIdx = idx;
  document.querySelectorAll('.route-card').forEach((c, i) => {
    c.classList.toggle('selected', i === idx);
  });

  // Update route visibility on map
  drawnLayers.forEach((layer, i) => {
    if (layer.setStyle) {
      if (i === idx) {
        layer.setStyle({ opacity: 1, weight: 6 });
        layer.bringToFront();
      } else {
        layer.setStyle({ opacity: 0.3, weight: 3 });
      }
    }
  });

  // Update nearest police based on route
  const route = routes[idx];
  if (route) {
    const safestArea = route.path.reduce((prev, curr) =>
      AREA_DATA[curr].safety_score > AREA_DATA[prev].safety_score ? curr : prev
    );
    const ps = AREA_DATA[safestArea].police_station;
    if (ps) document.getElementById('policeText').textContent = `${ps.name} — ${ps.phone}`;
  }
}

function drawRoute(route, idx) {
  const colors = ['#10b981', '#f59e0b', '#ef4444'];
  const color  = route.riskLevel === 'Low' ? colors[0] : route.riskLevel === 'Medium' ? colors[1] : colors[2];

  const latlngs = route.path.map(a => [AREA_DATA[a].lat, AREA_DATA[a].lng]);

  const polyline = L.polyline(latlngs, {
    color: color, weight: idx === 0 ? 6 : 3,
    opacity: idx === 0 ? 1 : 0.35,
    dashArray: idx === 0 ? null : '8 6',
    lineCap: 'round', lineJoin: 'round'
  }).addTo(map);

  // Arrows along path
  if (idx === 0) {
    for (let i = 0; i < latlngs.length - 1; i++) {
      const mid = [(latlngs[i][0]+latlngs[i+1][0])/2, (latlngs[i][1]+latlngs[i+1][1])/2];
      const arrowIcon = L.divIcon({
        html: `<div style="color:${color};font-size:14px;text-shadow:0 0 6px rgba(0,0,0,0.8)">➤</div>`,
        className: '', iconAnchor: [7,7]
      });
      const arrow = L.marker(mid, { icon: arrowIcon }).addTo(map);
      drawnLayers.push(arrow);
    }
  }

  // Source marker
  if (idx === 0) {
    const srcData = AREA_DATA[route.path[0]];
    const srcIcon = L.divIcon({
      html: `<div style="background:#10b981;width:18px;height:18px;border-radius:50%;border:3px solid #fff;box-shadow:0 0 12px rgba(16,185,129,0.8)"></div>`,
      className: '', iconAnchor: [9,9]
    });
    const srcM = L.marker([srcData.lat, srcData.lng], { icon: srcIcon }).addTo(map);
    srcM.bindTooltip(`<strong>START: ${route.path[0]}</strong>`, { permanent: false });
    drawnLayers.push(srcM);

    // Dest marker
    const dstData = AREA_DATA[route.path[route.path.length-1]];
    const dstIcon = L.divIcon({
      html: `<div style="background:#ef4444;width:18px;height:18px;border-radius:50%;border:3px solid #fff;box-shadow:0 0 12px rgba(239,68,68,0.8)"></div>`,
      className: '', iconAnchor: [9,9]
    });
    const dstM = L.marker([dstData.lat, dstData.lng], { icon: dstIcon }).addTo(map);
    dstM.bindTooltip(`<strong>END: ${route.path[route.path.length-1]}</strong>`, { permanent: false });
    drawnLayers.push(dstM);
  }

  drawnLayers.push(polyline);
}

function clearRoutes() {
  drawnLayers.forEach(l => map.removeLayer(l));
  drawnLayers = [];
  document.getElementById('routeResults').classList.add('hidden');
}

// ─── AREA INFO CARD ─────────────────────────────────────────────────────────
function showAreaInfo(name, data) {
  const riskCls = `risk-${data.risk_level.toLowerCase()}`;
  document.getElementById('areaInfoContent').innerHTML = `
    <div class="area-info-name"><i class="fa-solid fa-location-dot" style="color:${getRiskColor(data.risk_level)}"></i> ${name}</div>
    <div class="area-info-row"><span>Risk Level</span><span class="risk-pill ${riskCls}">${data.risk_level}</span></div>
    <div class="area-info-row"><span>Safety Score</span><span class="area-info-val">${data.safety_score}/100</span></div>
    <div class="area-info-row"><span>Total Crimes</span><span class="area-info-val">${data.total_crimes}</span></div>
    <div class="area-info-row"><span>Street Lighting</span><span class="area-info-val">${data.avg_lighting}/10</span></div>
    <div class="area-info-row"><span>Nearest Police</span><span class="area-info-val">${data.avg_police_km} km</span></div>
    <div class="area-info-row"><span>Nearest Hospital</span><span class="area-info-val">${data.avg_hospital_km} km</span></div>
    <div class="area-info-row"><span>Night Crime %</span><span class="area-info-val">${(data.night_crime_ratio*100).toFixed(1)}%</span></div>
    <div style="margin-top:10px;font-size:0.75rem;color:#94a3b8;">
      <i class="fa-solid fa-building-shield" style="color:#a855f7"></i> ${data.police_station.name}<br>
      <i class="fa-solid fa-phone" style="color:#a855f7"></i> ${data.police_station.phone}
    </div>
  `;
  document.getElementById('areaInfoCard').classList.remove('hidden');
}
function closeAreaInfo() { document.getElementById('areaInfoCard').classList.add('hidden'); }

// ─── PANEL TOGGLE ────────────────────────────────────────────────────────────
function togglePanel() {
  const panel  = document.getElementById('routePanel');
  const toggle = document.getElementById('panelToggle');
  panel.classList.toggle('collapsed');
  toggle.querySelector('i').className = panel.classList.contains('collapsed')
    ? 'fa-solid fa-chevron-right' : 'fa-solid fa-chevron-left';
}

// ─── TAB NAV ─────────────────────────────────────────────────────────────────
function showTab(tab) {
  document.querySelectorAll('.tab-content').forEach(el => el.classList.remove('active'));
  document.querySelectorAll('.nav-btn').forEach(el => el.classList.remove('active'));
  document.getElementById(`tab${tab.charAt(0).toUpperCase()+tab.slice(1)}`).classList.add('active');
  document.getElementById(`nav${tab.charAt(0).toUpperCase()+tab.slice(1)}`).classList.add('active');
  if (tab === 'map') setTimeout(() => map.invalidateSize(), 100);
}

// ─── SOS ─────────────────────────────────────────────────────────────────────
function triggerSOS() {
  document.getElementById('sosOverlay').classList.remove('hidden');
  // Vibrate if supported
  if (navigator.vibrate) navigator.vibrate([200, 100, 200, 100, 200]);
}
function closeSOS() { document.getElementById('sosOverlay').classList.add('hidden'); }

// ─── DASHBOARD ───────────────────────────────────────────────────────────────
function initDashboard() {
  // Stats
  const areas = Object.values(AREA_DATA);
  const highRisk = areas.filter(a => a.risk_level === 'High').length;
  const totalCrimes = areas.reduce((s,a) => s+a.total_crimes, 0);
  const nightTotal = areas.reduce((s,a) => s + Math.round(a.total_crimes * a.night_crime_ratio), 0);
  const safest = Object.entries(AREA_DATA).sort((a,b) => b[1].safety_score-a[1].safety_score)[0][0];

  document.getElementById('statTotal').textContent = totalCrimes.toLocaleString();
  document.getElementById('statHighRisk').textContent = highRisk;
  document.getElementById('statNightPct').textContent = Math.round(nightTotal/totalCrimes*100) + '%';
  document.getElementById('statSafest').textContent = safest;

  // Chart defaults
  Chart.defaults.color = '#94a3b8';
  Chart.defaults.font.family = 'Inter, sans-serif';

  // Safety Score Chart
  const areaNames = Object.keys(AREA_DATA).sort((a,b) => AREA_DATA[b].safety_score - AREA_DATA[a].safety_score);
  const safetyScores = areaNames.map(a => AREA_DATA[a].safety_score);
  const safetyColors = areaNames.map(a => {
    const rl = AREA_DATA[a].risk_level;
    return rl==='High'?'rgba(239,68,68,0.8)':rl==='Medium'?'rgba(245,158,11,0.8)':'rgba(16,185,129,0.8)';
  });

  new Chart(document.getElementById('chartSafety'), {
    type: 'bar',
    data: {
      labels: areaNames,
      datasets: [{
        label: 'Safety Score',
        data: safetyScores,
        backgroundColor: safetyColors,
        borderColor: safetyColors.map(c=>c.replace('0.8','1')),
        borderWidth: 1, borderRadius: 6
      }]
    },
    options: {
      responsive: true, maintainAspectRatio: true,
      plugins: {
        legend: { display: false },
        tooltip: {
          callbacks: {
            label: ctx => `Safety: ${ctx.raw}/100 — ${AREA_DATA[ctx.label].risk_level} Risk`
          }
        }
      },
      scales: {
        y: { min: 0, max: 100, grid: { color:'rgba(255,255,255,0.05)' },
             ticks: { callback: v => v+'' } },
        x: { grid: { display: false } }
      }
    }
  });

  // Crime Type Pie
  const crimeLabels = Object.keys(CRIME_DATA);
  const crimeVals   = Object.values(CRIME_DATA);
  const crimeColors = ['#f87171','#fb923c','#fbbf24','#a78bfa','#60a5fa','#34d399','#f472b6'];

  new Chart(document.getElementById('chartCrimeType'), {
    type: 'doughnut',
    data: {
      labels: crimeLabels,
      datasets: [{ data: crimeVals, backgroundColor: crimeColors, borderColor:'rgba(0,0,0,0.2)', borderWidth:2, hoverOffset:8 }]
    },
    options: {
      responsive: true, maintainAspectRatio: true,
      plugins: { legend: { position:'bottom', labels: { padding:12, font:{size:11} } } }
    }
  });

  // Time Slot Bar
  const timeLabels = Object.keys(TIME_DATA);
  const timeVals   = Object.values(TIME_DATA);
  const timeColors = ['#f39c12','#3498db','#9b59b6','#e74c3c'];

  new Chart(document.getElementById('chartTimeSlot'), {
    type: 'bar',
    data: {
      labels: timeLabels,
      datasets: [{ label:'Crimes', data: timeVals, backgroundColor: timeColors, borderRadius:8, borderWidth:0 }]
    },
    options: {
      responsive:true, maintainAspectRatio:true,
      plugins: { legend:{ display:false } },
      scales: { y:{ grid:{ color:'rgba(255,255,255,0.05)' } }, x:{ grid:{ display:false } } }
    }
  });

  // Crime by Area
  const areasSorted = Object.keys(AREA_DATA).sort((a,b) => AREA_DATA[b].total_crimes - AREA_DATA[a].total_crimes);
  const crimeCounts = areasSorted.map(a => AREA_DATA[a].total_crimes);
  const areaBarColors = areasSorted.map(a => {
    const rl = AREA_DATA[a].risk_level;
    return rl==='High'?'rgba(239,68,68,0.8)':rl==='Medium'?'rgba(245,158,11,0.8)':'rgba(16,185,129,0.8)';
  });

  new Chart(document.getElementById('chartCrimeArea'), {
    type: 'bar',
    data: {
      labels: areasSorted,
      datasets: [{ label:'Total Crimes', data:crimeCounts, backgroundColor:areaBarColors, borderRadius:6, borderWidth:0 }]
    },
    options: {
      responsive:true, maintainAspectRatio:true,
      plugins:{ legend:{ display:false } },
      scales:{ y:{ grid:{ color:'rgba(255,255,255,0.05)' } }, x:{ grid:{ display:false } } }
    }
  });

  // Area Table
  const tbody = document.getElementById('areaTableBody');
  Object.entries(AREA_DATA)
    .sort((a,b) => b[1].danger_score - a[1].danger_score)
    .forEach(([name, data]) => {
      const riskCls = `risk-${data.risk_level.toLowerCase()}`;
      const tr = document.createElement('tr');
      tr.innerHTML = `
        <td><strong>${name}</strong></td>
        <td>${data.total_crimes}</td>
        <td>${data.avg_risk_score}</td>
        <td>
          <div style="display:flex;align-items:center;gap:8px">
            <div style="flex:1;height:6px;background:#1f2d45;border-radius:10px;overflow:hidden">
              <div style="width:${data.safety_score}%;height:100%;background:${getRiskColor(data.risk_level)};border-radius:10px"></div>
            </div>
            ${data.safety_score}
          </div>
        </td>
        <td>${data.avg_lighting}/10</td>
        <td>${data.avg_police_km} km</td>
        <td><span class="risk-pill ${riskCls}">${data.risk_level}</span></td>
      `;
      tbody.appendChild(tr);
    });
}
