// Forecast core for the Snake River wild salmon and steelhead survival study (v2.0 draft).
// Model A (natural conditions) and Model B (managed barging and spill) as fit by the study on smolt
// years 1994-2023. Coefficients come from data/model.json, written by pipeline/build_model.py.
// v2.0: Model B's in-river survival uses the CSS powerhouse-passage index (PITPH, CSS 2023 Ch. 8),
// so a spill scenario means "that spill % at all eight dams"; the share of fish that can be barged is
// limited by how many are collected at that spill; an optimizer searches spill x barging for one
// species or both. Works in the browser and in Node (for tests).
(function (root) {
  'use strict';
  const logistic = (x) => 1 / (1 + Math.exp(-x));
  const logit = (p) => Math.log(p / (1 - p));
  const clamp01 = (x) => Math.min(1, Math.max(0, x));
  const SPECIES = ['Chinook', 'Steelhead'];

  // ------------------------------------------------------------------ Model A (unchanged)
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

  // ------------------------------------------------------------------ powerhouse passages (CSS method)
  // damFlows: {LGR: kcfs, ...} April 15 - May 31 means (history), or null to scale from Lower Granite flow
  function flowsFrom(M, lwgFlow, damFlows) {
    if (damFlows) return damFlows;
    const f = {};
    for (const d of M.pitph.order) { const r = M.pitph.dams[d]; f[d] = r.flow_int + r.flow_slope * lwgFlow; }
    return f;
  }
  // year: a past smolt year (uses that year's weirs and corner collector); null = today's dams
  function damPH(M, sp, d, Q, spill, year) {          // powerhouse passage proportion at one dam
    if (spill < M.pitph.low_spill_rule) return clamp01(1 - spill / 100);
    const C = M.pitph.coef[sp], st = Q - (M.pitph.dams[d].snake ? 24 : 115);
    if (d === 'BON') {
      const cc = year == null || year >= M.pitph.cc_from;
      const [P, b1, b2, b3, b4] = cc ? C.BON_CC : C.BON_noCC, ph = 100 - spill, s1 = M.pitph.bon_ph1_share;
      return clamp01(logistic(logit(P) + b1 * st + b2 * spill + b3 * ph * s1 + b4 * ph * (1 - s1)));
    }
    const [P, b1, b2, b3] = C[d];
    const w = M.pitph.weir_from[d] != null && (year == null || year >= M.pitph.weir_from[d]) ? 1 : 0;
    const x = logit(P) + b1 * st + b2 * spill + b3 * w;
    return d === 'TDA' ? clamp01(logistic(x)) : clamp01(logistic(x) / P);
  }
  function pitph(M, sp, lwgFlow, spill, damFlows, year) {
    const f = flowsFrom(M, lwgFlow, damFlows);
    return M.pitph.order.reduce((a, d) => a + damPH(M, sp, d, f[d], spill, year), 0);
  }
  // most fish that can be collected (and so barged) at Lower Granite, Little Goose and Lower Monumental
  function maxCollect(M, sp, lwgFlow, spill, damFlows) {
    const f = flowsFrom(M, lwgFlow, damFlows); let miss = 1;
    for (const d of ['LGR', 'LGS', 'LMN']) miss *= 1 - clamp01(damPH(M, sp, d, f[d], spill) * M.pitph.coef[sp][d][0]);
    return 1 - miss;
  }

  // ------------------------------------------------------------------ Model B
  function stage(st, x) { return st.b[0] + st.cols.reduce((a, c, i) => a + st.b[i + 1] * x[c], 0); }
  // system survival Lower Granite -> below Bonneville; ph = powerhouse passages (number) for in-river fish
  function systemPH(M, sp, flow, temp, pT, ph) {
    const st = M.species[sp].stages, x = { lwg_flow: flow, lwg_temp: temp, pitph: ph };
    const SR = logistic(stage(st.sr, x)), D = Math.exp(stage(st.d, x));
    return { S: pT * M.barge_survival * D + (1 - pT) * SR, SR, D, pitph: ph };
  }
  function system(M, sp, flow, temp, pT, spill, damFlows, year) {
    return systemPH(M, sp, flow, temp, pT, pitph(M, sp, flow, spill, damFlows, year));
  }
  function average(M, sp, flow, temp) { const S = M.species[sp]; return systemPH(M, sp, flow, temp, S.avg_pT, S.avg_pitph); }

  // the study's named operating modes (paper Table 8 / Section 5.3)
  function modes(M, sp, flow, temp, damFlows, year) {
    const avg = average(M, sp, flow, temp);
    const m = {
      average: { label: 'Average operations (1994–2023)', pT: M.species[sp].avg_pT, spill: null, ...avg },
      barge: { label: 'Barge mode (~95% barged, spill ~15%)', pT: 0.95, spill: 15, ...system(M, sp, flow, temp, 0.95, 15, damFlows, year) },
      inriver: { label: 'In-river mode (spill ~40% at every dam)', pT: 0.10, spill: 40, ...system(M, sp, flow, temp, 0.10, 40, damFlows, year) },
      flex60: { label: 'In-river, flex spill 60% at every dam', pT: 0.10, spill: 60, ...system(M, sp, flow, temp, 0.10, 60, damFlows, year) },
      poor: { label: 'Poor operations (little barging, low spill)', pT: 0.05, spill: 10, ...system(M, sp, flow, temp, 0.05, 10, damFlows, year) },
    };
    for (const k in m) m[k].mult = m[k].S / avg.S;
    m.best = m.barge.S >= m.inriver.S ? 'barge' : 'inriver';
    return m;
  }

  function custom(M, sp, flow, temp, pT, spill) {
    const avg = average(M, sp, flow, temp);
    const cap = maxCollect(M, sp, flow, spill);
    const c = system(M, sp, flow, temp, Math.min(pT, cap), spill);
    return { ...c, mult: c.S / avg.S, pT_used: Math.min(pT, cap), pT_cap: cap, capped: pT > cap + 1e-9 };
  }

  // ------------------------------------------------------------------ optimizer
  // Options: spill s (0-60% at every dam, step 5) x policy (barge every collected fish, or return them
  // to the river). Barged share = most that can be collected at that spill. One decision applies to
  // both species (barges carry whatever is collected).
  const SPILLS = [0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60];
  function options(M, flow, temp, minSpill) {
    const out = [];
    for (const s of SPILLS.filter((x) => x >= (minSpill || 0))) for (const pol of ['barge', 'river']) {
      const o = { spill: s, policy: pol, sp: {} };
      for (const sp of SPECIES) {
        const avg = average(M, sp, flow, temp), cap = maxCollect(M, sp, flow, s);
        const pT = pol === 'barge' ? cap : 0;
        const r = system(M, sp, flow, temp, pT, s);
        const Ssp = M.species[sp];
        o.sp[sp] = { ...r, pT, mult: r.S / avg.S, outside: r.pitph < Ssp.pitph_min_fit - 1e-9 || r.pitph > Ssp.pitph_max_fit + 1e-9 };
      }
      out.push(o);
    }
    return out;
  }
  const OBJECTIVES = {
    equal: { label: 'Equal weight (best combined result)', score: (o) => Math.log(o.sp.Chinook.mult) + Math.log(o.sp.Steelhead.mult) },
    chinook: { label: 'Chinook first', score: (o) => o.sp.Chinook.mult + 1e-6 * o.sp.Steelhead.mult },
    steelhead: { label: 'Steelhead first', score: (o) => o.sp.Steelhead.mult + 1e-6 * o.sp.Chinook.mult },
    noworse: { label: 'Best for both without making either worse than average operations',
               score: (o) => (o.sp.Chinook.mult >= 1 && o.sp.Steelhead.mult >= 1 ? 0 : -1e6) + Math.log(o.sp.Chinook.mult) + Math.log(o.sp.Steelhead.mult) },
  };
  // species: 'Chinook' | 'Steelhead' | 'Both'; objective used only for 'Both'
  function optimize(M, species, flow, temp, objective, minSpill) {
    const opts = options(M, flow, temp, minSpill);
    const key = species === 'Both' ? (objective || 'equal') : species.toLowerCase();
    const f = OBJECTIVES[key].score;
    // scope: only options inside the 1994-2023 range of powerhouse passages for the species shown
    const shown = species === 'Both' ? SPECIES : [species];
    const inRange = opts.filter((o) => shown.every((sp) => !o.sp[sp].outside));
    const pool = inRange.length ? inRange : opts;
    let best = pool[0];
    for (const o of pool) if (f(o) > f(best) + 1e-12) best = o;
    const feasible = key !== 'noworse' || (best.sp.Chinook.mult >= 1 && best.sp.Steelhead.mult >= 1);
    const own = {};
    for (const sp of SPECIES) {
      const g = OBJECTIVES[sp.toLowerCase()].score, pl = opts.filter((o) => !o.sp[sp].outside);
      own[sp] = (pl.length ? pl : opts).reduce((a, o) => (g(o) > g(a) ? o : a), (pl.length ? pl : opts)[0]);
    }
    return { best, objective: key, feasible, own, options: opts, inRangeOnly: inRange.length > 0 };
  }
  // chance the chosen option stays best when flow and temperature are uncertain
  function pBest(M, species, flow, flowSd, temp, tempSd, objective, minSpill, n) {
    n = n || 600; let seed = 12345; let same = 0;
    const rnd = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
    const gauss = () => { let u = 0; while (u === 0) u = rnd(); const v = rnd(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); };
    const ref = optimize(M, species, flow, temp, objective, minSpill).best;
    if (!flowSd && !tempSd) return 1;
    for (let i = 0; i < n; i++) {
      const b = optimize(M, species, flow + (flowSd || 0) * gauss(), temp + (tempSd || 0) * gauss(), objective, minSpill).best;
      if (b.policy === ref.policy && Math.abs(b.spill - ref.spill) <= 10) same++;
    }
    return same / n;
  }
  // kept for the study's season-level barge-vs-river probability (paper Section 5.7)
  function pBarge(M, sp, flow, flowSd, temp, tempSd, n) {
    n = n || 4000; let seed = 12345; let wins = 0;
    const rnd = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
    const gauss = () => { let u = 0; while (u === 0) u = rnd(); const v = rnd(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); };
    for (let i = 0; i < n; i++) {
      const f = flow + (flowSd || 0) * gauss(), t = temp + (tempSd || 0) * gauss();
      if (system(M, sp, f, t, 0.95, 15).S >= system(M, sp, f, t, 0.10, 40).S) wins++;
    }
    return wins / n;
  }

  // ------------------------------------------------------------------ within-season timing (2019-2023 only)
  function timing(M, species, objective) {
    const C = M.timing.curves.Chinook, S = M.timing.curves.Steelhead, key = species === 'Both' ? (objective || 'equal') : species.toLowerCase();
    return C.map((c, i) => {
      const s = S[i];
      let r;
      if (key === 'chinook') r = c.ratio; else if (key === 'steelhead') r = s.ratio;
      else if (key === 'noworse') r = Math.min(c.ratio, s.ratio) >= 1 ? Math.sqrt(c.ratio * s.ratio) : Math.min(c.ratio, s.ratio);
      else r = Math.sqrt(c.ratio * s.ratio);
      return { date: c.date, chinook: c, steelhead: s, combined: r, barge: r >= 1 };
    });
  }

  // ------------------------------------------------------------------ inputs outside 1994-2023
  function outsideRange(M, inputs) {
    const R = M.observed_range, out = [];
    for (const k in R) { const v = inputs[k]; if (v == null) continue; if (v < R[k][0] || v > R[k][1]) out.push({ key: k, value: v, range: R[k] }); }
    return out;
  }

  const api = { modelA, system, systemPH, average, modes, custom, pBarge, pitph, maxCollect, options, optimize, pBest, timing, outsideRange, OBJECTIVES, SPILLS };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.SurvivalModel = api;
})(typeof window !== 'undefined' ? window : globalThis);
