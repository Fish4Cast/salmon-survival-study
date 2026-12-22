// Forecast core for the Snake River wild salmon and steelhead survival study.
// Implements Model A (natural conditions) and Model B (managed barging and spill) exactly as
// published (Sections 5.2-5.3). Coefficients come from data/model.json, written by
// pipeline/build_model.py from the study's own fits. Works in the browser and in Node (for tests).
(function (root) {
  'use strict';
  const logistic = (x) => 1 / (1 + Math.exp(-x));

  // inputs: {pdo_winter, lwg_temp, lwg_flow, jsoes, copepods_south} -> value or null
  // usable: {key: true/false} whether an input may be used by Model A (e.g. copepods only when final)
  function modelA(M, sp, inputs, usable) {
    const S = M.species[sp];
    for (const t of S.tiers) {
      if (!t.inputs.every((k) => inputs[k] != null && (!usable || usable[k] !== false))) continue;
      const mu = t.intercept + t.inputs.reduce((a, k, i) => a + t.coef[i] * inputs[k], 0);
      return { tier: t.name, median: Math.exp(mu), lo: Math.exp(mu - t.resid_sd), hi: Math.exp(mu + t.resid_sd),
               mean: Math.exp(mu + t.resid_sd * t.resid_sd / 2), loo_r2: t.loo_r2, fit_r2: t.fit_r2, inputs: t.inputs, resid_sd: t.resid_sd };
    }
    return null;
  }

  function stage(st, x) { // linear predictor from a stage model
    return st.b[0] + st.cols.reduce((a, c, i) => a + st.b[i + 1] * x[c], 0);
  }

  // system survival Lower Granite -> below Bonneville for one operating choice
  function system(M, sp, flow, temp, pT, spill) {
    const S = M.species[sp], st = S.stages;
    const x = { lwg_flow: flow, lwg_temp: temp, lwg_spill: spill };
    const SR = logistic(stage(st.sr, x));
    const D = Math.exp(stage(st.d, x));
    return { S: pT * M.barge_survival * D + (1 - pT) * SR, SR, D };
  }

  function modes(M, sp, flow, temp) {
    const S = M.species[sp];
    const avg = system(M, sp, flow, temp, S.avg_pT, S.avg_spill);
    const m = {
      average: { label: 'Average operations', pT: S.avg_pT, spill: S.avg_spill, ...avg },
      barge: { label: 'Barge mode (~95% barged)', pT: 0.95, spill: 15, ...system(M, sp, flow, temp, 0.95, 15) },
      inriver: { label: `In-river mode (spill ~${Math.round(S.spill_max_fit)}%)`, pT: 0.10, spill: S.spill_max_fit, ...system(M, sp, flow, temp, 0.10, S.spill_max_fit) },
      flex60: { label: 'In-river, flex spill 60% (extrapolated)', pT: 0.10, spill: 60, ...system(M, sp, flow, temp, 0.10, 60) },
      poor: { label: 'Poor operations (little barging, low spill)', pT: 0.05, spill: 10, ...system(M, sp, flow, temp, 0.05, 10) },
    };
    for (const k in m) m[k].mult = m[k].S / avg.S;
    m.best = m.barge.S >= m.inriver.S ? 'barge' : 'inriver';
    return m;
  }

  function custom(M, sp, flow, temp, pT, spill) {
    const S = M.species[sp];
    const avg = system(M, sp, flow, temp, S.avg_pT, S.avg_spill);
    const c = system(M, sp, flow, temp, pT, spill);
    return { ...c, mult: c.S / avg.S };
  }

  // probability that barging beats the in-river mode, given uncertain flow and temperature
  function pBarge(M, sp, flow, flowSd, temp, tempSd, n) {
    n = n || 4000; let seed = 12345; let wins = 0;
    const rnd = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
    const gauss = () => { let u = 0, v = 0; while (u === 0) u = rnd(); v = rnd(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); };
    for (let i = 0; i < n; i++) {
      const f = flow + (flowSd || 0) * gauss(), t = temp + (tempSd || 0) * gauss();
      const b = system(M, sp, f, t, 0.95, 15).S, r = system(M, sp, f, t, 0.10, M.species[sp].spill_max_fit).S;
      if (b >= r) wins++;
    }
    return wins / n;
  }

  const api = { modelA, system, modes, custom, pBarge };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.SurvivalModel = api;
})(typeof window !== 'undefined' ? window : globalThis);
