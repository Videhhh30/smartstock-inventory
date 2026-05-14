const routes = {
  '/dashboard': () => import('./screens/dashboard.js'),
  '/inventory':  () => import('./screens/inventory.js'),
  '/orders':     () => import('./screens/orders.js'),
  '/history':    () => import('./screens/history.js'),
  '/forecasts':  () => import('./screens/forecasts.js'),
  '/stress':     () => import('./screens/stress.js'),
  '/settings':   () => import('./screens/settings.js'),
};

let _current = null;
const _listeners = [];

export function navigate(path) {
  window.location.hash = path;
}

export function onRouteChange(fn) {
  _listeners.push(fn);
}

export function initRouter() {
  window.addEventListener('hashchange', _handleRoute);
  _handleRoute();
}

async function _handleRoute() {
  const path = window.location.hash.slice(1) || '/dashboard';
  if (path === _current) return;
  _current = path;

  const container = document.getElementById('screen-content');
  if (!container) return;

  container.innerHTML = `
    <div style="padding:0">
      <div class="skeleton" style="height:28px;width:200px;margin-bottom:20px;border-radius:6px"></div>
      <div class="grid grid-cols-4 gap-4" style="margin-bottom:24px">
        ${Array(4).fill('<div class="skeleton" style="height:88px;border-radius:8px"></div>').join('')}
      </div>
      <div class="skeleton" style="height:220px;border-radius:8px"></div>
    </div>`;

  document.querySelectorAll('.nav-item').forEach(el => {
    el.classList.toggle('active', el.dataset.route === path);
  });

  _listeners.forEach(fn => fn(path));

  const loader = routes[path] || routes['/dashboard'];
  try {
    const mod = await loader();
    container.innerHTML = '';
    await mod.render(container);
  } catch (err) {
    console.error('[router] screen load failed:', err);
    container.innerHTML = `
      <div class="empty-state">
        <div class="empty-state-icon">⚠</div>
        <div class="empty-state-title">Failed to load screen</div>
        <div class="empty-state-sub">${err.message}</div>
      </div>`;
  }
}
