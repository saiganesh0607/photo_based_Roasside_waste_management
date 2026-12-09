/**
 * complaint-detail.js — Officer Complaint Detail Page
 * Handles: Leaflet map, confirm modal before form submit
 */

'use strict';

// ── Map ────────────────────────────────────────────────────
function initDetailMap() {
  const mapEl = document.getElementById('detailMap');
  if (!mapEl) return;

  const lat = parseFloat(mapEl.dataset.lat);
  const lng = parseFloat(mapEl.dataset.lng);
  const title = mapEl.dataset.title || 'Complaint Location';

  if (!lat || !lng) {
    mapEl.innerHTML = '<div style="display:flex;align-items:center;justify-content:center;height:100%;color:var(--text-muted);font-size:0.875rem;">No GPS coordinates available for this complaint.</div>';
    return;
  }

  const map = L.map('detailMap').setView([lat, lng], 16);

  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '© <a href="https://openstreetmap.org/copyright">OpenStreetMap</a> contributors',
    maxZoom: 19,
  }).addTo(map);

  // Sky-blue marker
  const blueIcon = L.divIcon({
    className: '',
    html: `<div style="width:16px;height:16px;background:#0ea5e9;border:2px solid #fff;
            border-radius:50%;box-shadow:0 2px 8px rgba(0,0,0,0.3);"></div>`,
    iconSize: [16, 16],
    iconAnchor: [8, 8],
  });

  L.marker([lat, lng], { icon: blueIcon })
    .addTo(map)
    .bindPopup(`<strong>${title}</strong><br>Lat: ${lat.toFixed(4)}, Lng: ${lng.toFixed(4)}`)
    .openPopup();
}

// ── Confirm Modal ──────────────────────────────────────────
function setupConfirmModal() {
  const form    = document.getElementById('updateForm');
  const modal   = document.getElementById('confirmModal');
  const closeBtn  = document.getElementById('modalClose');
  const cancelBtn = document.getElementById('cancelUpdate');
  const confirmBtn = document.getElementById('confirmUpdate');

  if (!form || !modal) return;

  form.addEventListener('submit', (e) => {
    e.preventDefault();

    // Build a meaningful message
    const status = document.getElementById('statusSelect')?.value || '';
    const worker = document.getElementById('workerSelect');
    const workerName = worker?.options[worker.selectedIndex]?.text || '';

    let msg = 'Are you sure you want to save these changes?';
    if (status) msg += ` Status will be set to "${status}".`;
    if (workerName && workerName !== '— Select a worker —') {
      msg += ` Worker: ${workerName.split('—')[0].trim()}.`;
    }

    document.getElementById('confirmMessage').textContent = msg;
    modal.classList.add('open');
    confirmBtn.focus();
  });

  closeBtn?.addEventListener('click', closeModal);
  cancelBtn?.addEventListener('click', closeModal);

  confirmBtn?.addEventListener('click', () => {
    closeModal();
    // Actually submit the form
    form.removeEventListener('submit', form._submitHandler);
    HTMLFormElement.prototype.submit.call(form);
  });

  // Close on overlay click
  modal.addEventListener('click', (e) => {
    if (e.target === modal) closeModal();
  });

  // Keyboard: Escape to close
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && modal.classList.contains('open')) closeModal();
  });

  function closeModal() {
    modal.classList.remove('open');
    document.getElementById('updateBtn')?.focus();
  }
}

// ── Init ───────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  initDetailMap();
  setupConfirmModal();
});
