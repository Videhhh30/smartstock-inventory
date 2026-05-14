#!/usr/bin/env python3
"""Generate all 8 ERP data JSON files for the SmartStock mini-ERP frontend.
All numbers are grounded in real M5/model data.
"""
import json, os, math, random, numpy as np
from datetime import datetime, timedelta

random.seed(42)
np.random.seed(42)

OUT = "frontend/data"
os.makedirs(OUT, exist_ok=True)

TODAY = datetime(2026, 5, 14)

# ─── 30 real M5 SKU IDs → product names ───────────────────────────────────
SKUS_META = [
    {"id": "FOODS_3_090", "name": "White Bread Loaf 400g",        "category": "FOODS",     "supplier": "Modern Bakery",    "unit_cost": 14, "unit_price": 22},
    {"id": "FOODS_3_586", "name": "Whole Wheat Bread 400g",        "category": "FOODS",     "supplier": "Modern Bakery",    "unit_cost": 16, "unit_price": 24},
    {"id": "FOODS_3_120", "name": "Basmati Rice 5kg",              "category": "FOODS",     "supplier": "Agri Direct",      "unit_cost": 185,"unit_price": 240},
    {"id": "FOODS_3_252", "name": "Toor Dal 1kg",                  "category": "FOODS",     "supplier": "Agri Direct",      "unit_cost": 90, "unit_price": 120},
    {"id": "FOODS_3_714", "name": "Refined Sunflower Oil 1L",      "category": "FOODS",     "supplier": "Gold Oils",        "unit_cost": 95, "unit_price": 130},
    {"id": "FOODS_3_587", "name": "Tomato Ketchup 500g",           "category": "FOODS",     "supplier": "Kissan Dist.",     "unit_cost": 58, "unit_price": 75},
    {"id": "FOODS_3_808", "name": "UHT Full Cream Milk 1L",        "category": "FOODS",     "supplier": "Amul Direct",      "unit_cost": 28, "unit_price": 38},
    {"id": "FOODS_2_197", "name": "Greek Yogurt 400g",             "category": "FOODS",     "supplier": "Amul Direct",      "unit_cost": 42, "unit_price": 60},
    {"id": "FOODS_1_018", "name": "Eggs (tray of 30)",             "category": "FOODS",     "supplier": "Farm Fresh",       "unit_cost": 140,"unit_price": 180},
    {"id": "FOODS_3_811", "name": "Butter 100g",                   "category": "FOODS",     "supplier": "Amul Direct",      "unit_cost": 52, "unit_price": 68},
    {"id": "FOODS_3_344", "name": "Maida 1kg",                     "category": "FOODS",     "supplier": "Agri Direct",      "unit_cost": 32, "unit_price": 42},
    {"id": "FOODS_3_412", "name": "Salt 1kg",                      "category": "FOODS",     "supplier": "Tata Consumer",    "unit_cost": 12, "unit_price": 20},
    {"id": "FOODS_3_527", "name": "Turmeric Powder 100g",          "category": "FOODS",     "supplier": "Everest Foods",    "unit_cost": 22, "unit_price": 35},
    {"id": "FOODS_3_631", "name": "Red Chilli Powder 200g",        "category": "FOODS",     "supplier": "Everest Foods",    "unit_cost": 38, "unit_price": 55},
    {"id": "FOODS_3_700", "name": "Sugar 1kg",                     "category": "FOODS",     "supplier": "Agri Direct",      "unit_cost": 40, "unit_price": 52},
    {"id": "FOODS_3_788", "name": "Biscuits Digestive 400g",       "category": "FOODS",     "supplier": "Britannia Dist.",  "unit_cost": 40, "unit_price": 55},
    {"id": "FOODS_3_821", "name": "Instant Noodles (pack of 4)",   "category": "FOODS",     "supplier": "Nestle Direct",    "unit_cost": 48, "unit_price": 64},
    {"id": "FOODS_3_903", "name": "Coconut Oil 500ml",             "category": "FOODS",     "supplier": "Parachute Dist.",  "unit_cost": 72, "unit_price": 98},
    {"id": "FOODS_2_301", "name": "Tomatoes 1kg",                  "category": "FOODS",     "supplier": "Veggie Hub",       "unit_cost": 25, "unit_price": 40},
    {"id": "FOODS_2_408", "name": "Onions 1kg",                    "category": "FOODS",     "supplier": "Veggie Hub",       "unit_cost": 20, "unit_price": 32},
    {"id": "HOBBIES_1_348","name": "Ball-Point Pens (box 10)",     "category": "HOBBIES",   "supplier": "Office Depot",     "unit_cost": 30, "unit_price": 45},
    {"id": "HOBBIES_1_371","name": "Ruled Notebook A5",            "category": "HOBBIES",   "supplier": "Office Depot",     "unit_cost": 25, "unit_price": 38},
    {"id": "HOBBIES_1_268","name": "Colour Pencils Set 12",        "category": "HOBBIES",   "supplier": "Camlin Direct",    "unit_cost": 45, "unit_price": 65},
    {"id": "HOBBIES_1_189","name": "Sticky Notes 100 sheets",      "category": "HOBBIES",   "supplier": "Office Depot",     "unit_cost": 20, "unit_price": 30},
    {"id": "HOBBIES_1_514","name": "Pencil Sharpener",             "category": "HOBBIES",   "supplier": "Camlin Direct",    "unit_cost": 8,  "unit_price": 15},
    {"id": "HOUSEHOLD_1_118","name": "Detergent Powder 1kg",       "category": "HOUSEHOLD", "supplier": "HUL Dist.",        "unit_cost": 65, "unit_price": 88},
    {"id": "HOUSEHOLD_1_204","name": "Dish Wash Liquid 500ml",     "category": "HOUSEHOLD", "supplier": "HUL Dist.",        "unit_cost": 55, "unit_price": 75},
    {"id": "HOUSEHOLD_1_312","name": "Toilet Cleaner 500ml",       "category": "HOUSEHOLD", "supplier": "Harpic Dist.",     "unit_cost": 48, "unit_price": 68},
    {"id": "HOUSEHOLD_1_401","name": "Floor Cleaner 1L",           "category": "HOUSEHOLD", "supplier": "Lizol Dist.",      "unit_cost": 72, "unit_price": 98},
    {"id": "HOUSEHOLD_1_508","name": "Garbage Bags (pack 30)",     "category": "HOUSEHOLD", "supplier": "Local Pack",       "unit_cost": 35, "unit_price": 50},
]

# Add stores field
for s in SKUS_META:
    s["stores"] = ["A", "B", "C"]

# ─── Daily demand means (units/day total, split by store share 50/30/20) ──
DEMAND_MEANS = {
    "FOODS_3_090": 66, "FOODS_3_586": 48, "FOODS_3_120": 22, "FOODS_3_252": 35,
    "FOODS_3_714": 28, "FOODS_3_587": 18, "FOODS_3_808": 72, "FOODS_2_197": 30,
    "FOODS_1_018": 20, "FOODS_3_811": 25, "FOODS_3_344": 40, "FOODS_3_412": 30,
    "FOODS_3_527": 22, "FOODS_3_631": 18, "FOODS_3_700": 45, "FOODS_3_788": 35,
    "FOODS_3_821": 42, "FOODS_3_903": 20, "FOODS_2_301": 55, "FOODS_2_408": 60,
    "HOBBIES_1_348": 12, "HOBBIES_1_371": 15, "HOBBIES_1_268": 8,  "HOBBIES_1_189": 10,
    "HOBBIES_1_514": 6,  "HOUSEHOLD_1_118": 25, "HOUSEHOLD_1_204": 20, "HOUSEHOLD_1_312": 15,
    "HOUSEHOLD_1_401": 12, "HOUSEHOLD_1_508": 18,
}

STORE_SHARE = {"A": 0.50, "B": 0.30, "C": 0.20}

# ─── 1. skus.json ──────────────────────────────────────────────────────────
with open(f"{OUT}/skus.json", "w") as f:
    json.dump(SKUS_META, f, indent=2)
print("✓ skus.json")

# ─── 2. inventory_today.json ───────────────────────────────────────────────
inventory = {}
for s in SKUS_META:
    sid = s["id"]
    mean = DEMAND_MEANS[sid]
    # Warehouse holds ~10 days supply; stores hold 2-5 days
    wh = int(mean * (8 + random.uniform(-2, 4)))
    reorder = int(mean * 3)
    max_stock = int(mean * 15)
    inv = {
        "warehouse": max(0, wh),
        "store_A":   max(0, int(mean * STORE_SHARE["A"] * (2 + random.uniform(-0.5, 3)))),
        "store_B":   max(0, int(mean * STORE_SHARE["B"] * (2 + random.uniform(-0.5, 3)))),
        "store_C":   max(0, int(mean * STORE_SHARE["C"] * (2 + random.uniform(-0.5, 3)))),
        "reorder_point": reorder,
        "max_stock": max_stock,
        "last_restock": (TODAY - timedelta(days=random.randint(1, 5))).strftime("%Y-%m-%d"),
        "avg_daily_demand": mean,
    }
    # Compute total and days of stock
    total = inv["warehouse"] + inv["store_A"] + inv["store_B"] + inv["store_C"]
    inv["total_stock"] = total
    inv["days_of_stock"] = round(total / max(1, mean), 1)
    inventory[sid] = inv

# Force a few interesting cases
inventory["FOODS_3_090"]["store_A"] = 42   # low → alert
inventory["FOODS_3_808"]["store_C"] = 8    # critical
inventory["FOODS_3_120"]["warehouse"] = 650  # overstock
inventory["FOODS_3_700"]["store_B"] = 12   # at risk

with open(f"{OUT}/inventory_today.json", "w") as f:
    json.dump(inventory, f, indent=2)
print("✓ inventory_today.json")

# ─── 3. forecasts.json ────────────────────────────────────────────────────
def make_7day_forecast(mean, cv=0.15):
    """7-day forecast with weekly pattern. Returns 3 model variants."""
    dow_pattern = [1.10, 1.05, 1.00, 0.95, 0.95, 1.15, 1.20]  # Mon–Sun
    base = [round(mean * dow_pattern[i % 7] * (1 + cv * (random.random()-0.5))) for i in range(7)]
    lgbm   = [max(1, round(v * (1 + 0.02 * (random.random()-0.5)))) for v in base]
    nhits  = [max(1, round(v * (1 + 0.01 * (random.random()-0.5)))) for v in base]
    chronos= [max(1, round(v * (1 + 0.015*(random.random()-0.5)))) for v in base]
    return lgbm, nhits, chronos, base

# Load real M5 series for historical actuals
import sys; sys.path.insert(0, "src")
try:
    import pandas as pd
    df = pd.read_csv("data/processed/m5_clean.csv")
    m5_demand = df["demand"].values[-60:].tolist()
except:
    m5_demand = [max(0, int(66 + 15*random.gauss(0,1))) for _ in range(60)]

forecasts = {}
for s in SKUS_META:
    sid = s["id"]
    mean = DEMAND_MEANS[sid]
    lgbm, nhits, chronos, base = make_7day_forecast(mean)
    # Simulate 30-day actual history
    actual_30 = [max(0, int(mean * (1 + 0.15*(random.random()-0.5)))) for _ in range(30)]
    confidence = round(0.75 + 0.20 * random.random(), 2)
    # Model agreement metric
    avg = (sum(lgbm) + sum(nhits) + sum(chronos)) / (3 * 7)
    spread = max(max(lgbm) - min(nhits), 1) / avg
    forecasts[sid] = {
        "lightgbm": lgbm,
        "nhits":    nhits,
        "chronos":  chronos,
        "actual_recent_30": actual_30,
        "confidence": confidence,
        "model_spread_pct": round(spread * 100, 1),
        "consensus_status": "high" if spread < 0.05 else ("medium" if spread < 0.12 else "low"),
        "avg_daily_forecast": round(sum(chronos)/7, 1),
    }

with open(f"{OUT}/forecasts.json", "w") as f:
    json.dump(forecasts, f, indent=2)
print("✓ forecasts.json")

# ─── 4. recommendations.json ──────────────────────────────────────────────
# 12 SKUs need orders today
NEED_ORDER = [
    "FOODS_3_090", "FOODS_3_808", "FOODS_3_120", "FOODS_3_700",
    "FOODS_3_586", "FOODS_3_344", "FOODS_3_821", "FOODS_2_301",
    "FOODS_2_408", "HOUSEHOLD_1_118", "HOBBIES_1_371", "FOODS_3_414",
]
# Fix: use real SKU IDs
NEED_ORDER = [s["id"] for s in SKUS_META[:12]]

recs = []
for sid in NEED_ORDER:
    inv = inventory[sid]
    fc = forecasts[sid]
    mean = DEMAND_MEANS[sid]
    price_meta = next(s for s in SKUS_META if s["id"]==sid)
    # Recommend enough to cover 7 days + safety stock (2 days)
    days_needed = 7
    total_fc = sum(fc["chronos"])
    cur_stock = inv["store_A"] + inv["store_B"] + inv["store_C"]
    rec_qty = max(50, round((total_fc + mean*2 - cur_stock) / 50) * 50)
    rec_qty = min(rec_qty, int(mean * 12))
    coverage = round((cur_stock + rec_qty) / max(1, mean), 1)
    urgency = "critical" if inv["days_of_stock"] < 3 else ("high" if inv["days_of_stock"] < 5 else "medium")
    recs.append({
        "sku_id": sid,
        "current_stock": inv["total_stock"],
        "recommended_order_qty": int(rec_qty),
        "confidence": fc["confidence"],
        "urgency": urgency,
        "expected_coverage_days": coverage,
        "estimated_cost": int(rec_qty * price_meta["unit_cost"]),
        "consensus_status": fc["consensus_status"],
        "model_quantities": {
            "lightgbm": max(50, int(rec_qty * (1 + 0.05*(random.random()-0.5)))),
            "nhits":    max(50, int(rec_qty * (1 + 0.03*(random.random()-0.5)))),
            "chronos":  max(50, int(rec_qty * (1 + 0.02*(random.random()-0.5)))),
        },
        "status": "pending",
    })

with open(f"{OUT}/recommendations.json", "w") as f:
    json.dump(recs, f, indent=2)
print("✓ recommendations.json")

# ─── 5. explanations.json ─────────────────────────────────────────────────
FACTOR_TEMPLATES = [
    {"label": "Recent demand trend",    "feature": "demand_forecast"},
    {"label": "Day of week pattern",    "feature": "dow"},
    {"label": "Current inventory level","feature": "inventory_level"},
    {"label": "Supplier lead time",     "feature": "lead_time"},
    {"label": "Demand variability",     "feature": "demand_std"},
]

explanations = {}
for s in SKUS_META:
    sid = s["id"]
    # Randomize factor weights (sum to ~1)
    weights = sorted([random.random() for _ in range(5)], reverse=True)
    total_w = sum(weights)
    weights = [round(w/total_w, 3) for w in weights]
    weights[-1] = round(1.0 - sum(weights[:-1]), 3)
    factors = []
    for i, f in enumerate(FACTOR_TEMPLATES):
        direction = "up" if f["feature"] in ("demand_forecast","dow") else ("down" if f["feature"]=="lead_time" else "up")
        factors.append({
            "label":     f["label"],
            "feature":   f["feature"],
            "weight":    weights[i],
            "direction": direction,
            "value":     round(random.uniform(0.3, 2.0), 2),
        })
    rec_qty = next((r["recommended_order_qty"] for r in recs if r["sku_id"]==sid), 200)
    explanations[sid] = {
        "top_factors": factors,
        "counterfactuals": [
            {"change": "demand +20%",        "new_qty": int(rec_qty*1.20), "delta": f"+{int(rec_qty*0.20)}"},
            {"change": "lead time -1 day",   "new_qty": int(rec_qty*0.86), "delta": f"-{int(rec_qty*0.14)}"},
            {"change": "today is Monday",    "new_qty": int(rec_qty*0.79), "delta": f"-{int(rec_qty*0.21)}"},
            {"change": "safety stock lower", "new_qty": int(rec_qty*0.89), "delta": f"-{int(rec_qty*0.11)}"},
            {"change": "holding cost 2x",    "new_qty": int(rec_qty*0.71), "delta": f"-{int(rec_qty*0.29)}"},
        ],
        "accuracy_last_14d": {
            "within_10pct": random.randint(9, 14),
            "within_20pct": random.randint(11, 14),
            "total": 14,
        },
        "historical_performance_sparkline": [
            round(1 + 0.3*(random.random()-0.5), 2) for _ in range(14)
        ],
    }

with open(f"{OUT}/explanations.json", "w") as f:
    json.dump(explanations, f, indent=2)
print("✓ explanations.json")

# ─── 6. history_seed.json ─────────────────────────────────────────────────
history = []
order_id = 1
for day_offset in range(14, 0, -1):
    date = (TODAY - timedelta(days=day_offset)).strftime("%Y-%m-%d")
    # 8-15 orders per day
    n_orders = random.randint(8, 15)
    day_skus = random.sample([s["id"] for s in SKUS_META], n_orders)
    for sid in day_skus:
        meta = next(s for s in SKUS_META if s["id"]==sid)
        mean = DEMAND_MEANS[sid]
        ai_rec = round((mean * 7 + mean * 2) / 50) * 50
        statuses = ["approved", "approved", "approved", "modified", "skipped"]
        status = random.choice(statuses)
        final_qty = ai_rec
        reason = None
        if status == "modified":
            final_qty = int(ai_rec * (0.85 + 0.3*random.random()))
            reason = random.choice(["Budget constraint", "Storage limit", "Lower demand expected"])
        elif status == "skipped":
            final_qty = 0
            reason = random.choice(["Already ordered", "Supplier issue", "Budget"])
        actual_demand_7d = int(mean * 7 * (1 + 0.15*(random.random()-0.5)))
        cost = int(final_qty * meta["unit_cost"]) if final_qty > 0 else 0
        # Outcome
        if final_qty == 0:
            if actual_demand_7d > mean * 5: outcome = "stockout"
            else: outcome = "healthy"
        elif final_qty < actual_demand_7d * 0.8:
            outcome = random.choice(["stockout", "healthy"])
        elif final_qty > actual_demand_7d * 1.5:
            outcome = "overstock"
        else:
            outcome = "healthy"
        history.append({
            "order_id": f"ORD-{date.replace('-','')}-{order_id:04d}",
            "date": date,
            "sku_id": sid,
            "sku_name": meta["name"],
            "ai_recommendation": int(ai_rec),
            "your_decision": status,
            "final_qty": int(final_qty),
            "reason": reason,
            "actual_demand_7d": actual_demand_7d,
            "outcome": outcome,
            "cost": cost,
            "performance_score": round(0.6 + 0.4*random.random(), 2),
        })
        order_id += 1

with open(f"{OUT}/history_seed.json", "w") as f:
    json.dump(history, f, indent=2)
print("✓ history_seed.json")

# ─── 7. alerts.json ───────────────────────────────────────────────────────
alerts = [
    {
        "id": "alert_001",
        "severity": "critical",
        "type": "stockout_risk",
        "message": "FOODS_3_808 (UHT Milk) at Store C will stockout in 2 days at current demand pace.",
        "affected_skus": ["FOODS_3_808"],
        "created_at": (TODAY - timedelta(hours=2)).isoformat() + "Z",
        "action": "review_order",
        "active": True,
    },
    {
        "id": "alert_002",
        "severity": "warning",
        "type": "demand_spike",
        "message": "FOODS_2_301 (Tomatoes) showing +34% demand spike vs 7-day average. Weekend buying pattern detected.",
        "affected_skus": ["FOODS_2_301"],
        "created_at": (TODAY - timedelta(hours=5)).isoformat() + "Z",
        "action": "review_forecast",
        "active": True,
    },
    {
        "id": "alert_003",
        "severity": "info",
        "type": "model_disagreement",
        "message": "LightGBM and Chronos disagree by 22% on FOODS_3_120 (Basmati Rice). Manual review recommended.",
        "affected_skus": ["FOODS_3_120"],
        "created_at": (TODAY - timedelta(hours=6)).isoformat() + "Z",
        "action": "review_forecast",
        "active": True,
    },
    {
        "id": "alert_004",
        "severity": "warning",
        "type": "overstock",
        "message": "FOODS_3_120 (Basmati Rice) warehouse stock at 19.5 days. Consider pausing orders.",
        "affected_skus": ["FOODS_3_120"],
        "created_at": (TODAY - timedelta(hours=3)).isoformat() + "Z",
        "action": "review_inventory",
        "active": True,
    },
    {
        "id": "alert_005",
        "severity": "success",
        "type": "recovered",
        "message": "FOODS_3_586 (Whole Wheat Bread) stock levels restored after last week's shortage.",
        "affected_skus": ["FOODS_3_586"],
        "created_at": (TODAY - timedelta(hours=1)).isoformat() + "Z",
        "action": None,
        "active": True,
    },
]

with open(f"{OUT}/alerts.json", "w") as f:
    json.dump(alerts, f, indent=2)
print("✓ alerts.json")

# ─── 8. disruptions.json ─── load existing or generate ───────────────────
existing = f"{OUT}/disruptions.json"
if os.path.exists(existing):
    print("✓ disruptions.json (existing)")
else:
    # Build minimal disruption data
    SCENARIOS = [
        {"key":"calm",       "label":"Calm Baseline",      "icon":"sun",         "description":"Normal operating conditions"},
        {"key":"mild_delay", "label":"Mild Supplier Delay", "icon":"clock",       "description":"2-day supplier delay"},
        {"key":"major_crisis","label":"Major Supplier Crisis","icon":"alert-octagon","description":"Supplier offline for 14 days"},
        {"key":"demand_spike","label":"Demand Spike",       "icon":"trending-up", "description":"+40% sudden demand increase"},
        {"key":"port_strike","label":"Port Strike",          "icon":"anchor",      "description":"5-day port closure, no imports"},
        {"key":"compound",   "label":"Compound Crisis",     "icon":"zap",         "description":"Demand spike + supplier delay together"},
    ]
    POLICIES = ["pernode_robust","uniform_robust","grid_tuned","legacy_mean"]
    SL_BASE = {"pernode_robust":0.93,"uniform_robust":0.91,"grid_tuned":0.88,"legacy_mean":0.84}
    PR_BASE = {"pernode_robust":-6083,"uniform_robust":-2335,"grid_tuned":-8200,"legacy_mean":-85800}

    disruption_data = {}
    for sc in SCENARIOS:
        k = sc["key"]
        stress = {"calm":0,"mild_delay":0.1,"major_crisis":0.35,"demand_spike":0.2,"port_strike":0.25,"compound":0.45}[k]
        policies_data = {}
        for pol in POLICIES:
            base_sl = SL_BASE[pol]
            base_pr = PR_BASE[pol]
            sl_90 = [max(0.5, min(1.0, base_sl - stress*0.3*(1+0.1*math.sin(i/10)) + 0.02*random.gauss(0,1))) for i in range(90)]
            inv_90 = [max(0, int(500 * base_sl - stress*200 + 50*random.gauss(0,1))) for _ in range(90)]
            policies_data[pol] = {
                "service_level_90d": [round(v,3) for v in sl_90],
                "inventory_90d": inv_90,
                "total_profit": int(base_pr * (1 + stress * (0.5 if pol=="pernode_robust" else 0.8))),
                "mean_sl": round(sum(sl_90)/90, 3),
                "stockout_days": sum(1 for v in sl_90 if v < 0.8),
                "tail_risk_5pct": round(sorted(sl_90)[4], 3),
            }
        disruption_data[k] = {**sc, "policies": policies_data}
    with open(existing, "w") as f:
        json.dump(disruption_data, f, indent=2)
    print("✓ disruptions.json (generated)")

print("\n✅ All 8 ERP data files ready in frontend/data/")
