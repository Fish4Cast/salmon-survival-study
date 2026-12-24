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
  const ui = Object.assign({ sp: 'Both', obj: 'noworse', min: 0 }, store.get('ssd-ui') || {});
  const COL = { Chinook: 'var(--gold)', Steelhead: 'var(--accent)' };
  const RANGE_LAB = { lwg_flow: 'flow', lwg_temp: 'temperature', pdo_winter: 'winter PDO', jsoes: 'June juvenile catch', copepods_south: 'southern copepods' };

  function inputsFor(y) {
    if (C.years[y]) {
      const out = {};
      for (const k of ORDER) out[k] = { ...(C.years[y][k] || { value: null, status: 'pending' }) };
      return out;
    }
    const h = M.history_inputs[y] || {};
    const out = {};
    for (const k of ORDER) out[k] = { value: h[k] == null ? null : h[k], status: h[k] == null ? 'pending' : 'final', source: 'Study record (Supplement S1, Table S1.1)', as_of: null, sd: 0 };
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

  function optimizerPanel(I) {
    const flow = I.lwg_flow.value, temp = I.lwg_temp.value;
    if (flow == null || temp == null) return { html: '<p class="muted">Waiting for a flow forecast and spring temperature.</p>', chart: '' };
    const r = SM.optimize(M, ui.sp, flow, temp, ui.obj, ui.min), b = r.best;
    const p = SM.pBest(M, ui.sp, flow, I.lwg_flow.sd || 0, temp, I.lwg_temp.sd || 0, ui.obj, ui.min);
    const show = ui.sp === 'Both' ? ['Chinook', 'Steelhead'] : [ui.sp];
    const A = {}; for (const sp of ['Chinook', 'Steelhead']) A[sp] = SM.modelA(M, sp, Object.fromEntries(ORDER.map((k) => [k, I[k].value])), usable(I));
    const call = b.policy === 'barge'
      ? `Barge the fish that are collected, with spill about ${b.spill}% at every dam`
      : `Keep fish in the river, with spill about ${b.spill}% at every dam`;
    const outside = show.some((sp) => b.sp[sp].outside);
    const rows = ['Chinook', 'Steelhead'].map((sp) => {
      const o = b.sp[sp], own = r.own[sp].sp[sp];
      const cost = own.mult > 0 ? o.mult / own.mult : 1;
      return `<tr><td><strong style="color:${COL[sp]}">${sp}</strong>${show.includes(sp) ? '' : ' <span class="muted small">(not selected; shown for reference)</span>'}</td>
        <td class="num">${Math.round(o.pT * 100)}%</td><td class="num">${fmt(o.pitph, 1)}</td>
        <td class="num">${gain(o.mult)}</td><td class="num">${A[sp] ? pct(A[sp].median * o.mult) : '—'}</td>
        <td class="num">${gain(own.mult)} <span class="muted small">(${r.own[sp].policy === 'barge' ? 'barge' : 'river'}, ${r.own[sp].spill}%)</span></td>
        <td class="num">${Math.abs(cost - 1) < 0.005 ? '—' : gain(cost)}</td></tr>`;
    }).join('');
    const sure = Math.round(p * 100);
    const notes = [];
    if (ui.sp === 'Both' && !r.feasible) notes.push('No option keeps both species at or above average operations under these conditions. Shown: the best combined result.');
    if (b.policy === 'barge' && b.spill <= 15) notes.push(`Why so little spill: in most springs barged fish of both species returned at higher rates than in-river fish (CSS 2026), and spill sends fish away from the collection systems, so the model favors collecting and barging as many as possible. Real operations must meet court-ordered and dissolved-gas spill requirements. Use "Lowest spill allowed" to see the best choice within them. The model also does not include the small delayed-mortality effect of powerhouse passage on Chinook that the CSS reports from its larger cohort data.`);
    if (outside) notes.push('This option is beyond the range of powerhouse passages seen in 1994–2023 (for example, near-zero spill). Treat it as an extrapolation.');
    if (ui.sp === 'Both' && r.own.Chinook.policy !== r.own.Steelhead.policy) notes.push('The two species want different things this spring: ' +
      `Chinook do best ${r.own.Chinook.policy === 'barge' ? 'barged' : 'in the river'}, steelhead do best ${r.own.Steelhead.policy === 'barge' ? 'barged' : 'in the river'}. The last column shows what each gives up for the shared choice.`);
    const html = `<div class="opt-call">${esc(call)}</div>
      <p class="small muted" style="margin:0 0 10px">${ui.sp === 'Both' ? 'Balancing: ' + esc(SM.OBJECTIVES[ui.obj].label) + '. ' : ''}Chance this stays the best choice given the uncertainty in flow and temperature: <strong>${sure}%</strong>${ui.min ? ` · lowest spill allowed ${ui.min}%` : ''}</p>
      <div class="scroll"><table class="cmp"><thead><tr><th>Species</th><th class="num">Barged</th><th class="num">Powerhouses passed</th><th class="num">vs average operations</th><th class="num">Survival (SAR)</th><th class="num">That species' own best</th><th class="num">Cost of sharing</th></tr></thead><tbody>${rows}</tbody></table></div>
      ${notes.map((n) => `<div class="note">${esc(n)}</div>`).join('')}`;
    return { html, chart: frontier(r, show) };
  }

  // survival (x average operations) against spill, for "barge collected fish" and "return to river"
  function frontier(r, show) {
    const W = 680, H = 210, L = 46, Rr = 12, T = 16, B = 30;
    const spills = [...new Set(r.options.map((o) => o.spill))];
    const vals = r.options.flatMap((o) => show.map((sp) => o.sp[sp].mult)).concat([1]);
    const lo = Math.min(...vals) * 0.95, hi = Math.max(...vals) * 1.05;
    const x = (s) => L + (s - spills[0]) / Math.max(1, spills[spills.length - 1] - spills[0]) * (W - L - Rr), y = (v) => T + (1 - (v - lo) / (hi - lo)) * (H - T - B);
    let paths = '';
    for (const sp of show) for (const pol of ['barge', 'river']) {
      const pts = r.options.filter((o) => o.policy === pol).map((o) => `${x(o.spill).toFixed(1)} ${y(o.sp[sp].mult).toFixed(1)}`);
      paths += `<path d="M${pts.join('L')}" fill="none" stroke="${COL[sp]}" stroke-width="2" ${pol === 'river' ? 'stroke-dasharray="5 4"' : ''}/>`;
    }
    const marks = show.map((sp) => `<circle cx="${x(r.best.spill)}" cy="${y(r.best.sp[sp].mult)}" r="5" fill="none" stroke="currentColor" stroke-width="2"/>`).join('');
    const yt = [lo, 1, hi].map((v) => `<text x="${L - 6}" y="${y(v) + 4}" text-anchor="end">${v.toFixed(2)}×</text>`).join('');
    const xt = spills.filter((s) => s % 10 === 0).map((s) => `<text x="${x(s)}" y="${H - 10}" text-anchor="middle">${s}%</text>`).join('');
    return `<svg viewBox="0 0 ${W} ${H}" width="100%" role="img" aria-label="Survival compared with average operations, by spill and barging choice">
      <text x="${L}" y="11">Survival vs average operations, by spill at every dam</text>${yt}${xt}
      <line x1="${L}" x2="${W - Rr}" y1="${y(1)}" y2="${y(1)}" stroke="currentColor" opacity=".25"/>${paths}
      ${marks}</svg>
      <div class="legend">${show.map((sp) => `<span><i style="background:${COL[sp]}"></i>${sp}: barge collected fish (solid), return to river (dashed)</span>`).join('')}<span>○ chosen option</span></div>`;
  }

  function timingPanel() {
    const T = SM.timing(M, ui.sp, ui.obj), show = ui.sp === 'Both' ? ['Chinook', 'Steelhead'] : [ui.sp];
    const W = 680, H = 220, L = 46, Rr = 26, Tp = 16, B = 30;
    const lo = Math.log(0.2), hi = Math.log(12);
    const x = (i) => L + i / (T.length - 1) * (W - L - Rr), y = (v) => Tp + (1 - (Math.log(Math.min(12, Math.max(0.2, v))) - lo) / (hi - lo)) * (H - Tp - B);
    let g = '';
    show.forEach((sp, k) => {
      const key = sp.toLowerCase(), off = show.length > 1 ? (k ? 5 : -5) : 0;
      T.forEach((w, i) => { const c = w[key]; g += `<line x1="${x(i) + off}" x2="${x(i) + off}" y1="${y(c.lo)}" y2="${y(c.hi)}" stroke="${COL[sp]}" opacity=".45" stroke-width="3"/>`; });
      g += `<path d="M${T.map((w, i) => `${(x(i) + off).toFixed(1)} ${y(w[key].ratio).toFixed(1)}`).join('L')}" fill="none" stroke="${COL[sp]}" stroke-width="2"/>`;
    });
    const yt = [0.25, 0.5, 1, 2, 4, 8].map((v) => `<text x="${L - 6}" y="${y(v) + 4}" text-anchor="end">${v}×</text>`).join('');
    const xt = T.map((w, i) => `<text x="${x(i)}" y="${H - 10}" text-anchor="middle">${w.date}</text>`).join('');
    const first = T.find((w) => w.barge);
    const callTxt = first ? (first === T[0] ? 'Barging is favored from the start of the season.' : `Barging is favored from about ${first.date}; before that, the river is as good or better.`) : 'The river is as good or better all season.';
    const tbl = `<div class="scroll"><table class="cmp small"><thead><tr><th>Week of</th>${show.map((sp) => `<th class="num">${sp}: barged ÷ in-river (95% range)</th>`).join('')}<th>Call</th></tr></thead><tbody>
      ${T.map((w) => `<tr><td>${w.date}</td>${show.map((sp) => { const c = w[sp.toLowerCase()]; return `<td class="num">${fmt(c.ratio, 2)}× <span class="muted">(${fmt(c.lo, 2)}–${fmt(c.hi, 2)})</span></td>`; }).join('')}<td>${w.barge ? 'barge' : 'river'}</td></tr>`).join('')}</tbody></table></div>`;
    return `<p class="note" style="margin-top:0">${esc(M.timing.note)}</p>
      <p style="margin:6px 0">${esc(callTxt)}${ui.sp === 'Both' ? ' (balancing: ' + esc(SM.OBJECTIVES[ui.obj].label.toLowerCase()) + ')' : ''}</p>
      <svg viewBox="0 0 ${W} ${H}" width="100%" role="img" aria-label="Barged versus in-river adult return by week of passage at Lower Granite">
      <text x="${L}" y="11">Barged ÷ in-river adult return, by week fish passed Lower Granite (log scale)</text>${yt}${xt}
      <line x1="${L}" x2="${W - Rr}" y1="${y(1)}" y2="${y(1)}" stroke="currentColor" stroke-dasharray="4 4" opacity=".4"/>${g}</svg>
      <div class="legend">${show.map((sp) => `<span><i style="background:${COL[sp]}"></i>${sp} (bars: 95% range)</span>`).join('')}<span>Above the dashed line, barged fish returned more often.</span></div>
      ${tbl}<p class="small muted" style="margin:6px 0 0">${esc(M.timing.comparison)}. Wild fish PIT-tagged above Lower Granite (PTAGIS); model with year effects and 300 resampled refits.</p>`;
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
    const P = optimizerPanel(I);
    const rng = SM.outsideRange(M, Object.fromEntries(ORDER.map((k) => [k, I[k].value])));
    const rngNote = rng.length ? `<div class="note">Beyond the conditions studied (1994–2023): ${rng.map((o) => `${RANGE_LAB[o.key]} ${fmt(o.value, 2)} (studied ${o.range[0]}–${o.range[1]})`).join('; ')}. Results are extrapolations.</div>` : '';
    $('opt').innerHTML = (prelim || early ? `<div class="note" style="margin:0 0 10px">Preliminary: ${I.lwg_temp.status === 'climatology' ? 'spring temperature is a placeholder (the 1994–2026 median) until observations start April 15, and ' : ''}the flow forecast is early (issued ${esc(I.lwg_flow.as_of)}; ±${fmt(I.lwg_flow.sd, 0)} kcfs). The operating decision belongs in late April to mid-May, when the forecast and temperatures firm up.</div>` : '') + rngNote + P.html;
    $('frontier').innerHTML = P.chart;
    $('timing').innerHTML = timingPanel();
    document.querySelectorAll('#spsel button').forEach((bt) => bt.setAttribute('aria-pressed', String(bt.dataset.sp === ui.sp)));
    $('objwrap').style.display = ui.sp === 'Both' ? '' : 'none';
    $('objsel').value = ui.obj; $('minspill').value = String(ui.min);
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
      return `<div><strong class="${s === 'Chinook' ? 'sp-chinook' : 'sp-steelhead'}">${s}</strong>: ${gain(c.mult)} vs average operations${A ? `, survival ${pct(A.median * c.mult)}` : ''}${c.capped ? ` <span class="chip partial">capped at ${Math.round(c.pT_cap * 100)}% barged</span>` : ''}${(c.pitph < M.species[s].pitph_min_fit || c.pitph > M.species[s].pitph_max_fit) ? ' <span class="chip partial">beyond 1994–2023</span>' : ''}</div>`;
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
  const saveUi = () => store.set('ssd-ui', ui);
  document.querySelectorAll('#spsel button').forEach((bt) => bt.onclick = () => { ui.sp = bt.dataset.sp; saveUi(); render(); });
  $('objsel').onchange = (e) => { ui.obj = e.target.value; saveUi(); render(); };
  $('minspill').onchange = (e) => { ui.min = +e.target.value; saveUi(); render(); };
  render();
})();
