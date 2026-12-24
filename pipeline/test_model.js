// Checks the browser model against the study's published numbers (combo.json / mgmt_model.json).
const fs = require('fs'), path = require('path');
const R = path.join(__dirname, '..');
const M = JSON.parse(fs.readFileSync(path.join(R, 'site/data/model.json')));
const SM = require(path.join(R, 'site/app/model.js'));
const combo = JSON.parse(fs.readFileSync(path.join(R, 'analysis/combo.json')));
let bad = 0, n = 0;
for (const sp of ['Chinook', 'Steelhead']) {
  for (const [y, c] of Object.entries(combo[sp])) {
    const h = M.history_inputs[y]; if (!h || h.lwg_temp == null) continue;
    const a = SM.modelA(M, sp, h); const m = SM.modes(M, sp, h.lwg_flow, h.lwg_temp, h.dam_flows, +y);
    const best = m[m.best].mult, poor = m.poor.mult;
    const ok = Math.abs(a.median - c.natural) <= Math.max(0.0015, 0.001 * c.natural) && Math.abs(best - c.mult_best) < 0.0015 && Math.abs(poor - c.mult_poor) < 0.0015 && a.tier === c.tier
      && (m.best === 'barge') === c.mode.startsWith('barge');
    n++; if (!ok) { bad++; console.log('MISMATCH', sp, y, a.tier, c.tier, a.median.toFixed(3), c.natural, best.toFixed(3), c.mult_best, poor.toFixed(3), c.mult_poor, m.best, c.mode); }
  }
}
console.log(`${n - bad} of ${n} year-species checks match the study`);
process.exit(bad ? 1 : 0);
