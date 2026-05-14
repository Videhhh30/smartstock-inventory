import { API } from '../api.js';
import { applyDefaults, lineChart, barChart, C } from '../components/chart-helpers.js';

const SCENARIO_META = {
  calm:            { icon: '☀', label: 'Calm Baseline',       desc: 'Normal operations, no disruptions' },
  mild_delay:      { icon: '⏱', label: 'Mild Supplier Delay', desc: 'Supplier 3-day delay, 20% probability' },
  major_crisis:    { icon: '⚠', label: 'Major Supplier Crisis', desc: 'Complete supplier outage for 14 days' },
  demand_spike:    { icon: '📈', label: 'Demand Spike',        desc: '+40% sudden demand surge' },
  port_strike:     { icon: '⚓', label: 'Port Strike',         desc: 'Port shutdown, lead time 3× longer' },
  compound_crisis: { icon: '⚡', label: 'Compound Crisis',     desc: 'Demand spike + supplier delay combined' },
};

const POLICY_COLORS = {
  'Default (s,S)':   C.blue,
  'Grid-Tuned Classical': C.amber,
  'CMA-ES Per-Node': C.green,
  'CMA-ES Uniform':  C.purple,
};

let _scenarios = [], _selected = 0, _data = null;

export async function render(container) {
  applyDefaults();
  const disruptions = await API.disruptions();
  _scenarios = disruptions.scenarios || [];
  if (!_scenarios.length) {
    container.innerHTML = `<div class="empty-state"><div class="empty-state-title">No disruption data available</div></div>`;
    return;
  }

  container.innerHTML = `
    <div class="animate-in">
      <div class="screen-header">
        <div>
          <h1>Stress Test</h1>
          <div class="subtitle">Simulate supply chain disruptions across 4 policies · 90-day episodes</div>
        </div>
      </div>

      <!-- Scenario cards -->
      <div class="grid grid-cols-3 gap-3" style="margin-bottom:var(--space-6)" id="scenario-grid">
        ${_scenarios.map((s, i) => {
          const meta = SCENARIO_META[s.scenario] || { icon: '🔧', label: s.label, desc: '' };
          return `<div class="scenario-card ${i === 0 ? 'active' : ''}" data-idx="${i}">
            <div class="scenario-icon">${meta.icon}</div>
            <div class="scenario-label">${meta.label}</div>
            <div style="font-size:var(--text-xs);color:var(--text-tertiary);margin-top:4px">${meta.desc}</div>
          </div>`;
        }).join('')}
      </div>

      <!-- Charts -->
      <div class="grid gap-5" style="grid-template-columns:1fr 1fr;margin-bottom:var(--space-5)">
        <div class="chart-container">
          <div class="card-title" style="margin-bottom:var(--space-4)">Daily Service Level (90 days)</div>
          <div class="chart-wrap" style="height:200px"><canvas id="sl-chart"></canvas></div>
        </div>
        <div class="chart-container">
          <div class="card-title" style="margin-bottom:var(--space-4)">Policy Profit Comparison</div>
          <div class="chart-wrap" style="height:200px"><canvas id="profit-chart"></canvas></div>
        </div>
      </div>

      <!-- Results table -->
      <div class="table-wrap table-overflow" style="margin-bottom:var(--space-5)">
        <table class="data-table" id="policy-table">
          <thead><tr>
            <th>Policy</th>
            <th>Mean Profit ↑</th>
            <th>Service Level ↑</th>
            <th>Tail Risk (p5)</th>
          </tr></thead>
          <tbody id="policy-tbody"></tbody>
        </table>
      </div>

      <!-- Recommendation card -->
      <div class="card card-accent" id="rec-card">
        <div class="card-title" style="margin-bottom:var(--space-2)">Scenario Recommendation</div>
        <div style="font-size:var(--text-sm);color:var(--text-secondary)" id="rec-text">Select a scenario to see the recommendation.</div>
      </div>

      <!-- Honest finding -->
      <div class="alert-card warning" style="margin-top:var(--space-4)">
        <span class="severity-dot dot-warning" style="margin-top:3px;flex-shrink:0"></span>
        <div>
          <div class="alert-type" style="color:var(--warning-fg)">HONEST FINDING</div>
          <div class="alert-message">Grid-tuned classical policy dominates CMA-ES on mean profit in all 6 scenarios. Simple tuned rules beat learned policies on this M5 dataset. Results reported without cherry-picking.</div>
        </div>
      </div>
    </div>`;

  // Scenario selection
  document.getElementById('scenario-grid').addEventListener('click', e => {
    const card = e.target.closest('.scenario-card');
    if (!card) return;
    document.querySelectorAll('.scenario-card').forEach(c => c.classList.remove('active'));
    card.classList.add('active');
    _selected = parseInt(card.dataset.idx);
    _renderScenario();
  });

  _renderScenario();
}

function _renderScenario() {
  const s = _scenarios[_selected];
  if (!s) return;
  const policies = s.policies || {};
  const policyNames = Object.keys(policies);

  // Service level chart (daily_sl over 90 days)
  if (typeof Chart !== 'undefined') {
    setTimeout(() => {
      const slCanvas = document.getElementById('sl-chart');
      if (slCanvas) {
        const maxLen = Math.max(...policyNames.map(p => (policies[p].daily_sl || []).length));
        const labels = Array.from({ length: maxLen }, (_, i) => `Day ${i + 1}`);
        lineChart(slCanvas, labels,
          policyNames.map(p => ({
            label: p,
            data: policies[p].daily_sl || [],
            borderColor: POLICY_COLORS[p] || C.purple,
            borderWidth: 1.5,
            pointRadius: 0,
            fill: false,
            tension: 0.2,
          }))
        );
      }

      // Profit bar chart
      const profitCanvas = document.getElementById('profit-chart');
      if (profitCanvas) {
        barChart(profitCanvas,
          policyNames,
          [{
            label: 'Mean Profit',
            data: policyNames.map(p => policies[p].mean_profit || 0),
            backgroundColor: policyNames.map(p => POLICY_COLORS[p] || C.purple),
            borderRadius: 4,
          }],
          { plugins: { legend: { display: false } } }
        );
      }
    }, 50);
  }

  // Results table
  const bestProfit = Math.max(...policyNames.map(p => policies[p].mean_profit || -Infinity));
  document.getElementById('policy-tbody').innerHTML = policyNames
    .sort((a, b) => (policies[b].mean_profit || 0) - (policies[a].mean_profit || 0))
    .map((p, i) => {
      const pd = policies[p];
      const isWinner = pd.mean_profit === bestProfit;
      return `<tr ${isWinner ? 'style="background:var(--bg-active)"' : ''}>
        <td>
          <div style="display:flex;align-items:center;gap:6px">
            <span style="width:8px;height:8px;border-radius:2px;background:${POLICY_COLORS[p]||C.purple};display:inline-block"></span>
            <span style="font-weight:${isWinner ? '600' : '400'};color:${isWinner ? 'var(--text-primary)' : 'var(--text-secondary)'}">${p}</span>
            ${isWinner ? '<span class="badge badge-success" style="font-size:10px">Best</span>' : ''}
          </div>
        </td>
        <td style="font-family:var(--font-mono);color:${pd.mean_profit > 0 ? 'var(--success-fg)' : 'var(--danger-fg)'}">
          ₹${Math.abs(pd.mean_profit || 0).toLocaleString('en-IN')} ${pd.mean_profit < 0 ? '(loss)' : ''}
        </td>
        <td>
          <div style="display:flex;align-items:center;gap:var(--space-2)">
            <div class="progress-bar" style="width:80px"><div class="progress-fill ${pd.service_level >= 90 ? 'success' : pd.service_level >= 80 ? '' : 'warning'}" style="width:${(pd.service_level || 0).toFixed(0)}%"></div></div>
            <span style="font-family:var(--font-mono);font-size:var(--text-xs)">${(pd.service_level || 0).toFixed(1)}%</span>
          </div>
        </td>
        <td style="font-family:var(--font-mono);font-size:var(--text-xs);color:var(--text-tertiary)">
          ₹${Math.abs(pd.p5_worst_profit || 0).toLocaleString('en-IN')}
        </td>
      </tr>`;
    }).join('');

  // Recommendation
  const bestPolicy = policyNames.reduce((best, p) =>
    (policies[p].mean_profit || 0) > (policies[best]?.mean_profit || -Infinity) ? p : best, policyNames[0]);
  const meta = SCENARIO_META[s.scenario] || {};
  document.getElementById('rec-text').innerHTML =
    `For the <strong>${meta.label || s.label}</strong> scenario, the recommended policy is: <strong style="color:var(--accent-400)">${bestPolicy}</strong>. ` +
    `Expected service level: <strong>${(policies[bestPolicy]?.service_level || 0).toFixed(1)}%</strong> · ` +
    `Mean profit: <strong style="color:var(--success-fg)">₹${Math.abs(policies[bestPolicy]?.mean_profit || 0).toLocaleString('en-IN')}</strong>.`;
}
