const LABELS = {
  '/dashboard': 'Dashboard',
  '/inventory': 'Inventory',
  '/orders':    'Orders',
  '/history':   'Order History',
  '/forecasts': 'Forecasts',
  '/stress':    'Stress Test',
  '/settings':  'Settings',
};

export function renderHeader(path) {
  const header = document.getElementById('top-header');
  if (!header) return;
  const label = LABELS[path] || 'SmartStock';
  const now = new Date();
  const date = now.toLocaleDateString('en-IN', {
    weekday: 'short', day: 'numeric', month: 'short', year: 'numeric',
  });

  header.innerHTML = `
    <button class="header-btn hamburger" id="sidebar-toggle" aria-label="Toggle menu">
      <i data-lucide="menu" style="width:16px;height:16px"></i>
    </button>
    <div style="flex:1;min-width:0">
      <div class="header-title">${label}</div>
    </div>
    <div class="date-display" style="display:flex;align-items:center;gap:4px">
      <i data-lucide="calendar" style="width:12px;height:12px;opacity:.5"></i>
      ${date}
    </div>
    <div class="sync-pill">
      <span class="dot"></span>
      Live
    </div>
    <button class="header-btn" id="notif-btn" aria-label="Notifications" style="position:relative">
      <i data-lucide="bell" style="width:15px;height:15px"></i>
      <span class="notification-dot"></span>
    </button>
    <button class="header-btn" id="cmd-btn" aria-label="Command palette" title="⌘K">
      <i data-lucide="search" style="width:15px;height:15px"></i>
    </button>`;

  window.lucide?.createIcons?.();

  document.getElementById('sidebar-toggle')?.addEventListener('click', () => {
    document.getElementById('sidebar').classList.toggle('open');
  });

  document.getElementById('cmd-btn')?.addEventListener('click', _openCmd);
}

function _openCmd() {
  const ov = document.getElementById('cmd-overlay');
  if (!ov) return;
  ov.classList.add('open');
  ov.querySelector?.('.cmd-input')?.focus();
}
