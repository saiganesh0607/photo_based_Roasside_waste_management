/**
 * track.js — Track Complaint Page
 * Fetches complaint data by ID and displays status timeline + map.
 */

'use strict';

const STATUS_ORDER = ['Reported', 'Verified', 'Assigned', 'In Progress', 'Cleaned', 'Closed'];
let trackMap = null;

function initTrackMap(lat, lng, complaintId) {
  if (!trackMap) {
    trackMap = L.map('trackMap').setView([lat, lng], 16);
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '© <a href="https://openstreetmap.org/copyright">OpenStreetMap</a> contributors',
      maxZoom: 19,
    }).addTo(trackMap);
  } else {
    trackMap.setView([lat, lng], 16);
  }

  // Remove old markers
  trackMap.eachLayer(layer => {
    if (layer instanceof L.Marker) trackMap.removeLayer(layer);
  });

  const greenIcon = L.divIcon({
    className: '',
    html: `<div style="width:14px;height:14px;background:#16a34a;border:2px solid #fff;
            border-radius:50%;box-shadow:0 2px 6px rgba(0,0,0,0.3);"></div>`,
    iconSize: [14, 14],
    iconAnchor: [7, 7],
  });

  L.marker([lat, lng], { icon: greenIcon })
    .addTo(trackMap)
    .bindPopup(`<strong>${complaintId}</strong><br>Reported waste location`)
    .openPopup();
}

function buildTimeline(currentStatus) {
  const container = document.getElementById('statusTimeline');
  if (!container) return;

  const currentIdx = STATUS_ORDER.indexOf(currentStatus);
  container.innerHTML = '';

  STATUS_ORDER.forEach((s, i) => {
    const item = document.createElement('div');
    item.className = 'timeline-item';

    if (i < currentIdx) item.classList.add('done');
    else if (i === currentIdx) item.classList.add('active');

    item.innerHTML = `
      <div class="timeline-dot" aria-hidden="true"></div>
      <div class="timeline-label">${s}</div>
      ${i === currentIdx ? '<div class="timeline-time">Current status</div>' : ''}
      ${i < currentIdx ? '<div class="timeline-time" style="color:var(--green-dark);">Completed</div>' : ''}
    `;
    container.appendChild(item);
  });
}

function displayComplaint(c) {
  // Show result panel
  document.getElementById('complaintResult').style.display = 'block';
  document.getElementById('trackNotFound').style.display = 'none';

  // Fill fields
  document.getElementById('displayComplaintId').textContent = c.complaint_id;

  const badge = document.getElementById('displayStatusBadge');
  badge.textContent = c.status;
  badge.className = 'badge ' + getStatusClass(c.status);

  document.getElementById('displayCategory').textContent = c.category || '—';
  document.getElementById('displayDate').textContent = c.created_at ? c.created_at.slice(0, 16) : '—';
  document.getElementById('displayLocation').textContent = c.location_text || '—';
  document.getElementById('displayWorker').textContent = c.assigned_worker || 'Not yet assigned';

  const descBlock = document.getElementById('descBlock');
  if (c.description) {
    document.getElementById('displayDescription').textContent = c.description;
    descBlock.style.display = 'block';
  } else {
    descBlock.style.display = 'none';
  }

  // Map
  if (c.latitude && c.longitude) {
    initTrackMap(c.latitude, c.longitude, c.complaint_id);
    // Invalidate map size after it becomes visible
    setTimeout(() => { if (trackMap) trackMap.invalidateSize(); }, 200);
  }

  // Timeline
  buildTimeline(c.status);
}

async function trackComplaint(e) {
  e.preventDefault();

  const input  = document.getElementById('trackId');
  const errEl  = document.getElementById('trackError');
  const loader = document.getElementById('trackLoading');
  const result = document.getElementById('complaintResult');
  const notFound = document.getElementById('trackNotFound');

  const id = input.value.trim().toUpperCase();

  // Clear previous state
  errEl.textContent = '';
  errEl.classList.remove('visible');
  result.style.display = 'none';
  notFound.style.display = 'none';

  if (!id) {
    errEl.textContent = 'Please enter a complaint reference ID.';
    errEl.classList.add('visible');
    input.focus();
    return;
  }

  if (!/^RWM-\d{4}-\d{5}$/.test(id)) {
    errEl.textContent = 'Invalid format. Reference IDs look like RWM-2026-00001.';
    errEl.classList.add('visible');
    input.focus();
    return;
  }

  loader.style.display = 'block';
  document.getElementById('trackBtn').disabled = true;

  try {
    const resp = await fetch(`/api/complaint/${encodeURIComponent(id)}`);
    const data = await resp.json();

    loader.style.display = 'none';
    document.getElementById('trackBtn').disabled = false;

    if (resp.ok && data.success) {
      displayComplaint(data.complaint);
    } else {
      notFound.style.display = 'block';
    }
  } catch {
    loader.style.display = 'none';
    document.getElementById('trackBtn').disabled = false;
    errEl.textContent = 'Network error. Please check your connection and try again.';
    errEl.classList.add('visible');
  }
}

document.addEventListener('DOMContentLoaded', () => {
  document.getElementById('trackForm')?.addEventListener('submit', trackComplaint);

  document.getElementById('trackAnotherBtn')?.addEventListener('click', () => {
    document.getElementById('complaintResult').style.display = 'none';
    document.getElementById('trackId').value = '';
    document.getElementById('trackId').focus();
    if (trackMap) { trackMap.remove(); trackMap = null; }
  });

  // Auto-fill from URL param e.g. /track?id=RWM-2026-00001
  const params = new URLSearchParams(window.location.search);
  const idParam = params.get('id');
  if (idParam) {
    document.getElementById('trackId').value = idParam;
    document.getElementById('trackForm').dispatchEvent(new Event('submit'));
  }
});
