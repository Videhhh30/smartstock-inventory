export const C = {
  green:  'hsl(160,75%,52%)',
  blue:   'hsl(210,75%,60%)',
  amber:  'hsl(40,85%,60%)',
  purple: 'hsl(280,65%,65%)',
  red:    'hsl(340,70%,60%)',
  greenA: 'hsla(160,75%,52%,0.15)',
  blueA:  'hsla(210,75%,60%,0.15)',
  amberA: 'hsla(40,85%,60%,0.15)',
};

const GRID = 'hsl(220,13%,16%)';

export function applyDefaults() {
  if (typeof Chart === 'undefined') return;
  const d = Chart.defaults;
  d.color = 'hsl(220,10%,60%)';
  d.borderColor = 'hsl(220,13%,22%)';
  d.font.family = "'Inter', system-ui, sans-serif";
  d.font.size = 11;
  d.plugins.legend.labels.boxWidth = 10;
  d.plugins.legend.labels.usePointStyle = true;
  d.plugins.tooltip.backgroundColor = 'hsl(220,13%,13%)';
  d.plugins.tooltip.borderColor = 'hsl(220,13%,22%)';
  d.plugins.tooltip.borderWidth = 1;
  d.plugins.tooltip.titleColor = 'hsl(220,10%,96%)';
  d.plugins.tooltip.bodyColor = 'hsl(220,10%,70%)';
  d.plugins.tooltip.padding = 10;
  d.plugins.tooltip.cornerRadius = 6;
}

function _destroy(canvas) {
  const existing = Chart.getChart(canvas);
  if (existing) existing.destroy();
}

function _scaleOpts() {
  return {
    grid: { color: GRID },
    ticks: { maxTicksLimit: 7, color: 'hsl(220,10%,50%)' },
    border: { color: GRID },
  };
}

export function lineChart(canvas, labels, datasets, extra = {}) {
  _destroy(canvas);
  return new Chart(canvas.getContext('2d'), {
    type: 'line',
    data: { labels, datasets },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: { mode: 'index', intersect: false },
      scales: {
        x: { ..._scaleOpts(), ticks: { ..._scaleOpts().ticks, maxRotation: 0 } },
        y: { ..._scaleOpts(), beginAtZero: false },
      },
      plugins: { legend: { display: datasets.length > 1 } },
      animation: { duration: 500 },
      ...extra,
    },
  });
}

export function barChart(canvas, labels, datasets, extra = {}) {
  _destroy(canvas);
  return new Chart(canvas.getContext('2d'), {
    type: 'bar',
    data: { labels, datasets },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        x: { grid: { color: GRID }, ticks: { color: 'hsl(220,10%,50%)' } },
        y: { grid: { color: GRID }, ticks: { color: 'hsl(220,10%,50%)' }, beginAtZero: true },
      },
      plugins: { legend: { display: datasets.length > 1 } },
      animation: { duration: 400 },
      ...extra,
    },
  });
}

export function doughnutChart(canvas, labels, data, colors, extra = {}) {
  _destroy(canvas);
  return new Chart(canvas.getContext('2d'), {
    type: 'doughnut',
    data: { labels, datasets: [{ data, backgroundColor: colors, borderWidth: 0, hoverOffset: 4 }] },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: '68%',
      plugins: { legend: { position: 'right', labels: { padding: 16, font: { size: 12 } } } },
      animation: { duration: 400 },
      ...extra,
    },
  });
}

export function sparkline(canvas, data, color = C.green) {
  _destroy(canvas);
  return new Chart(canvas.getContext('2d'), {
    type: 'line',
    data: {
      labels: data.map((_, i) => i),
      datasets: [{
        data,
        borderColor: color,
        borderWidth: 1.5,
        pointRadius: 0,
        fill: true,
        backgroundColor: color.includes('hsla') ? color : color.replace('hsl(', 'hsla(').replace(')', ',0.12)'),
        tension: 0.3,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: { x: { display: false }, y: { display: false } },
      plugins: { legend: { display: false }, tooltip: { enabled: false } },
      animation: { duration: 300 },
    },
  });
}
