/**
 * dashboard.js — Officer Complaints Table
 * Handles: search, filter, sort, pagination (client-side)
 */

'use strict';

const PAGE_SIZE = 10;
let currentPage = 1;
let sortCol = 'date';
let sortDir = 'desc';
let filteredRows = [];

// ── Get all rows ───────────────────────────────────────────
function getAllRows() {
  return Array.from(document.querySelectorAll('#tableBody .complaint-row'));
}

// ── Apply filters + search ────────────────────────────────
function applyFilters() {
  const search   = (document.getElementById('searchInput')?.value || '').toLowerCase().trim();
  const status   = (document.getElementById('statusFilter')?.value || '');
  const category = (document.getElementById('categoryFilter')?.value || '');
  const priority = (document.getElementById('priorityFilter')?.value || '');

  const rows = getAllRows();

  filteredRows = rows.filter(row => {
    const id       = (row.dataset.id       || '').toLowerCase();
    const name     = (row.dataset.name     || '').toLowerCase();
    const location = (row.dataset.location || '').toLowerCase();
    const rStatus  = row.dataset.status   || '';
    const rCat     = row.dataset.category || '';
    const rPri     = row.dataset.priority || '';

    const matchSearch = !search || id.includes(search) || name.includes(search) || location.includes(search);
    const matchStatus = !status   || rStatus   === status;
    const matchCat    = !category || rCat      === category;
    const matchPri    = !priority || rPri      === priority;

    return matchSearch && matchStatus && matchCat && matchPri;
  });

  // Sort
  filteredRows = sortRows(filteredRows);

  currentPage = 1;
  renderTable();
}

// ── Sort ───────────────────────────────────────────────────
function sortRows(rows) {
  return [...rows].sort((a, b) => {
    let valA = '', valB = '';

    if (sortCol === 'id')       { valA = a.dataset.id;       valB = b.dataset.id; }
    if (sortCol === 'category') { valA = a.dataset.category; valB = b.dataset.category; }
    if (sortCol === 'status')   { valA = a.dataset.status;   valB = b.dataset.status; }
    if (sortCol === 'priority') {
      const order = { High: 0, Medium: 1, Low: 2 };
      valA = order[a.dataset.priority] ?? 99;
      valB = order[b.dataset.priority] ?? 99;
      return sortDir === 'asc' ? valA - valB : valB - valA;
    }
    if (sortCol === 'date') {
      // Extract date from 4th td
      const tds = a.querySelectorAll('td');
      valA = tds[3]?.textContent.trim() || '';
      const tdsB = b.querySelectorAll('td');
      valB = tdsB[3]?.textContent.trim() || '';
    }

    const cmp = String(valA).localeCompare(String(valB));
    return sortDir === 'asc' ? cmp : -cmp;
  });
}

// ── Render current page ───────────────────────────────────
function renderTable() {
  const tbody    = document.getElementById('tableBody');
  const noResults = document.getElementById('noResults');

  // Hide all
  getAllRows().forEach(r => { r.style.display = 'none'; });

  if (filteredRows.length === 0) {
    noResults.style.display = 'block';
    document.getElementById('paginationInfo').textContent = 'No results';
    document.getElementById('paginationBtns').innerHTML = '';
    return;
  }

  noResults.style.display = 'none';

  const start = (currentPage - 1) * PAGE_SIZE;
  const end   = start + PAGE_SIZE;
  const page  = filteredRows.slice(start, end);

  page.forEach(r => { r.style.display = ''; });

  // Pagination info
  const total = filteredRows.length;
  document.getElementById('paginationInfo').textContent =
    `Showing ${start + 1}–${Math.min(end, total)} of ${total} complaints`;

  // Pagination buttons
  const totalPages = Math.ceil(total / PAGE_SIZE);
  const btnsEl = document.getElementById('paginationBtns');
  btnsEl.innerHTML = '';

  if (totalPages <= 1) return;

  // Prev
  const prev = document.createElement('button');
  prev.textContent = '←';
  prev.disabled = currentPage === 1;
  prev.setAttribute('aria-label', 'Previous page');
  prev.addEventListener('click', () => { currentPage--; renderTable(); });
  btnsEl.appendChild(prev);

  // Page numbers (show up to 5)
  const range = pageRange(currentPage, totalPages);
  range.forEach(p => {
    if (p === '...') {
      const span = document.createElement('span');
      span.textContent = '…';
      span.style.padding = '0.3rem 0.4rem';
      span.style.color = 'var(--text-muted)';
      btnsEl.appendChild(span);
    } else {
      const btn = document.createElement('button');
      btn.textContent = p;
      if (p === currentPage) btn.classList.add('active');
      btn.setAttribute('aria-label', `Page ${p}`);
      btn.addEventListener('click', () => { currentPage = p; renderTable(); });
      btnsEl.appendChild(btn);
    }
  });

  // Next
  const next = document.createElement('button');
  next.textContent = '→';
  next.disabled = currentPage === totalPages;
  next.setAttribute('aria-label', 'Next page');
  next.addEventListener('click', () => { currentPage++; renderTable(); });
  btnsEl.appendChild(next);
}

function pageRange(current, total) {
  if (total <= 7) return Array.from({length: total}, (_, i) => i + 1);
  if (current <= 4) return [1, 2, 3, 4, 5, '...', total];
  if (current >= total - 3) return [1, '...', total-4, total-3, total-2, total-1, total];
  return [1, '...', current-1, current, current+1, '...', total];
}

// ── Sort headers ──────────────────────────────────────────
function setupSort() {
  document.querySelectorAll('.sortable').forEach(th => {
    th.addEventListener('click', () => {
      const col = th.dataset.col;
      if (sortCol === col) {
        sortDir = sortDir === 'asc' ? 'desc' : 'asc';
      } else {
        sortCol = col;
        sortDir = 'asc';
      }
      filteredRows = sortRows(filteredRows);
      renderTable();

      // Update aria-sort
      document.querySelectorAll('.sortable').forEach(h => h.removeAttribute('aria-sort'));
      th.setAttribute('aria-sort', sortDir === 'asc' ? 'ascending' : 'descending');
    });

    th.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); th.click(); }
    });
  });
}

// ── Clear filters ──────────────────────────────────────────
function clearFilters() {
  document.getElementById('searchInput').value  = '';
  document.getElementById('statusFilter').value   = '';
  document.getElementById('categoryFilter').value = '';
  document.getElementById('priorityFilter').value = '';
  applyFilters();
}

// ── Init ──────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  // Initial render (all rows visible)
  filteredRows = sortRows(getAllRows());
  renderTable();
  setupSort();

  // Search
  const searchInput = document.getElementById('searchInput');
  if (searchInput) {
    searchInput.addEventListener('input', debounce(applyFilters, 250));
  }

  // Filters
  ['statusFilter','categoryFilter','priorityFilter'].forEach(id => {
    document.getElementById(id)?.addEventListener('change', applyFilters);
  });

  // Clear buttons
  document.getElementById('clearFilters')?.addEventListener('click', clearFilters);
  document.getElementById('clearFilters2')?.addEventListener('click', clearFilters);
});
