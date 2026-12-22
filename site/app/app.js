(async function () {
  'use strict';
  const SM = window.SurvivalModel;
  const $ = (id) => document.getElementById(id);
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const pct = (x, d = 2) => (x == null ? '—' : x.toFixed(d) + '%');
  const fmt = (x, d) => (x == null ? '—' : Number(x).toFixed(d));
  const gain = (m) => { const v = Math.round((m - 1) * 100); return v === 0 ? '±0%' : (v > 0 ? '+' : '−') + Math.abs(v) + '%'; };

  let M, C;
  try {
    [M, C] = await Promise.all([fetch('../data/model.json').then((r) => r.json()), fetch('../data/current.json').then((r) => r.json())]);
  } catch (e) { $('status').textContent = 'Could not load the model data. Please reload the page.'; return; }

  const LABEL = { pdo_winter: ['Winter PDO (Dec–Mar)', 2, ''], lwg_flow: ['Lower Granite spring flow', 1, ' kcfs'], lwg_temp: ['Lower Granite spring temperature', 2, ' °C'],
    jsoes: ['NOAA June juvenile catch (yearling Chinook)', 3, ''], copepods_south: ['Southern copepods off Newport (May–Sep)', 3, ''], lwg_spill: ['Observed spill at Lower Granite', 1, '%'] };
  const ORDER = ['pdo_winter', 'lwg_flow', 'lwg_temp', 'jsoes', 'copepods_south', 'lwg_spill'];
  const WHEN = { pdo_winter: 'early April', jsoes: 'later in the year after the June survey', copepods_south: 'winter, after the May–September season', lwg_temp: 'daily from April 15', lwg_flow: 'NOAA forecasts post daily' };

  const target = C.target_year;
  const live = Object.keys(C.years).map(Number);
  let year = target;
  const store = { get(k) { try { return JSON.parse(localStorage.getItem(k)); } catch (e) { return null; } }, set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* storage unavailable */ } } };
  const over = store.get('ssd-overrides') || {};

  function inputsFor(y) {
    if (C.years[y]) {
      const out = {};
      for (const k of ORDER) out[k] = { ...(C.years[y][k] || { value: null, status: 'pending' }) };
      return out;
    }
    const h = M.history_inputs[y] || {};
    const out = {};
    for (const k of ORDER) out[k] = { value: h[k] == null ? null : h[k], status: h[k] == null ? 'pending' : 'final', source: 'Study record (Appendix C, Table C.1)', as_of: null, sd: 0 };
    return out;
  }

  function effective(y) {
    const I = inputsFor(y);
    const o = over[y] || {};
    for (const k of ['lwg_flow', 'lwg_temp']) {
      if (o[k] && o[k].value !== '' && o[k].value != null && !isNaN(+o[k].value)) {
        const actual = o[k].kind === 'actual';
        I[k] = { value: +o[k].value, status: 'manual', source: actual ? 'Your value (actual)' : 'Your value (forecast)', as_of: null,
                 sd: actual ? 0 : (k === 'lwg_flow' ? 10 : 0.4), note: actual ? 'entered as an observed value' : 'entered as a forecast (uncertainty ±10 kcfs / ±0.4 °C assumed)' };
      }
    }
    return I;
  }

  function usable(I) {
    return { pdo_winter: ['final', 'partial', 'manual'].includes(I.pdo_winter.status), lwg_temp: ['final', 'projected', 'manual'].includes(I.lwg_temp.status),
             jsoes: I.jsoes.status === 'final', copepods_south: I.copepods_south.status === 'final', lwg_flow: true };
  }

  function renderYears() {
    const past = Object.keys(M.history_inputs).map(Number).filter((y) => !live.includes(y)).sort((a, b) => b - a);
    $('years').innerHTML = live.slice().sort((a, b) => b - a).map((y) => `<button type="button" data-y="${y}" aria-pressed="${y === year}">${y}${y === target ? ' · coming spring' : ''}</button>`).join('') +
      `<select id="pastsel" aria-label="Earlier smolt years"><option value="">Earlier years…</option>${past.map((y) => `<option value="${y}" ${y === year ? 'selected' : ''}>${y}</option>`).join('')}</select>`;
    $('years').querySelectorAll('button').forEach((b) => b.onclick = () => { year = +b.dataset.y; render(); });
    $('pastsel').onchange = (e) => { if (e.target.value) { year = +e.target.value; render(); } };
  }

  function recCard(sp, I) {
    const flow = I.lwg_flow.value, temp = I.lwg_temp.value;
    const cls = sp === 'Chinook' ? 'sp-chinook' : 'sp-steelhead';
    if (flow == null || temp == null) return `<div class="card"><h3 class="${cls}">${sp}</h3><p class="muted">Waiting for a flow forecast and spring temperature.</p></div>`;
    const m = SM.modes(M, sp, flow, temp);
    const p = SM.pBarge(M, sp, flow, I.lwg_flow.sd || 0, temp, I.lwg_temp.sd || 0);
    const firm = p >= 0.75 || p <= 0.25;
    const mode = p >= 0.5 ? 'barge' : 'inriver';
    const A = SM.modelA(M, sp, Object.fromEntries(ORDER.map((k) => [k, I[k].value])), usable(I));
    const action = mode === 'barge'
      ? 'Barge as many as possible from late April on (barge mode: about 95% collected and barged, spill about 15%).'
      : 'Keep fish in the river: spill to the 125% dissolved-gas limit and hold reservoirs at minimum operating pool.';
    const sure = mode === 'barge' ? p : 1 - p;
    return `<div class="card rec ${firm ? '' : 'border'}">
      <h3 class="${cls}">${sp}</h3>
      <div class="big">${mode === 'barge' ? 'Barge' : 'Keep in river'}</div>
      <p class="small" style="margin:6px 0 0">${action}</p>
      <div class="small muted" style="margin-top:8px">Chance this is the better mode, given the uncertainty in flow and temperature: <strong>${Math.round(sure * 100)}%</strong></div>
      <div class="bar" aria-hidden="true"><span style="width:${Math.round(sure * 100)}%"></span></div>
      <dl class="kv">
        <dt>Gain over average operations</dt><dd>${gain(m[mode].mult)}</dd>
        <dt>Cost of poor operations</dt><dd>${gain(m.poor.mult)}</dd>
        <dt>Model A, natural</dt><dd>${A ? pct(A.median) + ` <span class="muted">(${pct(A.lo)}–${pct(A.hi)}; ${esc(A.tier)})</span>` : '<span class="muted">waits for the winter PDO</span>'}</dd>
        <dt>Model B, this mode</dt><dd>${A ? pct(A.median * m[mode].mult) : '—'}</dd>
        <dt>Median year</dt><dd>${pct(M.species[sp].median_sar)}</dd>
      </dl>
      ${mode === 'inriver' && sp === 'Chinook' ? '<div class="note">Measured history: in cool, high-flow springs, barged and in-river Chinook returned at about the same rate (ratio 0.96 over 10 years). Keeping fish in the river is the lower-cost choice, but its gain is unproven.</div>' : ''}
      ${firm ? '' : '<div class="note">Borderline spring: the two modes are close or the inputs are still uncertain. Confirm with late-May temperatures before committing.</div>'}
    </div>`;
  }

  function render() {
    renderYears();
    const I = effective(year);
    const isLive = !!C.years[year];
    $('status').innerHTML = isLive
      ? `Smolt year ${year}: adults return mainly ${year + 1}–${year + 2}. Data refreshed ${esc(C.generated_utc)} UTC.`
      : `Smolt year ${year} (study record, inputs final). Adults returned mainly ${year + 1}–${year + 2}.`;
    const prelim = I.lwg_temp.status === 'climatology' || (I.lwg_flow.status === 'projected' && (I.lwg_flow.as_of || '').slice(5) < '04-15' && +(I.lwg_flow.as_of || '').slice(0, 4) <= year);
    const early = I.lwg_flow.status === 'projected' && +(I.lwg_flow.as_of || '0').slice(0, 4) < year;
    $('recs').innerHTML = (prelim || early ? `<div class="note" style="grid-column:1/-1;margin:0">Preliminary: ${I.lwg_temp.status === 'climatology' ? 'spring temperature is a placeholder (the 1994–2026 median) until observations start April 15, and ' : ''}the flow forecast is early (issued ${esc(I.lwg_flow.as_of)}; ±${fmt(I.lwg_flow.sd, 0)} kcfs). The operating decision belongs in late April to mid-May, when the forecast and temperatures firm up.</div>` : '') + recCard('Chinook', I) + recCard('Steelhead', I);
    const pend = ORDER.filter((k) => k !== 'lwg_spill' && ['pending', 'partial', 'climatology', 'projected'].includes(I[k].status));
    $('recnote').innerHTML = pend.length ? `<p class="small muted">Still to post or firm up: ${pend.map((k) => `${LABEL[k][0]} (${WHEN[k] || 'when posted'})`).join('; ')}.</p>` : '';

    const tb = $('inputs').querySelector('tbody');
    tb.innerHTML = ORDER.map((k) => {
      const v = I[k], [lab, d, u] = LABEL[k];
      const editable = (k === 'lwg_flow' || k === 'lwg_temp');
      const o = (over[year] || {})[k] || {};
      const src = [v.source, v.as_of ? 'as of ' + v.as_of : null].filter(Boolean).join(', ');
      return `<tr><td>${esc(lab)}${v.note ? `<div class="small muted">${esc(v.note)}</div>` : ''}<div class="small muted mob">${esc(src)}</div></td>
        <td class="num">${v.value == null ? '—' : fmt(v.value, d) + u}${v.sd ? `<div class="small muted">±${fmt(v.sd, d)}</div>` : ''}</td>
        <td class="st"><span class="chip ${esc(v.status)}">${esc(v.status)}</span></td>
        <td class="small src">${esc(src)}</td>
        <td class="ov">${editable ? `<input type="number" step="${k === 'lwg_flow' ? 1 : 0.1}" data-k="${k}" value="${o.value == null ? '' : esc(o.value)}" aria-label="Your ${esc(lab)}">
            <select data-kind="${k}" aria-label="Type of value"><option value="forecast" ${o.kind !== 'actual' ? 'selected' : ''}>forecast</option><option value="actual" ${o.kind === 'actual' ? 'selected' : ''}>actual</option></select>` : ''}</td></tr>`;
    }).join('');
    tb.querySelectorAll('input[data-k]').forEach((el) => el.onchange = () => { const k = el.dataset.k; over[year] = over[year] || {}; over[year][k] = { ...(over[year][k] || {}), value: el.value === '' ? null : +el.value }; store.set('ssd-overrides', over); render(); });
    tb.querySelectorAll('select[data-kind]').forEach((el) => el.onchange = () => { const k = el.dataset.kind; over[year] = over[year] || {}; over[year][k] = { ...(over[year][k] || {}), kind: el.value }; store.set('ssd-overrides', over); render(); });

    // detail
    $('detail').innerHTML = ['Chinook', 'Steelhead'].map((sp) => {
      const flow = I.lwg_flow.value, temp = I.lwg_temp.value;
      const A = SM.modelA(M, sp, Object.fromEntries(ORDER.map((k) => [k, I[k].value])), usable(I));
      if (flow == null || temp == null) return `<div class="card"><h3>${sp}</h3><p class="muted">No flow or temperature yet.</p></div>`;
      const m = SM.modes(M, sp, flow, temp);
      const row = (k) => `<tr><td>${esc(m[k].label)}</td><td class="num">${fmt(m[k].S, 3)}</td><td class="num">${fmt(m[k].mult, 2)}×</td><td class="num">${A ? pct(A.median * m[k].mult) : '—'}</td></tr>`;
      return `<div class="card"><h3 class="${sp === 'Chinook' ? 'sp-chinook' : 'sp-steelhead'}">${sp}</h3>
        <p class="small muted" style="margin:0 0 8px">${A ? `Model A uses ${esc(A.tier)} (inputs: ${A.inputs.map((k) => LABEL[k][0].split(' (')[0]).join(', ')}; out-of-sample skill ${A.loo_r2}). Mean survival is about ${Math.round((A.mean / A.median - 1) * 100)}% above the median shown.` : 'Model A waits for the winter PDO (posts in early April).'}</p>
        <div class="scroll"><table><thead><tr><th>Operations</th><th>System survival</th><th>× average</th><th>Survival</th></tr></thead><tbody>
        ${['barge', 'inriver', 'average', 'flex60', 'poor'].map(row).join('')}</tbody></table></div>
        <p class="small muted" style="margin:8px 0 0">System survival is the share of smolts leaving Lower Granite that survive past Bonneville, barged or not (relative scale; in some years it exceeds 1 because barged fish survive better than in-river fish). In-river survival ${fmt(m.average.SR, 2)}, barging after-effect D ${fmt(m.average.D, 2)}.</p></div>`;
    }).join('');

    // plan
    const pT = +$('pT').value, sp = +$('spill').value;
    $('pTv').textContent = Math.round(pT * 100) + '%'; $('spv').textContent = sp + '%';
    $('plan').innerHTML = ['Chinook', 'Steelhead'].map((s) => {
      if (I.lwg_flow.value == null || I.lwg_temp.value == null) return '';
      const c = SM.custom(M, s, I.lwg_flow.value, I.lwg_temp.value, pT, sp);
      const A = SM.modelA(M, s, Object.fromEntries(ORDER.map((k) => [k, I[k].value])), usable(I));
      return `<div><strong class="${s === 'Chinook' ? 'sp-chinook' : 'sp-steelhead'}">${s}</strong>: ${gain(c.mult)} vs average operations${A ? `, survival ${pct(A.median * c.mult)}` : ''}${sp > 40 ? ' <span class="chip partial">extrapolated</span>' : ''}</div>`;
    }).join('');

    // Lower Granite daily
    const daily = (C.years[year] || {})._daily || [];
    $('lwg-h').style.display = $('lwg').style.display = daily.length ? '' : 'none';
    if (daily.length) $('lwg').innerHTML = chart(daily, 'temp', 'Water temperature (°C)', 12, '12 °C') + chart(daily, 'flow', 'Outflow (kcfs)', 105, '105 kcfs') +
      '<p class="small muted" style="margin:6px 0 0">DART daily values, April 15–June 15. The dashed lines mark the decision boundaries in the study.</p>';
    $('gen').textContent = `Data refreshed ${C.generated_utc} UTC.`;
  }

  function chart(rows, key, title, ref, refLab) {
    const pts = rows.filter((r) => r[key] != null); if (!pts.length) return '';
    const W = 680, H = 150, L = 42, B = 22, T = 18;
    const t0 = Date.parse(pts[0].date.slice(0, 4) + '-04-15'), t1 = Date.parse(pts[0].date.slice(0, 4) + '-06-15');
    const vals = pts.map((p) => p[key]).concat([ref]); const lo = Math.min(...vals) * 0.95, hi = Math.max(...vals) * 1.05;
    const x = (d) => L + (Date.parse(d) - t0) / (t1 - t0) * (W - L - 8), y = (v) => T + (1 - (v - lo) / (hi - lo)) * (H - T - B);
    const path = pts.map((p, i) => (i ? 'L' : 'M') + x(p.date).toFixed(1) + ' ' + y(p[key]).toFixed(1)).join('');
    const ticks = [lo, (lo + hi) / 2, hi].map((v) => `<text x="${L - 6}" y="${y(v) + 4}" text-anchor="end">${v.toFixed(key === 'temp' ? 1 : 0)}</text>`).join('');
    const months = [['04-15', 'Apr 15'], ['05-01', 'May 1'], ['05-15', 'May 15'], ['06-01', 'Jun 1'], ['06-15', 'Jun 15']].map(([d, l]) => `<text x="${x(pts[0].date.slice(0, 5) + d)}" y="${H - 6}" text-anchor="middle">${l}</text>`).join('');
    return `<svg viewBox="0 0 ${W} ${H}" width="100%" role="img" aria-label="${esc(title)}"><text x="${L}" y="12">${esc(title)}</text>${ticks}${months}
      <line x1="${L}" x2="${W - 8}" y1="${y(ref)}" y2="${y(ref)}" stroke="currentColor" stroke-dasharray="4 4" opacity=".35"/><text x="${W - 10}" y="${y(ref) - 4}" text-anchor="end">${refLab}</text>
      <path d="${path}" fill="none" stroke="var(--accent)" stroke-width="2"/></svg>`;
  }

  $('pT').oninput = render; $('spill').oninput = render;
  render();
})();
