const metersPerMile = 1609.344;

const state = {
  routes: [],
  selectedRouteId: null,
  query: null,
  warnings: [],
};

const form = document.querySelector("#routeForm");
const statusEl = document.querySelector("#apiStatus");
const messageArea = document.querySelector("#messageArea");
const mapCanvas = document.querySelector("#mapCanvas");
const resultsList = document.querySelector("#resultsList");
const resultsMeta = document.querySelector("#resultsMeta");
const detailTitle = document.querySelector("#detailTitle");
const detailBody = document.querySelector("#detailBody");
const mapTitle = document.querySelector("#mapTitle");
const mapSubtitle = document.querySelector("#mapSubtitle");

function miles(meters) {
  if (meters === null || meters === undefined) return "unknown";
  return `${(meters / metersPerMile).toFixed(1)} mi`;
}

function meters(value) {
  return Math.round(Number(value || 0) * metersPerMile);
}

function selectedRouteType() {
  return new FormData(form).get("routeType") || "any";
}

function payloadFromForm() {
  const data = new FormData(form);
  const target = Number(data.get("targetTotalMiles") || 0);
  return {
    addressText: String(data.get("addressText") || "").trim(),
    searchRadiusMeters: meters(data.get("searchRadiusMiles")),
    routeType: selectedRouteType(),
    minOneWayDistanceMeters: meters(data.get("minOneWayMiles")),
    targetTotalDistanceMeters: target > 0 ? meters(target) : null,
    greenwayPreference: data.get("greenwayPreference"),
    avoidMajorRoads: Boolean(data.get("avoidMajorRoads")),
    elevationPreference: data.get("elevationPreference"),
    resultLimit: 10,
  };
}

async function searchRoutes(event) {
  event?.preventDefault();
  setStatus("Searching");
  showMessage("Finding nearby runnable segments, generating candidates, and scoring routes.", "notice");
  try {
    const response = await fetch("/api/routes/search", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payloadFromForm()),
    });
    const body = await response.json();
    if (!response.ok) throw body.error || { message: "Search failed.", code: "UNKNOWN_ERROR" };
    state.routes = body.routes || [];
    state.query = body.query;
    state.warnings = body.warnings || [];
    state.selectedRouteId = state.routes[0]?.id || null;
    renderAll();
    setStatus("Ready");
  } catch (error) {
    state.routes = [];
    state.selectedRouteId = null;
    renderAll();
    showError(error);
    setStatus("Needs adjustment");
  }
}

function showMessage(text, className = "notice") {
  messageArea.innerHTML = `<div class="${className}">${escapeHtml(text)}</div>`;
}

function showError(error) {
  const suggestions = Array.isArray(error.suggestions) ? error.suggestions : [];
  const buttons = suggestions.length
    ? `<div class="relaxations">${suggestions.map((suggestion) => `<button type="button" data-relax="${escapeHtml(suggestion)}">${escapeHtml(suggestion)}</button>`).join("")}</div>`
    : "";
  messageArea.innerHTML = `<div class="notice error"><strong>${escapeHtml(error.code || "ERROR")}</strong><br>${escapeHtml(error.message || "Search failed.")}${buttons}</div>`;
}

function setStatus(text) {
  statusEl.textContent = text;
}

function renderAll() {
  renderMessages();
  renderResults();
  renderDetail();
  renderMap();
}

function renderMessages() {
  if (state.warnings.length) {
    messageArea.innerHTML = state.warnings.map((warning) => `<div class="notice warning">${escapeHtml(warning)}</div>`).join("");
  } else if (state.routes.length) {
    messageArea.innerHTML = `<div class="notice">Found ${state.routes.length} ranked route${state.routes.length === 1 ? "" : "s"}.</div>`;
  }
}

function renderResults() {
  if (!state.routes.length) {
    resultsMeta.textContent = "No routes to show.";
    resultsList.innerHTML = `<div class="notice">Submit a search to see ranked route cards.</div>`;
    return;
  }
  resultsMeta.textContent = `${state.routes.length} result${state.routes.length === 1 ? "" : "s"} near ${state.query?.addressText || "the searched location"}.`;
  resultsList.innerHTML = state.routes.map((route) => {
    const selected = route.id === state.selectedRouteId ? "selected" : "";
    return `
      <button class="route-card ${selected}" type="button" data-route-id="${route.id}">
        <div class="score-row">
          <span class="score">${route.score}</span>
          <span class="chip">${route.type.replaceAll("_", " ")}</span>
          <span class="chip">${miles(route.oneWayDistanceMeters)} one-way</span>
          <span class="chip">${miles(route.totalDistanceMeters)} total</span>
        </div>
        <h3>${escapeHtml(route.name)}</h3>
        <div class="metric-grid">
          <span class="chip">${route.greenwayPercent}% greenway</span>
          <span class="chip">${route.trailPathPercent}% path/trail</span>
          <span class="chip">${route.majorRoadPercent}% major road</span>
          <span class="chip">${route.elevationGainMeters ?? "?"} m gain</span>
        </div>
        <p class="muted">${escapeHtml((route.explanation || []).slice(0, 2).join(" "))}</p>
      </button>
    `;
  }).join("");
}

function renderDetail() {
  const route = selectedRoute();
  if (!route) {
    detailTitle.textContent = "Route details";
    detailBody.innerHTML = "Select a route to inspect distance, quality, warnings, and score breakdown.";
    return;
  }
  detailTitle.textContent = route.name;
  const breakdown = route.scoreBreakdown || {};
  const bars = [
    ["Distance", breakdown.distanceFitScore],
    ["No cutback", breakdown.noCutbackScore],
    ["Greenway/path", breakdown.greenwayTrailScore],
    ["Road safety", breakdown.roadSafetyProxyScore],
    ["Simplicity", breakdown.simplicityScore],
    ["Elevation", breakdown.elevationScore],
    ["Start proximity", breakdown.startProximityScore],
  ];
  detailBody.innerHTML = `
    <div class="chip-row">
      <span class="score">${route.score} score</span>
      <span class="chip">${miles(route.oneWayDistanceMeters)} one-way</span>
      <span class="chip">${miles(route.totalDistanceMeters)} total</span>
      <span class="chip">${route.estimatedCrossings ?? "?"} crossings</span>
    </div>
    <div class="detail-section">
      ${(route.explanation || []).map((item) => `<p>${escapeHtml(item)}</p>`).join("")}
    </div>
    <div class="detail-section score-bars">
      ${bars.map(([label, value]) => scoreBar(label, value)).join("")}
    </div>
    <div class="detail-section">
      ${(route.warnings || []).length ? route.warnings.map((warning) => `<p class="muted">${escapeHtml(warning)}</p>`).join("") : `<p class="muted">No route-specific warnings.</p>`}
    </div>
  `;
}

function scoreBar(label, value = 0) {
  const bounded = Math.max(0, Math.min(100, Number(value || 0)));
  return `
    <div class="bar">
      <span>${escapeHtml(label)}</span>
      <span class="bar-track"><span class="bar-fill" style="width:${bounded}%"></span></span>
      <span>${Math.round(bounded)}</span>
    </div>
  `;
}

function renderMap() {
  const routes = state.routes;
  if (!routes.length) {
    mapTitle.textContent = "Map inspection";
    mapSubtitle.textContent = "Search results will appear here.";
    mapCanvas.innerHTML = `<svg viewBox="0 0 800 520" aria-hidden="true"><text x="400" y="260" text-anchor="middle" fill="#657077">No route selected</text></svg>`;
    return;
  }
  const selected = selectedRoute() || routes[0];
  mapTitle.textContent = selected.name;
  mapSubtitle.textContent = `${miles(selected.totalDistanceMeters)} total from ${state.query?.addressText || "searched location"}.`;

  const allCoords = routes.flatMap((route) => route.geometry.coordinates);
  if (state.query) allCoords.push([state.query.longitude, state.query.latitude]);
  const bounds = computeBounds(allCoords);
  const paths = routes.map((route, index) => {
    const points = route.geometry.coordinates.map((coord) => project(coord, bounds));
    const d = points.map((point, pointIndex) => `${pointIndex === 0 ? "M" : "L"} ${point.x.toFixed(1)} ${point.y.toFixed(1)}`).join(" ");
    const isSelected = route.id === selected.id;
    const color = isSelected ? "#147d8f" : index % 2 ? "#26734d" : "#315f9f";
    const width = isSelected ? 6 : 3;
    return `<path d="${d}" fill="none" stroke="${color}" stroke-width="${width}" stroke-linecap="round" stroke-linejoin="round" opacity="${isSelected ? "1" : "0.42"}" data-route-id="${route.id}" />`;
  }).join("");
  const selectedPoints = selected.geometry.coordinates.map((coord) => project(coord, bounds));
  const start = selectedPoints[0];
  const end = selectedPoints[selectedPoints.length - 1];
  const query = state.query ? project([state.query.longitude, state.query.latitude], bounds) : null;
  mapCanvas.innerHTML = `
    <svg viewBox="0 0 800 520" aria-hidden="true">
      <rect x="0" y="0" width="800" height="520" fill="transparent"></rect>
      ${paths}
      ${query ? `<circle cx="${query.x}" cy="${query.y}" r="7" fill="#1f2a2e"></circle>` : ""}
      <circle cx="${start.x}" cy="${start.y}" r="8" fill="#26734d" stroke="#fff" stroke-width="3"></circle>
      <circle cx="${end.x}" cy="${end.y}" r="8" fill="#b86126" stroke="#fff" stroke-width="3"></circle>
      <text x="${start.x + 10}" y="${start.y - 10}" fill="#1f2a2e" font-size="13" font-weight="700">Start</text>
      <text x="${end.x + 10}" y="${end.y + 18}" fill="#1f2a2e" font-size="13" font-weight="700">End</text>
    </svg>
  `;
}

function selectedRoute() {
  return state.routes.find((route) => route.id === state.selectedRouteId) || null;
}

function computeBounds(coords) {
  const lngs = coords.map((coord) => coord[0]);
  const lats = coords.map((coord) => coord[1]);
  const minLng = Math.min(...lngs);
  const maxLng = Math.max(...lngs);
  const minLat = Math.min(...lats);
  const maxLat = Math.max(...lats);
  return {
    minLng,
    maxLng: maxLng === minLng ? maxLng + 0.001 : maxLng,
    minLat,
    maxLat: maxLat === minLat ? maxLat + 0.001 : maxLat,
  };
}

function project(coord, bounds) {
  const padding = 42;
  const width = 800 - padding * 2;
  const height = 520 - padding * 2;
  const x = padding + ((coord[0] - bounds.minLng) / (bounds.maxLng - bounds.minLng)) * width;
  const y = padding + (1 - (coord[1] - bounds.minLat) / (bounds.maxLat - bounds.minLat)) * height;
  return { x, y };
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

resultsList.addEventListener("click", (event) => {
  const card = event.target.closest("[data-route-id]");
  if (!card) return;
  state.selectedRouteId = card.dataset.routeId;
  renderAll();
});

mapCanvas.addEventListener("click", (event) => {
  const path = event.target.closest("[data-route-id]");
  if (!path) return;
  state.selectedRouteId = path.dataset.routeId;
  renderAll();
});

messageArea.addEventListener("click", (event) => {
  const button = event.target.closest("[data-relax]");
  if (!button) return;
  const action = button.dataset.relax.toLowerCase();
  if (action.includes("reduce")) {
    document.querySelector("#minOneWayMiles").value = Math.max(0.5, Number(document.querySelector("#minOneWayMiles").value) - 0.3).toFixed(1);
  } else if (action.includes("expand")) {
    document.querySelector("#searchRadiusMiles").value = "5";
  } else if (action.includes("greenways")) {
    document.querySelector("#greenwayPreference").value = "prefer";
  } else if (action.includes("out-and-back")) {
    document.querySelector('input[name="routeType"][value="any"]').checked = true;
  }
  searchRoutes();
});

document.querySelector("#fitMapButton").addEventListener("click", renderMap);
form.addEventListener("submit", searchRoutes);
renderAll();
