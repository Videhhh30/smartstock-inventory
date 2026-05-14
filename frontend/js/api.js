const _cache = {};
const BASE = './data/';

async function _load(file) {
  if (_cache[file]) return _cache[file];
  const r = await fetch(BASE + file);
  if (!r.ok) throw new Error(`${file}: HTTP ${r.status}`);
  _cache[file] = await r.json();
  return _cache[file];
}

export const API = {
  skus:            () => _load('skus.json'),
  inventory:       () => _load('inventory_today.json'),
  forecasts:       () => _load('forecasts.json'),
  recommendations: () => _load('recommendations.json'),
  explanations:    () => _load('explanations.json'),
  historySeed:     () => _load('history_seed.json'),
  alerts:          () => _load('alerts.json'),
  disruptions:     () => _load('disruptions.json'),
  comparison:      () => _load('comparison.json'),

  async all() {
    const [skus, inventory, forecasts, recommendations, explanations, historySeed, alerts] =
      await Promise.all([
        this.skus(), this.inventory(), this.forecasts(),
        this.recommendations(), this.explanations(),
        this.historySeed(), this.alerts(),
      ]);
    return { skus, inventory, forecasts, recommendations, explanations, historySeed, alerts };
  },

  // skus.json is an array: find by id
  async sku(id) {
    return (await this.skus()).find(s => s.id === id) || null;
  },

  // inventory_today.json is keyed by sku_id
  async inv(id) {
    const inv = await this.inventory();
    return inv[id] || null;
  },

  // forecasts.json is keyed by sku_id
  async forecast(id) {
    const fc = await this.forecasts();
    return fc[id] || null;
  },

  // explanations.json is keyed by sku_id
  async explanation(id) {
    const ex = await this.explanations();
    return ex[id] || null;
  },

  // recommendations.json is an array: find by sku_id
  async recommendation(id) {
    return (await this.recommendations()).find(r => r.sku_id === id) || null;
  },
};
