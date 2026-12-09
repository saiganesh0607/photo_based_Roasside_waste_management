/**
 * report.js — Citizen Report Form
 * Responsibilities:
 *   - GPS capture via Geolocation API
 *   - Leaflet map display
 *   - Image upload preview
 *   - Form validation
 *   - API submission to /api/submit_complaint
 */

'use strict';

// ── Map Setup ──────────────────────────────────────────────
let reportMap = null;
let reportMarker = null;

function initReportMap(lat, lng) {
  if (!reportMap) {
    const defaultLat = lat || 17.3850;
    const defaultLng = lng || 78.4867;

    reportMap = L.map('reportMap').setView([defaultLat, defaultLng], lat ? 16 : 13);

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '© <a href="https://openstreetmap.org/copyright">OpenStreetMap</a> contributors',
      maxZoom: 19,
    }).addTo(reportMap);
  }

  if (lat && lng) {
    const blueIcon = L.divIcon({
      className: '',
      html: '<div style="width:14px;height:14px;background:#0ea5e9;border:2px solid #fff;border-radius:50%;box-shadow:0 2px 6px rgba(0,0,0,0.3);"></div>',
      iconSize: [14, 14],
      iconAnchor: [7, 7],
    });

    if (reportMarker) {
      reportMarker.setLatLng([lat, lng]);
    } else {
      reportMarker = L.marker([lat, lng], { icon: blueIcon })
        .addTo(reportMap)
        .bindPopup('Your reported location')
        .openPopup();
    }
    reportMap.setView([lat, lng], 16);
  }
}

// ── GPS Capture ────────────────────────────────────────────
function captureGPS() {
  const btn        = document.getElementById('captureGpsBtn');
  const display    = document.getElementById('coordsDisplay');
  const latInput   = document.getElementById('latInput');
  const lngInput   = document.getElementById('lngInput');
  const errEl      = document.getElementById('errLocation');

  if (!navigator.geolocation) {
    showFieldError(errEl, 'Geolocation is not supported by your browser.');
    return;
  }

  btn.disabled = true;
  btn.textContent = '📡 Locating...';
  display.textContent = 'Detecting location...';
  display.className = 'coords-display';

  navigator.geolocation.getCurrentPosition(
    (pos) => {
      const lat = pos.coords.latitude.toFixed(6);
      const lng = pos.coords.longitude.toFixed(6);

      latInput.value = lat;
      lngInput.value = lng;

      display.textContent = `Lat: ${lat}, Lng: ${lng}`;
      display.className = 'coords-display captured';

      clearFieldError(errEl);
      initReportMap(parseFloat(lat), parseFloat(lng));

      btn.textContent = '✓ Location Captured';
      btn.disabled = false;
    },
    (err) => {
      btn.disabled = false;
      btn.textContent = '📍 Capture Current Location';
      display.textContent = 'Location not captured yet';
      display.className = 'coords-display';

      let msg = 'Unable to detect your location.';
      if (err.code === 1) msg = 'Location access denied. Please enable location permission in your browser and try again.';
      else if (err.code === 2) msg = 'Location could not be detected. Try moving to an open area.';
      else if (err.code === 3) msg = 'Location detection timed out. Please try again.';

      showFieldError(errEl, msg);
    },
    { enableHighAccuracy: true, timeout: 15000, maximumAge: 0 }
  );
}

// ── Field Error Helpers ────────────────────────────────────
function showFieldError(el, msg) {
  if (!el) return;
  el.textContent = msg;
  el.classList.add('visible');
  const input = el.previousElementSibling || el.closest('.form-group')?.querySelector('.form-control');
  if (input) input.classList.add('is-invalid');
}

function clearFieldError(el) {
  if (!el) return;
  el.textContent = '';
  el.classList.remove('visible');
  const input = el.previousElementSibling || el.closest('.form-group')?.querySelector('.form-control');
  if (input) input.classList.remove('is-invalid');
}

function clearAllErrors() {
  document.querySelectorAll('.form-error').forEach(el => {
    el.textContent = '';
    el.classList.remove('visible');
  });
  document.querySelectorAll('.form-control.is-invalid').forEach(el => {
    el.classList.remove('is-invalid');
  });
}

// ── Image Preview ──────────────────────────────────────────
function setupImageUpload() {
  const input    = document.getElementById('imageInput');
  const area     = document.getElementById('uploadArea');
  const preview  = document.getElementById('filePreview');
  const previewImg = document.getElementById('previewImg');
  const removeBtn  = document.getElementById('removeImg');
  const errEl    = document.getElementById('errImage');

  if (!input) return;

  function handleFile(file) {
    if (!file) return;

    // Validate type
    const allowedTypes = ['image/jpeg', 'image/png', 'image/webp'];
    if (!allowedTypes.includes(file.type)) {
      showFieldError(errEl, 'Only JPG, PNG, or WEBP images are allowed.');
      input.value = '';
      return;
    }

    // Validate size (5MB)
    if (file.size > 5 * 1024 * 1024) {
      showFieldError(errEl, 'Image must be smaller than 5 MB.');
      input.value = '';
      return;
    }

    clearFieldError(errEl);
    const reader = new FileReader();
    reader.onload = (e) => {
      previewImg.src = e.target.result;
      preview.style.display = 'block';
    };
    reader.readAsDataURL(file);
  }

  input.addEventListener('change', () => handleFile(input.files[0]));

  // Drag and drop
  area.addEventListener('dragover', (e) => { e.preventDefault(); area.classList.add('dragover'); });
  area.addEventListener('dragleave', () => area.classList.remove('dragover'));
  area.addEventListener('drop', (e) => {
    e.preventDefault();
    area.classList.remove('dragover');
    const file = e.dataTransfer.files[0];
    if (file) {
      const dt = new DataTransfer();
      dt.items.add(file);
      input.files = dt.files;
      handleFile(file);
    }
  });

  // Keyboard accessibility for upload area
  area.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); input.click(); }
  });

  removeBtn?.addEventListener('click', () => {
    input.value = '';
    previewImg.src = '';
    preview.style.display = 'none';
    clearFieldError(errEl);
  });
}

// ── Form Validation ────────────────────────────────────────
function validateForm() {
  let valid = true;

  // Name
  const name = document.getElementById('citizenName');
  const errName = document.getElementById('errName');
  if (!name.value.trim()) {
    showFieldError(errName, 'Please enter your full name.');
    valid = false;
  } else { clearFieldError(errName); }

  // Mobile
  const mobile = document.getElementById('citizenMobile');
  const errMobile = document.getElementById('errMobile');
  if (!mobile.value.trim() || !/^\d{10}$/.test(mobile.value.trim())) {
    showFieldError(errMobile, 'Please enter a valid 10-digit mobile number.');
    valid = false;
  } else { clearFieldError(errMobile); }

  // Category
  const category = document.getElementById('wasteCategory');
  const errCat = document.getElementById('errCategory');
  if (!category.value) {
    showFieldError(errCat, 'Please select an issue category.');
    valid = false;
  } else { clearFieldError(errCat); }

  // GPS
  const lat = document.getElementById('latInput').value;
  const lng = document.getElementById('lngInput').value;
  const errLoc = document.getElementById('errLocation');
  if (!lat || !lng) {
    showFieldError(errLoc, 'Please capture your GPS location before submitting.');
    valid = false;
  } else { clearFieldError(errLoc); }

  return valid;
}

// ── Form Submission ────────────────────────────────────────
async function submitComplaint(e) {
  e.preventDefault();
  clearAllErrors();

  if (!validateForm()) {
    // Scroll to first error
    const firstErr = document.querySelector('.form-error.visible');
    if (firstErr) firstErr.scrollIntoView({ behavior: 'smooth', block: 'center' });
    return;
  }

  const btn = document.getElementById('submitBtn');
  const errBox = document.getElementById('submitError');

  btn.disabled = true;
  btn.textContent = 'Submitting...';
  errBox.style.display = 'none';

  const form = document.getElementById('reportForm');
  const formData = new FormData(form);

  // Add location note if filled
  const locationNote = document.getElementById('locationNote')?.value.trim();
  if (locationNote) {
    formData.set('location_text', locationNote);
  }

  try {
    const response = await fetch('/api/submit_complaint', {
      method: 'POST',
      body: formData,
    });

    const data = await response.json();

    if (response.ok && data.success) {
      // Show success screen
      document.getElementById('reportFormWrap').style.display = 'none';
      const success = document.getElementById('successScreen');
      success.classList.add('visible');
      document.getElementById('complaintRef').textContent = data.complaint_id;
      success.scrollIntoView({ behavior: 'smooth' });
    } else {
      // Show validation errors from server
      if (data.errors) {
        Object.entries(data.errors).forEach(([field, msg]) => {
          const errMap = {
            citizen_name:   'errName',
            citizen_mobile: 'errMobile',
            category:       'errCategory',
            location:       'errLocation',
            image:          'errImage',
          };
          const errId = errMap[field];
          if (errId) showFieldError(document.getElementById(errId), msg);
        });
      } else {
        errBox.textContent = data.message || 'Unable to submit the complaint. Please try again.';
        errBox.style.display = 'flex';
      }
      btn.disabled = false;
      btn.textContent = 'Submit Complaint';
    }
  } catch (err) {
    errBox.textContent = 'A network error occurred. Please check your connection and try again.';
    errBox.style.display = 'flex';
    btn.disabled = false;
    btn.textContent = 'Submit Complaint';
  }
}

// ── Init ───────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  // Init map with default view
  initReportMap(null, null);

  // GPS button
  document.getElementById('captureGpsBtn')?.addEventListener('click', captureGPS);

  // Image upload
  setupImageUpload();

  // Form submit
  document.getElementById('reportForm')?.addEventListener('submit', submitComplaint);

  // Reset form button
  document.getElementById('resetBtn')?.addEventListener('click', () => {
    clearAllErrors();
    const display = document.getElementById('coordsDisplay');
    if (display) { display.textContent = 'Location not captured yet'; display.className = 'coords-display'; }
    document.getElementById('latInput').value = '';
    document.getElementById('lngInput').value = '';
    document.getElementById('filePreview').style.display = 'none';
    if (reportMarker) { reportMarker.remove(); reportMarker = null; }
  });

  // Submit Another button
  document.getElementById('submitAnotherBtn')?.addEventListener('click', () => {
    document.getElementById('successScreen').classList.remove('visible');
    document.getElementById('reportFormWrap').style.display = 'block';
    document.getElementById('reportForm').reset();
    clearAllErrors();
    const display = document.getElementById('coordsDisplay');
    if (display) { display.textContent = 'Location not captured yet'; display.className = 'coords-display'; }
    document.getElementById('latInput').value = '';
    document.getElementById('lngInput').value = '';
    document.getElementById('filePreview').style.display = 'none';
    if (reportMarker) { reportMarker.remove(); reportMarker = null; }
  });
});
