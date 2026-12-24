// Runs the published app's model code over every historical year and writes its outputs
// for comparison with what actually happened (see analysis/validate_history.py).
const fs = require('fs'), path = require('path');
const R = path.join(__dirname, '..');
const M = JSON.parse(fs.readFileSync(path.join(R, 'site/data/model.json')));
const SM = require(path.join(R, 'site/app/model.js'));
const css = JSON.parse(fs.readFileSync(path.join(R, 'analysis/css_decomp.json')));
const out = {};
for (const sp of ['Chinook', 'Steelhead']) {
  out[sp] = {};
  for (const [y, h] of Object.entries(M.history_inputs)) {
    if (+y > 2023) continue;
    const a = SM.modelA(M, sp, h);
    const r = { modelA: a && { tier: a.tier, median: a.median, lo: a.lo, hi: a.hi } };
    const c = css[sp][y];
    if (c && h.lwg_temp != null && h.lwg_spill != null) {
      const s = SM.systemPH(M, sp, h.lwg_flow, h.lwg_temp, c.pT, h['pitph_' + sp.toLowerCase()]);   // actual operations that year (v2.0: actual powerhouse passages)
      const m = SM.modes(M, sp, h.lwg_flow, h.lwg_temp, h.dam_flows, +y);
      r.modelB = { S: s.S, SR: s.SR, D: s.D, TIR: M.barge_survival * s.D / s.SR, best: m.best, mult_actual: s.S / m.average.S };
    }
    out[sp][y] = r;
  }
}
fs.writeFileSync(path.join(R, 'analysis/app_history_outputs.json'), JSON.stringify(out, null, 1));
console.log('wrote analysis/app_history_outputs.json');
