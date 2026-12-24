(async function () {
  'use strict';
  const $ = (id) => document.getElementById(id);
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const f = (x, d) => (x == null ? '—' : Number(x).toFixed(d));
  let F, M;
  try {
    [F, M] = await Promise.all([fetch('../data/fall_chinook.json').then((r) => r.json()), fetch('../data/model.json').then((r) => r.json()).catch(() => null)]);
  } catch (e) { $('rec').outerHTML = '<p>Could not load the data. Please reload the page.</p>'; return; }

  const YEARS = ['2006', '2007', '2008', '2009', '2010', '2011'];
  const H = (M && M.history_inputs) || {};

  // Chart 1: SAR with 90% range, by migration year
  (function () {
    const W = 680, Ht = 220, L = 46, R = 16, T = 18, B = 30, hi = 3;
    const x = (i) => L + (i + 0.5) / YEARS.length * (W - L - R), y = (v) => T + (1 - v / hi) * (Ht - T - B);
    let g = '';
    YEARS.forEach((yr, i) => {
      const s = F.sar[yr];
      g += `<text x="${x(i)}" y="${Ht - 10}" text-anchor="middle">${yr}</text>`;
      if (!s) { g += `<text x="${x(i)}" y="${y(0.25)}" text-anchor="middle" opacity=".55">no estimate</text>`; return; }
      g += `<line x1="${x(i)}" x2="${x(i)}" y1="${y(s.sar_lo90)}" y2="${y(s.sar_hi90)}" stroke="var(--chinook)" stroke-width="3" opacity=".45"/>`;
      g += `<circle cx="${x(i)}" cy="${y(s.sar)}" r="5" fill="var(--chinook)" stroke="var(--surface)" stroke-width="2"><title>${yr}: ${s.sar}% (90% range ${s.sar_lo90}–${s.sar_hi90}%)</title></circle>`;
      g += `<text x="${x(i) + 9}" y="${y(s.sar) + 4}">${s.sar.toFixed(2)}%</text>`;
    });
    const yt = [0, 1, 2, 3].map((v) => `<line x1="${L}" x2="${W - R}" y1="${y(v)}" y2="${y(v)}" stroke="currentColor" opacity=".1"/><text x="${L - 6}" y="${y(v) + 4}" text-anchor="end">${v}%</text>`).join('');
    $('sarchart').innerHTML = `<svg viewBox="0 0 ${W} ${Ht}" width="100%" role="img" aria-label="Wild fall Chinook smolt-to-adult return by migration year with 90 percent ranges: 2006 0.27, 2008 1.33, 2009 0.81, 2011 0.68 percent; no estimate in 2007 or 2010.">
      <text x="${L}" y="11">Smolt-to-adult return, Lower Granite to Lower Granite (without jacks), with 90% range</text>${yt}${g}</svg>`;
  })();

  // Record table
  (function () {
    const rows = YEARS.map((yr) => {
      const s = F.sar[yr], r = F.sr[yr], t = F.tir[yr], e = F.summer[yr] || {}, h = H[yr] || {};
      return `<tr><td>${yr}</td>
        <td class="num">${s ? s.smolts_lgr.toLocaleString() : '—'}</td>
        <td class="num">${s ? `${f(s.sar, 2)}% <span class="muted">(${f(s.sar_lo90, 2)}–${f(s.sar_hi90, 2)})</span>` : '—'}</td>
        <td class="num">${r ? `${f(r.sr, 2)} <span class="muted">(${f(r.sr_lo90, 2)}–${f(r.sr_hi90, 2)})</span>` : '—'}</td>
        <td class="num">${t ? `${f(t.tir, 2)} <span class="muted">(${f(t.tir_lo90, 2)}–${f(t.tir_hi90, 2)})</span>` : '—'}</td>
        <td class="num">${f(e.lgr_flow_kcfs, 0)}</td><td class="num">${f(e.lgr_temp_c, 1)}</td><td class="num">${f(e.lgr_spill_pct, 0)}%</td><td class="num">${f(e.pitph, 2)}</td>
        <td class="num">${f(h.pdo_winter, 2)}</td><td class="num">${f(h.copepods_south, 2)}</td></tr>`;
    }).join('');
    $('rec').innerHTML = `<thead><tr><th>Year</th><th class="num">Tagged fish at Lower Granite</th><th class="num">Return (SAR)</th>
      <th class="num">In-river survival</th><th class="num">Barged ÷ in-river (TIR)</th>
      <th class="num">Flow (kcfs)</th><th class="num">Temp (°C)</th><th class="num">Spill</th><th class="num">Powerhouse passages</th>
      <th class="num">Winter PDO</th><th class="num">S. copepods</th></tr></thead><tbody>${rows}</tbody>`;
    $('recnotes').textContent = 'Ranges in parentheses are 90%. In-river survival is Lower Granite to Bonneville. Flow, temperature and spill are at Lower Granite and, with powerhouse passages, averaged May 20 – July 15. Winter PDO and southern copepods are the ocean indicators used in the main study, shown for context only. '
      + '2007: too few tagged fish. 2010: not reported because many fish held over a year. 2008: no barging ratio (no barged adults returned). '
      + '2011: return uses all tagged fish released, and every tagged fish stayed in the river, so there is no barging ratio. '
      + 'Sources: CSS 2026 draft Tables B.54, A.8, A.70; DART; NOAA.';
  })();

  // Chart 2: summer powerhouse passages, 1994-2026
  (function () {
    const ys = Object.keys(F.summer).sort(), W = 680, Ht = 210, L = 46, R = 16, T = 18, B = 30, hi = 8;
    const x = (i) => L + i / (ys.length - 1) * (W - L - R), y = (v) => T + (1 - v / hi) * (Ht - T - B);
    const path = 'M' + ys.map((yr, i) => `${x(i).toFixed(1)} ${y(F.summer[yr].pitph).toFixed(1)}`).join('L');
    const marks = ys.map((yr, i) => F.sar[yr] ? `<circle cx="${x(i)}" cy="${y(F.summer[yr].pitph)}" r="5" fill="var(--chinook)" stroke="var(--surface)" stroke-width="2"><title>${yr}: ${F.summer[yr].pitph} (survival estimate available)</title></circle>` : '').join('');
    const hits = ys.map((yr, i) => `<rect x="${x(i) - 8}" y="${T}" width="16" height="${Ht - T - B}" fill="transparent"><title>${yr}: ${F.summer[yr].pitph} powerhouse passages; flow ${F.summer[yr].lgr_flow_kcfs} kcfs; spill ${F.summer[yr].lgr_spill_pct}%</title></rect>`).join('');
    const yt = [0, 2, 4, 6, 8].map((v) => `<line x1="${L}" x2="${W - R}" y1="${y(v)}" y2="${y(v)}" stroke="currentColor" opacity=".1"/><text x="${L - 6}" y="${y(v) + 4}" text-anchor="end">${v}</text>`).join('');
    const xt = ys.map((yr, i) => (+yr % 4 === 2 ? `<text x="${x(i)}" y="${Ht - 10}" text-anchor="middle">${yr}</text>` : '')).join('');
    $('phchart').innerHTML = `<svg viewBox="0 0 ${W} ${Ht}" width="100%" role="img" aria-label="Summer powerhouse passages for subyearling Chinook, 1994 to 2026, falling from about 3 to 5 in the 1990s to under 1.3 since 2020; the four years with wild survival estimates sit near 2.5 to 2.7.">
      <text x="${L}" y="11">Powerhouse passages, Lower Granite to Bonneville (subyearling Chinook, May 20 – July 15)</text>${yt}${xt}
      <path d="${path}" fill="none" stroke="var(--ink-2)" stroke-width="2"/>${marks}${hits}</svg>
      <div class="legend"><span><i style="background:var(--chinook)"></i>year with a wild survival estimate</span></div>`;
  })();

  // What it can say: built from the data
  (function () {
    const s = YEARS.filter((y) => F.sar[y]).map((y) => ({ y, ...F.sar[y], ...(F.summer[y] || {}), pdo: (H[y] || {}).pdo_winter }));
    const lo = s.reduce((a, b) => (b.sar < a.sar ? b : a)), top = s.reduce((a, b) => (b.sar > a.sar ? b : a));
    const ph = s.map((r) => r.pitph), recent = Object.keys(F.summer).filter((y) => +y >= 2021).map((y) => F.summer[y].pitph);
    const n = s.map((r) => r.smolts_lgr);
    const items = [
      `Returns ranged from ${lo.sar.toFixed(2)}% (${lo.y}) to ${top.sar.toFixed(2)}% (${top.y}); the CSS geometric mean is ${F.geomean_sar_excl_zero.toFixed(2)}%.`,
      `The tagged groups were small (${Math.min(...n).toLocaleString()}–${Math.max(...n).toLocaleString()} fish reaching Lower Granite), so each year’s 90% range is wide.`,
      `Barging: the barged-to-in-river ratio was ${F.tir['2006'].tir} in 2006 and ${F.tir['2009'].tir} in 2009, but both 90% ranges include 1 (${f(F.tir['2006'].tir_lo90, 2)}–${f(F.tir['2006'].tir_hi90, 2)} and ${f(F.tir['2009'].tir_lo90, 2)}–${f(F.tir['2009'].tir_hi90, 2)}). The record cannot say whether barging helps or hurts wild fall Chinook.`,
      `Ocean: the best return (${top.y}) came after a cool winter PDO (${f(top.pdo, 2)}) and the lowest (${lo.y}) after a warm one (${f(lo.pdo, 2)}), the same direction as in the spring/summer models. Four years cannot test this.`,
      `Operations: all four years had about the same summer powerhouse passages (${Math.min(...ph).toFixed(1)}–${Math.max(...ph).toFixed(1)}), so the record cannot separate the effect of spill. Since 2021, summer passages have been ${Math.min(...recent).toFixed(1)}–${Math.max(...recent).toFixed(1)}, well outside the years with survival estimates, so the record says little about today’s operations.`,
      'Updates: this model will be revisited in the remaining years of the study’s future work (2027–2029) as CSS publishes more wild fall Chinook estimates.',
    ];
    $('says').innerHTML = items.map((t) => `<li>${esc(t)}</li>`).join('');
  })();
})();
