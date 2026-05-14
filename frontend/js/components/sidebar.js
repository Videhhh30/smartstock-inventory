import { AppState } from '../state.js';
import { API } from '../api.js';

const NAV = [
  { route: '/dashboard', label: 'Dashboard',   icon: 'layout-dashboard' },
  { route: '/inventory', label: 'Inventory',   icon: 'package' },
  { route: '/orders',    label: 'Orders',      icon: 'shopping-cart',  badge: true },
  { route: '/history',   label: 'History',     icon: 'clock' },
  { route: '/forecasts', label: 'Forecasts',   icon: 'trending-up' },
  { route: '/stress',    label: 'Stress Test', icon: 'zap' },
  { route: '/settings',  label: 'Settings',    icon: 'settings' },
];

export async function renderSidebar() {
  const sidebar = document.getElementById('sidebar');
  if (!sidebar) return;

  let pending = 0;
  try {
    const recs = await API.recommendations();
    pending = AppState.pendingCount(recs);
  } catch {}

  sidebar.innerHTML = `
    <div class="nav-logo">
      <div class="nav-logo-text">Smart<span>Stock</span></div>
    </div>
    <div class="nav-section">
      ${NAV.map(n => `
        <a class="nav-item" data-route="${n.route}" href="#${n.route}" title="${n.label}">
          <i data-lucide="${n.icon}" class="nav-icon" style="width:16px;height:16px;flex-shrink:0"></i>
          <span>${n.label}</span>
          ${n.badge && pending > 0 ? `<span class="nav-badge" id="orders-badge">${pending}</span>` : (n.badge ? `<span class="nav-badge" id="orders-badge" style="display:none">0</span>` : '')}
        </a>
      `).join('')}
    </div>
    <div class="nav-bottom">
      <div class="store-selector">
        <i data-lucide="store" style="width:12px;height:12px;flex-shrink:0"></i>
        <span>Bangalore · HSR Layout</span>
      </div>
      <div class="user-chip">
        <div class="user-avatar">R</div>
        <div style="min-width:0;flex:1">
          <div style="font-size:var(--text-sm);font-weight:600;color:var(--text-primary)">Ramesh</div>
          <div style="font-size:var(--text-xs);color:var(--text-tertiary)">Store Manager</div>
        </div>
        <i data-lucide="chevron-up" style="width:12px;height:12px;color:var(--text-tertiary)"></i>
      </div>
    </div>`;

  window.lucide?.createIcons?.();
  _highlightActive();
}

export function updatePendingBadge(count) {
  const badge = document.getElementById('orders-badge');
  if (!badge) return;
  if (count > 0) {
    badge.textContent = count;
    badge.style.display = '';
  } else {
    badge.style.display = 'none';
  }
}

export function _highlightActive() {
  const path = window.location.hash.slice(1) || '/dashboard';
  document.querySelectorAll('.nav-item').forEach(el => {
    el.classList.toggle('active', el.dataset.route === path);
  });
}

// Listen for route changes to update active state
window.addEventListener('hashchange', _highlightActive);
