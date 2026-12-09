/**
 * main.js — Shared JS utilities
 * Roadside Waste Management System (RoadSafe)
 */

'use strict';

// ── Toast Notifications ────────────────────────────────────
function showToast(message, type = 'info', duration = 4000) {
  const container = document.getElementById('toastContainer');
  if (!container) return;

  const toast = document.createElement('div');
  toast.className = `toast toast-${type}`;
  toast.textContent = message;
  toast.setAttribute('role', 'status');
  container.appendChild(toast);

  setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transition = 'opacity 0.3s';
    setTimeout(() => toast.remove(), 350);
  }, duration);
}

// ── Status Badge Class Helper ──────────────────────────────
function getStatusClass(status) {
  const map = {
    'Reported':    'badge-reported',
    'Verified':    'badge-verified',
    'Assigned':    'badge-assigned',
    'In Progress': 'badge-inprogress',
    'Cleaned':     'badge-cleaned',
    'Closed':      'badge-closed',
  };
  return map[status] || 'badge-reported';
}

// ── Format Date ────────────────────────────────────────────
function formatDate(dateStr) {
  if (!dateStr) return '—';
  try {
    const d = new Date(dateStr.replace(' ', 'T'));
    return d.toLocaleDateString('en-IN', {
      day: '2-digit', month: 'short', year: 'numeric'
    });
  } catch {
    return dateStr.slice(0, 10);
  }
}

// ── Debounce ───────────────────────────────────────────────
function debounce(fn, delay = 250) {
  let timer;
  return (...args) => {
    clearTimeout(timer);
    timer = setTimeout(() => fn(...args), delay);
  };
}
