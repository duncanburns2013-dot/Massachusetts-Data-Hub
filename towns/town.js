/* One renderer for every town page, laid out like all-things-haverhill.html.
 * Reads data/towns/<slug>.json. Every sentence with a number is computed from
 * that file: never type a claim about one town here. Chart colours come from
 * assets/hub-palette.js. */
(async function () {
  'use strict';
  var P = window.HUB_PALETTE, slug = document.body.dataset.town, app = document.getElementById('app');
  var d;
  try {
    var res = await fetch('../../data/towns/' + slug + '.json', {cache: 'no-cache'});
    if (!res.ok) throw new Error(res.status);
    d = await res.json();
  } catch (e) {
    app.innerHTML = '<p class="loading">This town\'s data did not load. Reload the page.</p>';
    return;
  }
  Chart.defaults.font.family = "'DM Sans',sans-serif";
  Chart.defaults.font.size = 12;
  Chart.defaults.color = '#666';

  // ---------------------------------------------------------------- formats
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[c]; }); };
  var has = function (v) { return v !== null && v !== undefined; };
  var f = {
    usd: function (v) { var a = Math.abs(v); return (v < 0 ? '-' : '') + (a >= 1e9 ? '$' + +(a / 1e9).toFixed(2) + 'B' : a >= 1e6 ? '$' + +(a / 1e6).toFixed(1) + 'M' : a >= 1e4 ? '$' + Math.round(a / 1e3) + 'K' : '$' + Math.round(a).toLocaleString()); },
    m: function (v) { var a = Math.abs(v); return a >= 1e9 ? f.usd(v) : a >= 1e6 ? '$' + (v / 1e6).toFixed(1) + 'M' : f.usd(v); },
    fy: function (y) { return 'FY' + String(y).slice(2); },
    usdFull: function (v) { return '$' + Math.round(v).toLocaleString(); },
    int: function (v) { return Math.round(v).toLocaleString(); },
    num: function (v) { return (+v).toLocaleString(undefined, {maximumFractionDigits: 1}); },
    rate: function (v) { return '$' + (+v).toFixed(2); },
    pct: function (v) { return (+v).toFixed(1) + '%'; },
    share: function (v) { return Math.round(v * 100) + '%'; }
  };
  var show = function (v, fmt) { return has(v) ? fmt(v) : 'n/a'; };
  // Newest year that has a value, as [value, year]
  var last = function (years, vals) { for (var i = years.length - 1; i >= 0; i--) if (has(vals[i])) return [vals[i], years[i]]; return [null, null]; };
  var at = function (years, vals, y) { var i = years.indexOf(y); return i < 0 ? null : vals[i]; };
  var span = function (years, vals, pre) { var h = years.filter(function (y, i) { return has(vals[i]); }); return h.length ? (pre || '') + h[0] + '–' + (pre || '') + h[h.length - 1] : ''; };
  var chg = function (a, b) { var n = Math.round((b / a - 1) * 100); return (n < 0 ? '−' : '+') + Math.abs(n) + '%'; };
  var src = function (text, url) { return '<p class="src">Source: ' + (url ? '<a href="' + esc(url) + '">' + esc(text) + '</a>' : esc(text)) + '. Read ' + esc(d.checked) + '.</p>'; };
  // A tile is [value, label, colour]; a missing figure is left out, never shown as zero.
  var kpi = function (v, fmt, label, color) { return has(v) ? [fmt(v), label, color] : null; };
  var kpis = function (list) {
    var tiles = list.filter(Boolean), h = tiles.map(function (k) { return '<div class="kpi ' + k[2] + '"><div class="v">' + esc(k[0]) + '</div><div class="lb">' + esc(k[1]) + '</div></div>'; }).join('');
    return h ? '<div class="kg" style="--per:' + perRow(tiles.length) + '">' + h + '</div>' : '';
  };
  // Tiles per row, so two rows come out near-equal rather than full plus a stub.
  function perRow(n) { return n > 6 ? Math.ceil(n / 2) : n; }
  // A half-width chart left alone on its row takes the whole row.
  function even(el) {
    el.querySelectorAll('.grid').forEach(function (g) {
      var open = null;
      Array.prototype.forEach.call(g.children, function (c) {
        if (c.classList.contains('full')) { if (open) open.classList.add('full'); open = null; }
        else open = open ? null : c;
      });
      if (open) open.classList.add('full');
    });
  }

  // ----------------------------------------------------------------- charts
  var charts = [], n = 0;
  var SERIES = [P.red, P.bay, P.berk, P.tint.red, P.tint.bay, P.tint.berk];
  // Same six, same order, as "Where the money goes" on the Haverhill page.
  var SPEND = ['#14558F', '#A81733', '#388557', '#7EA2C1', '#CF7F8F', '#92BCA3'];
  /* o: {title, note, labels, series:[{label,data,color}], type, stacked, full, fmt, source} */
  function chart(o) {
    var rows = o.series.filter(function (s) { return s.data.some(has); });
    if (!rows.length) return '';
    var id = 'c' + (++n), fmt = o.fmt || f.num;
    charts.push({id: id, o: o, rows: rows, fmt: fmt});
    var tbl = '<details><summary>Table</summary><div class="scroll"><table><tr><th>' + (o.x || 'Year') + '</th>' +
      rows.map(function (s) { return '<th>' + esc(s.label) + '</th>'; }).join('') + '</tr>' +
      o.labels.map(function (y, i) { return '<tr><td>' + esc(y) + '</td>' + rows.map(function (s) { return '<td>' + show(s.data[i], fmt) + '</td>'; }).join('') + '</tr>'; }).join('') +
      '</table></div></details>';
    return '<div class="card' + (o.full ? ' full' : '') + '"><h3>' + esc(o.title) + '</h3>' + (o.note ? '<p class="cs">' + esc(o.note) + '</p>' : '') +
      '<div class="plot"><canvas id="' + id + '" role="img" aria-label="' + esc(o.title) + '"></canvas></div>' + tbl + (o.source || '') + '</div>';
  }
  function draw(c) {
    var type = c.o.type || 'line', xt = {maxRotation: 0, autoSkip: !c.o.x};
    // a period goes on two lines, so all three fit a phone
    if (c.o.x) xt.callback = function (v) { var p = this.getLabelForValue(v).split('–'); return [p[0] + '–', p[1]]; };
    new Chart(document.getElementById(c.id), {
      type: type,
      data: {labels: c.o.labels, datasets: c.rows.map(function (s, i) {
        var col = s.color || SERIES[i];
        return (s.type || type) === 'line'   // a series may be a line across bars
          ? {type: 'line', order: s.type ? -1 : 0, label: s.label, data: s.data,borderColor: col, backgroundColor: col, borderWidth: 2, pointRadius: s.type ? 0 : 3, pointHoverRadius: 6, borderDash: s.dash || []}
          : {label: s.label, data: s.data, backgroundColor: col, borderColor: '#fff', borderWidth: c.o.stacked ? {top: 2} : 0, borderRadius: c.o.stacked ? 0 : 4};
      })},
      options: {responsive: true, maintainAspectRatio: false, interaction: {mode: 'index', intersect: false},
        plugins: {legend: {display: c.o.series.length > 1, position: 'top', labels: {boxWidth: 12}},
          tooltip: {callbacks: {label: function (t) { return t.dataset.label + ': ' + show(t.raw, c.fmt); }}}},
        scales: {y: {beginAtZero: true, stacked: !!c.o.stacked, grid: {color: P.grid}, ticks: {callback: function (v) { return c.fmt(v); }}},
          x: {stacked: !!c.o.stacked, grid: {display: false}, ticks: xt}}}
    });
  }
  var S = function (label, data, color, dash) { return {label: label, data: data, color: color, dash: dash}; };
  var grid = function (a) { var h = a.join(''); return h ? '<div class="grid">' + h + '</div>' : '<p class="note">No figures published for this town.</p>'; };
  var town = d.town;
  var DLS = 'https://dls-gw.dor.state.ma.us/reports/rdPage.aspx?rdReport=';
  var cherrySrc = function () { return src('MA Division of Local Services cherry sheets', DLS + 'CherrySheets.CSbyProgMunis.cs_prog_munis'); };
  var aidYears = Object.keys(d.aid.receipts).map(Number).sort();
  var aid = function (k) { return aidYears.map(function (y) { return has(d.aid[k][y]) ? d.aid[k][y] : null; }); };

  // MLS PIN holds little of the market in some towns (mostly far west and the islands).
  var allSales = ['sf', 'co', 'mf'].reduce(function (sum, t) { return sum + Object.keys(d.home.sales[t]).reduce(function (a, y) { return a + d.home.sales[t][y].count; }, 0); }, 0);
  var thinSales = allSales < 100;

  // The page's written pieces. Every number in them comes from the town's file.
  var finding = function (t) { return t ? '<div class="co red"><strong>Key finding:</strong> ' + esc(t) + '</div>' : ''; };
  var cant = function (t) { return '<div class="co blue"><strong>What this can\'t show:</strong> ' + esc(t) + '</div>'; };
  var card = function (title, note, head, rows, source) {
    return '<div class="card full"><h3>' + esc(title) + '</h3>' + (note ? '<p class="cs">' + esc(note) + '</p>' : '') + '<div class="scroll"><table><tr>' +
      head.map(function (h) { return '<th>' + esc(h) + '</th>'; }).join('') + '</tr>' +
      rows.map(function (r) { return '<tr>' + r.map(function (c) { return '<td>' + esc(c) + '</td>'; }).join('') + '</tr>'; }).join('') + '</table></div>' + (source || '') + '</div>';
  };
  var rose = function (a, b) { return b >= a ? 'rose' : 'fell'; };
  var mainDistrict = d.schools && d.schools.districts.length ? d.schools.districts[0] : null;

  // The Comptroller's payments, the statewide shelter figures and so on share these.
  function lineItems(years, s, fy) {
    var names = [['Education', 'Education'], ['Public safety', 'Public Safety'], ['Fixed costs (employee benefits)', 'Fixed Costs'], ['Debt service', 'Debt Service'], ['Intergovernmental assessments', 'Intergov Assessments'],
      ['Public works', 'Public Works'], ['General government', 'General Government'], ['Culture and recreation', 'Culture and Recreation'], ['Human services', 'Human Services'], ['Other', 'Other Expenditures'], ['Total', 'Total Expenditures']];
    if (!has(at(years, s['Total Expenditures'], 2015)) || !fy || fy <= 2015) return '';
    return card('Major line items, FY2015 vs FY' + fy, 'General fund, not adjusted for inflation.', ['Line item', 'FY2015', 'FY' + fy, 'Change', '%'], names.map(function (n) {
      var a = at(years, s[n[1]], 2015) || 0, b = at(years, s[n[1]], fy) || 0;
      return [n[0], f.m(a), f.m(b), (b >= a ? '+' : '−') + f.m(Math.abs(b - a)), a ? chg(a, b) : 'n/a'];
    }), src('MA Division of Local Services, Schedule A general fund', DLS + 'ScheduleA.GeneralFund'));
  }

  // ------------------------------------------------------------------- tabs
  function budgetTab() {
    var b = d.budget, years = b.years, s = b.spending, total = s['Total Expenditures'], p = d.payroll;
    var keep = [['Education', 'Education'], ['Public safety', 'Public Safety'], ['Fixed costs (employee benefits)', 'Fixed Costs'], ['Public works', 'Public Works'], ['Debt service', 'Debt Service']];
    var other = total.map(function (v, i) { return has(v) ? v - keep.reduce(function (a, k) { return a + (s[k[1]][i] || 0); }, 0) : null; });
    var t = last(years, total), fy = t[1], base = at(years, total, 2015);
    var edu = at(years, s.Education, fy), edu0 = at(years, s.Education, 2015);
    var debt = at(years, s['Debt Service'], fy), debt0 = at(years, s['Debt Service'], fy - 1);
    var finding = '';
    if (base && t[0]) {
      var up = t[0] - base, eduUp = edu - edu0;
      finding = '<div class="co red"><strong>Key finding:</strong> ' + esc(town) + '\'s general fund spending ' + (up >= 0 ? 'rose ' : 'fell ') + Math.abs(Math.round(up / base * 100)) +
        '% from ' + f.m(base) + ' in FY2015 to ' + f.m(t[0]) + ' in FY' + fy + '.' +
        (up > 0 && eduUp > 0 && eduUp <= up ? ' Schools took ' + f.m(eduUp) + ' of the ' + f.m(up) + ' increase.' : '') + '</div>';
    }
    var missing = years.filter(function (y, i) { return !has(total[i]); });
    var sal = last(p.years, p.salaries), emp = last(p.years, p.employees), sal0 = at(p.years, p.salaries, 2015), emp0 = at(p.years, p.employees, 2023);
    var ps = src('MA Division of Local Services, Schedule A personnel expenditures, as filed by the town', DLS + 'ScheduleA.PesonnelExpenditures.PersonnelExpenditures');
    var late = t[1] && t[1] < 2025 ? '<div class="co blue">The newest spending report on file with the state for ' + esc(town) + ' is fiscal ' + t[1] + '. Ask your town when the later ones will be filed.</div>' : '';

    return finding + late + kpis([
      kpi(t[0], f.m, 'General fund spending ' + f.fy(fy), 'red'),
      base && t[0] ? [chg(base, t[0]), 'Since FY2015', 'blue'] : null,
      edu ? [f.m(edu), 'Schools ' + f.fy(fy) + ', ' + Math.round(edu / t[0] * 100) + '% of all spending', 'green'] : null,
      debt || debt0 ? [f.m(debt || 0), 'Debt service ' + f.fy(fy) + (has(debt0) ? ' (was ' + f.m(debt0) + ')' : ''), 'amber'] : null
    ]) + grid([chart({
      title: 'Where the money goes, ' + span(years, total, 'FY') + (t[0] >= 1e6 ? ' ($M)' : ''), full: true, labels: years.map(String), type: 'bar', stacked: true, fmt: f.usd,
      note: 'General fund spending by function. Hover a year for the breakdown; click a category in the legend to hide or show it.' +
        (missing.length ? ' No spending report is on file for fiscal ' + missing.join(', ') + ': a gap is a missing report, not zero spending.' : ''),
      source: src('MA Division of Local Services, Schedule A general fund, as filed by the town', DLS + 'ScheduleA.GeneralFund'),
      series: keep.map(function (k, i) { return S(k[0], s[k[1]], SPEND[i]); }).concat([S('Everything else', other, SPEND[5])])
    }), lineItems(years, s, fy)]) + cant('These are general fund dollars only, not water, sewer or other enterprise funds.') + kpis([
      kpi(sal[0], f.m, 'Salaries & wages ' + f.fy(sal[1]), 'red'),
      sal0 && sal[0] ? [chg(sal0, sal[0]), 'Salaries since FY2015', 'blue'] : null,
      emp[0] ? [f.int(emp[0]), 'Employees reported ' + f.fy(emp[1]), 'amber'] : null,
      emp0 && emp[0] && emp[1] > 2023 ? [f.int(emp0) + ' → ' + f.int(emp[0]), 'Employees, FY23 to ' + f.fy(emp[1]), 'green'] : null
    ]) + grid([
      chart({title: 'Total salaries & wages, ' + span(p.years, p.salaries, 'FY'), note: 'As reported to the state.', labels: p.years.map(String), fmt: f.usd, source: ps, series: [S('Salaries', p.salaries, P.red)]}),
      chart({title: 'Employees reported, ' + span(p.years, p.employees, 'FY'), note: 'Head count, as reported to the state.', labels: p.years.map(String), fmt: f.int, source: ps, series: [S('Employees', p.employees, P.bay)]})
    ]) + cant('The state report gives town-wide totals only, not salaries by department or by person.');
  }

  function debtTab() {
    var debt = d.debt, free = d.free_cash, stab = d.stabilization;
    var dt = last(debt.years, debt.total), pc = last(debt.years, debt.per_capita), ev = last(debt.years, debt.pct_eqv);
    var fc = last(free.years, free.amount), sb = last(stab.years, stab.total);
    var dsrc = src('MA Division of Local Services, long-term debt report', DLS + 'dashboard.cat_6_reports.longtermdebt351');
    var fsrc = src('MA Division of Local Services, certified free cash', DLS + 'Dashboard.Cat_1_Reports.CertifiedFreeCashBudget351');
    var ssrc = src('MA Division of Local Services, stabilization funds', DLS + 'Dashboard.Cat_1_Reports.StablPerBudget351');
    var was = at(debt.years, debt.total, debt.years[0]);
    var finding = has(dt[0]) ? '<div class="co red"><strong>Key finding:</strong> ' + esc(town) + ' owed ' + f.m(dt[0]) + ' in long-term debt in FY' + dt[1] +
      (has(pc[0]) ? ', ' + f.usdFull(pc[0]) + ' for every resident' : '') + (was && debt.years[0] !== dt[1] ? '. In FY' + debt.years[0] + ' it was ' + f.m(was) : '') + '.</div>' : '';
    var y = function (o) { return o.years.map(String); };
    return finding + kpis([
      kpi(dt[0], f.m, 'Long-term debt FY' + dt[1], 'red'),
      kpi(pc[0], f.usdFull, 'Debt per resident FY' + pc[1], 'blue'),
      kpi(ev[0], f.pct, 'Debt as a share of property value FY' + ev[1], 'amber'),
      kpi(fc[0], f.m, 'Free cash certified for FY' + fc[1], 'green'),
      kpi(sb[0], f.m, 'Rainy-day funds FY' + sb[1], 'blue')
    ]) + '<p class="note">A missing year means the state had no figure for ' + esc(town) + ' when this page was built.</p>' + grid([
      chart({title: 'Long-term debt still owed', note: 'At the end of each fiscal year.', labels: y(debt), type: 'bar', fmt: f.usd, source: dsrc, series: [S('Debt owed', debt.total, P.red)]}),
      chart({title: 'Debt per resident', labels: y(debt), type: 'bar', fmt: f.usd, source: dsrc, series: [S('Per resident', debt.per_capita, P.bay)]}),
      chart({title: 'Share of the budget that goes to debt payments', note: 'General fund principal and interest.', labels: y(debt), fmt: f.pct, source: dsrc, series: [S('Debt payments', debt.pct_budget, P.red)]}),
      chart({title: 'Free cash', note: 'Money left over from past years that the state has certified the town may spend.', labels: y(free), type: 'bar', fmt: f.usd, source: fsrc, series: [S('Free cash', free.amount, P.berk)]}),
      chart({title: 'Rainy-day (stabilization) funds', note: 'Savings set aside, general and for named purposes.' + (function () {
        var short = stab.years.filter(function (yr, i) { return !has(stab.total[i]) && (has(stab.general[i]) || has(stab.special[i])); });
        return short.length ? ' The state has only part of the figure for FY' + short.join(', FY') + ', so those bars are incomplete and are not a drop.' : '';
      })(),labels: y(stab), type: 'bar', stacked: true, fmt: f.usd, source: ssrc, series: [S('General', stab.general, P.bay), S('Named purposes', stab.special, P.berk)]})
    ]);
  }

  // Every Proposition 2½ question the state has on record for the town.
  function voteBlock() {
    var v = d.votes, s = src('MA Division of Local Services, Proposition 2½ override, debt exclusion and capital exclusion votes', DLS + 'Votes.Prop2_5.OverrideUnderride');
    var head = '<h2>Votes to raise (or cut) your taxes</h2><p class="note">An override raises the tax limit for good. A debt exclusion raises it until a loan is paid off. A capital exclusion raises it for one year. An underride lowers it for good.</p>';
    if (!v.length) return head + '<div class="card"><p>The state\'s database lists no such vote for ' + esc(town) + '.</p>' + s + '</div>';
    var won = v.filter(function (r) { return r.win; }).length;
    var perm = v.filter(function (r) { return r.kind === 'Override' && r.win; });
    return head + kpis([
      [f.int(v.length), 'Questions put to voters', 'blue'],
      [f.int(won), 'Passed', 'red'],
      perm.length ? [f.m(perm.reduce(function (a, r) { return a + (r.amount || 0); }, 0)), 'Added for good by ' + perm.length + ' passed override' + (perm.length > 1 ? 's' : ''), 'amber'] : null
    ]) + '<div class="card full"><h3>Every vote on record</h3><div class="scroll"><table class="words"><tr><th>Date</th><th>Type</th><th>For what</th><th>Result</th><th>Yes–No</th><th>Amount</th></tr>' +
      v.map(function (r) {
        return '<tr><td>' + esc(r.date) + '</td><td>' + esc(r.kind) + '</td><td>' + esc(r.desc) + '</td><td>' + (r.win ? 'Passed' : 'Failed') + '</td><td>' +
          (has(r.yes) && has(r.no) ? f.int(r.yes) + '–' + f.int(r.no) : 'n/a') + '</td><td>' + (has(r.amount) ? f.usdFull(r.amount) : 'not listed') + '</td></tr>';
      }).join('') + '</table></div><p class="cs">The state lists no dollar amount for debt exclusions.</p>' + s + '</div>';
  }

  function crimeTab() {
    var c = d.crime;
    if (!c) return '<p class="note">The FBI\'s Massachusetts agency list has no police department for ' + esc(town) + ', so it has no town crime rate to show.</p>';
    var y = c.years.map(String);
    var s = src('FBI Crime Data Explorer, sum of monthly rates per 100,000 people', 'https://cde.ucr.cjis.gov/');
    var gaps = c.years.filter(function (yr, i) { return !has(c.violent.town[i]); });
    var v = last(c.years, c.violent.town), p = last(c.years, c.property.town);
    var first = c.violent.town[0], small = d.population && d.population < 5000;
    var lead = has(first) && v[1] > c.years[0] ? town + '\'s violent crime rate ' + rose(first, v[0]) + ' from ' + f.int(first) + ' offenses per 100,000 people in ' + c.years[0] + ' to ' + f.int(v[0]) + ' in ' + v[1] +
      '. Massachusetts stood at ' + f.int(at(c.years, c.violent.ma, v[1])) + '.' + (small ? ' In a town this small a few offenses move the rate a lot.' : '') : '';
    var cnt = c.counts, officers = c.officers;
    var rows = [['Violent crime', 'violent'], ['Homicide', 'homicide'], ['Rape', 'rape'], ['Robbery', 'robbery'], ['Aggravated assault', 'agg_assault'], ['Property crime', 'property'], ['Burglary', 'burglary'], ['Larceny-theft', 'larceny'], ['Motor vehicle theft', 'mvt']];
    var y1 = v[1], y0 = c.years[0];
    var table = y1 && cnt ? card('Offenses reported, ' + y0 + ' vs ' + y1, 'Counts, not rates. n/a means the department did not report the full year.', ['Offense', String(y0), String(y1)],
      rows.map(function (r) { return [r[0], show(at(c.years, cnt[r[1]], y0), f.int), show(at(c.years, cnt[r[1]], y1), f.int)]; }), s) : '';
    var more = grid([
      chart({title: 'Aggravated assault per 100,000 people', note: town + ' Police Department vs. Massachusetts.', labels: y, fmt: f.num, source: s, series: [S(town, c.agg_assault.town), S('Massachusetts', c.agg_assault.ma, P.bay, [6, 4])]}),
      c.cleared.violent ? chart({title: 'Share of reported violent crimes cleared', note: 'Cleared means an arrest or another closing the FBI accepts.', labels: y, fmt: f.share, source: s, series: [S(town, c.cleared.violent.town), S('Massachusetts', c.cleared.violent.ma, P.bay, [6, 4])]}) : '',
      c.cleared.property ? chart({title: 'Share of reported property crimes cleared', labels: y, fmt: f.share, source: s, series: [S(town, c.cleared.property.town), S('Massachusetts', c.cleared.property.ma, P.bay, [6, 4])]}) : '',
      chart({title: 'Sworn police officers', note: 'As reported to the FBI each year.', labels: y, type: 'bar', fmt: f.int, source: s, series: [S('Officers', officers, P.bay)]}),
      table
    ]) + cant('Reported crime only. A sharp drop or jump can come from how offenses were recorded, so ask the department before citing one.');
    return finding(lead) + kpis([
      kpi(v[0], f.int, 'Violent crime per 100K, ' + v[1], 'red'),
      v[1] ? kpi(at(c.years, c.violent.ma, v[1]), f.int, 'Massachusetts, ' + v[1], 'blue') : null,
      kpi(p[0], f.int, 'Property crime per 100K, ' + p[1], 'green'),
      p[1] ? kpi(at(c.years, c.property.ma, p[1]), f.int, 'Massachusetts property crime, ' + p[1], 'amber') : null
    ]) + (gaps.length ? '<p class="note">No town figure for ' + gaps.join(', ') + ': the department did not report all 12 months.</p>' : '') + grid(
      [['violent', 'Violent crime per 100,000 people'], ['property', 'Property crime per 100,000 people']].map(function (k) {
        return chart({title: k[1] + ', ' + span(c.years, c[k[0]].ma), note: town + ' Police Department vs. Massachusetts.', labels: y, fmt: f.num, source: s,
          series: [S(town, c[k[0]].town), S('Massachusetts', c[k[0]].ma, P.bay, [6, 4])]});
      })) + more;
  }

  function homeTab() {
    var h = d.home, years = Object.keys(h.sales.sf).map(Number).sort(), now = years[years.length - 1];
    var partial = now === +d.checked.slice(0, 4);   // January to March the newest year shown is complete
    var labels = years.map(function (y) { return y === now && partial ? y + ' YTD' : String(y); });
    var col = function (t, k) { return years.map(function (y) { var c = h.sales[t][y]; return c ? c[k] : null; }); };
    var mls = src('MLS PIN closed sales');
    var full = partial ? now - 1 : now;   // newest complete year
    var aff = h.affordability, a = aff[aff.length - 1], ay = aff.map(function (x) { return String(x.year); });
    var aSrc = src('MLS PIN; Census ACS 5-year household income; Freddie Mac 30-year rate');
    var med = function (t, label, color) { var c = h.sales[t][now]; return c ? kpi(c.median_price, f.usd, label + ', median ' + now + (partial ? ' to date' : ''), color) : null; };
    var sold = ['sf', 'co', 'mf'].reduce(function (sum, t) { return sum + (h.sales[t][now] ? h.sales[t][now].count : 0); }, 0);
    var none = function (t) { return years.every(function (y) { return !(h.sales[t][y] && h.sales[t][y].median_price); }); };
    var why = [];
    if (none('co')) why.push('No condo price is shown: no year had ' + h.min_sales + ' or more condo sales.');
    if (none('mf')) why.push('No multi-family price is shown: no year had ' + h.min_sales + ' or more multi-family sales.');
    if (none('sf')) why.push('No single-family price is shown: no year had ' + h.min_sales + ' or more sales.');
    else if (!(h.sales.sf[now] && h.sales.sf[now].median_price)) why.push('No ' + now + ' single-family price' + (partial ? ' yet' : '') + ': fewer than ' + h.min_sales + ' sales' + (partial ? ' so far.' : '.'));
    if (!aff.length) why.push('No affordability chart: it needs a year with both a median single-family price and a Census household income.');

    var p0 = h.sales.sf[2015] && h.sales.sf[2015].median_price, p1 = h.sales.sf[full] && h.sales.sf[full].median_price;
    var lead = p0 && p1 && !thinSales ? finding('The median single-family sale price in ' + town + ' ' + rose(p0, p1) + ' from ' + f.usd(p0) + ' in 2015 to ' + f.usd(p1) + ' in ' + full + ', ' + chg(p0, p1) + '.' +
      (a ? ' In ' + a.year + ' buying the median home took an income of about ' + f.usd(a.income_needed) + ', against a median household income of ' + f.usd(a.household_income) + '.' : '')) : '';

    return lead + (why.length ? '<div class="co blue">' + esc(why.join(' ')) + '</div>' : '') + (thinSales ? '<div class="co red">MLS PIN shows only ' + f.int(allSales) + ' closed sales in ' + esc(town) + ' since ' + years[0] + '. Treat these prices as a partial picture of the market.</div>' : '') + kpis([med('sf', 'Single family', 'blue'), med('co', 'Condo', 'green'), med('mf', 'Multi-family', 'red'), [f.int(sold), 'Homes sold ' + now + (partial ? ' to date' : ''), 'amber']]) +
      '<p class="note">' + (partial ? now + ' runs from January 1 to ' + esc(d.checked) + '. ' : '') + 'No median is shown for a year with fewer than ' + h.min_sales + ' sales.</p>' + grid([
      chart({title: 'Median sale price by type', note: 'Closed sales each calendar year.', labels: labels, fmt: f.usd, source: mls, series: [S('Single family', col('sf', 'median_price')), S('Condo', col('co', 'median_price')), S('Multi-family', col('mf', 'median_price'))]}),
      chart({title: 'Single family: ' + town + ' vs Massachusetts', note: 'Median closed sale price each calendar year.', labels: labels, fmt: f.usd, source: mls, series: [S(town, col('sf', 'median_price')), S('Massachusetts', years.map(function (y) { return h.state_sf_median[y] || null; }), P.bay, [6, 4])]}),
      chart({title: 'Homes sold each year, by type', note: 'Count of closed sales.', labels: labels, type: 'bar', stacked: true, fmt: f.int, source: mls, series: [S('Single family', col('sf', 'count')), S('Condo', col('co', 'count')), S('Multi-family', col('mf', 'count'))]}),
      chart({title: 'Days on market, single family', note: 'Average days from listing to sale.', labels: labels, fmt: f.num, source: mls, series: [S('Days', col('sf', 'avg_dom'))]})
    ]) + (a ? kpis([
      [f.usd(a.income_needed), 'Income needed, ' + a.year, 'red'],
      [f.usd(a.household_income), 'Median household income, ' + a.year, 'blue'],
      [(a.price / a.household_income).toFixed(1), 'Price-to-income, ' + a.year, 'amber']
    ]) + grid([
      chart({title: 'Income needed to buy the median single family vs what households earn', note: 'Needed: 20% down, 30-year loan at that year\'s average rate, payment at 28% of income.', labels: ay, fmt: f.usd, source: aSrc,
        series: [S('Income needed', aff.map(function (x) { return x.income_needed; })), S('Median household income', aff.map(function (x) { return x.household_income; }), P.bay)]}),
      chart({title: 'Median single-family price ÷ median household income', note: 'How many years of a typical household\'s gross income one home costs.', labels: ay, fmt: f.num, source: aSrc,
        series: [S('Price-to-income', aff.map(function (x) { return Math.round(x.price / x.household_income * 10) / 10; }))]})
    ]) : '');
  }

  function waterTab() {
    var w = d.water;
    var ws = src('MassDEP performance standards for public water suppliers, as of ' + w.as_of, w.url);
    if (!w.suppliers.length) return '<div class="card"><p>MassDEP\'s table lists no public water supplier based in ' + esc(town) + '. A town served by a neighboring district or a regional authority has no row of its own.</p>' + ws + '</div>';
    var reporting = w.suppliers.filter(function (s) { return s.rgpcd.some(has); });
    var blank = w.suppliers.filter(function (s) { return !s.rgpcd.some(has); }).map(function (s) { return s.name; });
    var one = reporting.length === 1 ? last(w.years, reporting[0].rgpcd) : null;
    var lead = one ? finding(reporting[0].name + ' homes used ' + f.int(one[0]) + ' gallons per resident per day in ' + one[1] + ', ' + (one[0] > w.standard ? 'above' : one[0] < w.standard ? 'below' : 'at') + ' the state standard of ' + w.standard + '.') : '';
    // Water per resident against English learners, both as 2020 = 100: a head count the water system misses shows up here.
    var versus = '';
    if (one && mainDistrict && mainDistrict.name === town) {
      var base = at(w.years, reporting[0].rgpcd, 2020), el0 = mainDistrict.el[2020];
      if (base && el0) versus = grid([chart({title: 'English learners vs water per resident (2020 = 100)', full: true, labels: w.years.map(String), fmt: f.int, source: src('MassDEP; MA Department of Elementary and Secondary Education', w.url),
        note: 'MassDEP divides home water by the population the system reports serving. If that count misses residents, water per resident rises. Two lines moving together do not prove it.',
        series: [S('English learners in ' + mainDistrict.name + ' schools', w.years.map(function (yr) { var v = mainDistrict.el[yr]; return has(v) ? Math.round(v / el0 * 100) : null; })), S('Water per resident', w.years.map(function (yr) { var v = at(w.years, reporting[0].rgpcd, yr); return has(v) ? Math.round(v / base * 100) : null; }), P.bay)]})]);
    }
    return lead + reporting.map(function (s) {
      var l = last(w.years, s.rgpcd), first = w.years.filter(function (y, i) { return has(s.rgpcd[i]); })[0];
      return kpis([
        kpi(l[0], f.int, 'Gallons per resident, ' + l[1], 'blue'),
        first !== l[1] ? [f.int(at(w.years, s.rgpcd, first)) + ' → ' + f.int(l[0]), s.name + ', ' + first + ' to ' + l[1], 'green'] : null,
        [f.int(w.standard), 'State standard', 'amber']
      ]) + grid([chart({title: s.name + ': home water use per resident, ' + span(w.years, s.rgpcd), full: true, note: 'Residential gallons per capita per day. State standard dashed blue.',
        labels: w.years.map(String), fmt: f.num, source: ws, series: [S(s.name, s.rgpcd), S('State standard', w.years.map(function () { return w.standard; }), P.bay, [6, 4])]})]);
    }).join('') + versus + (blank.length ? '<div class="card"><p>MassDEP publishes no household water-use figure for ' + esc(blank.join(', ')) + '.</p>' + ws + '</div>' : '') +
      cant('These are home use per resident the system says it serves. They say nothing about leaks, business use or private wells.');
  }

  function shelterTab() {
    var sh = d.shelter;
    var ea = sh.spending_actual_m.ea_line_7004_0101, hb = sh.spending_actual_m.homebase_7004_0108, fy = Object.keys(ea);
    var full = fy.filter(function (k) { return k.indexOf('ytd') < 0; }).pop();
    var ms = sh.median_stay_days, md = Object.keys(ms);
    var mil = function (v) { return '$' + v.toFixed(1) + 'M'; };
    var cthru = src('CTHRU, state comptroller spending', 'https://cthru.data.socrata.com/');
    // The town's own counts, from the reports that still listed every town.
    var st = d.shelter_town, day = function (x) { var p = x.split('-'); return ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][p[1] - 1] + ' ' + p[0]; };
    var n = st.families.length, any = st.families.some(Boolean), dates = st.dates.map(day);
    var reports = '<p class="src">Source: bi-weekly shelter reports to the Legislature, town appendix: ' + st.sources.map(function (u, i) { return '<a href="' + esc(u) + '">' + esc(dates[i]) + '</a>'; }).join(', ') + '. Read ' + esc(d.checked) + '.</p>';
    var mine = finding(any ? 'The state\'s reports put ' + f.int(st.families[0]) + ' families in shelter in ' + town + ' in ' + dates[0] + ' and ' + f.int(st.families[n - 1]) + ' in ' + dates[n - 1] + ', the last report that listed towns.' :
        'None of these five reports, ' + dates[0] + ' to ' + dates[n - 1] + ', listed a family in shelter in ' + town + '.') +
      (any ? grid([chart({title: 'Families in state shelter in ' + town, note: 'Families placed in shelters, hotels or motels in town. The state stopped listing towns after ' + dates[n - 1] + '.', labels: dates, type: 'bar', fmt: f.int, source: reports, series: [S('Families', st.families, P.red)]}),
        st.families[0] ? chart({title: 'Town vs state (first report = 100)', labels: dates, fmt: f.int, source: reports, series: [S(town, st.families.map(function (v) { return Math.round(v / st.families[0] * 100); })), S('Massachusetts', st.state.map(function (v) { return v ? Math.round(v / st.state[0] * 100) : null; }), P.bay, [6, 4])]}) : '']) : reports);

    var wk = sh.weekly_cost_per_family, hs = sh.homeless_students, years = Object.keys(hs).filter(function (k) { return k !== 'source'; });
    var share = fy.map(function (k) { return hb[k] / (ea[k] + hb[k]); });
    var orgs = d.checkbook.shelter_orgs;
    var extra = grid([
      chart({title: 'HomeBASE\'s share of state shelter spending', note: 'HomeBASE moves families into rentals; they leave the shelter count but still live somewhere.', labels: fy.map(function (k) { return k.replace('_ytd', ' YTD'); }), fmt: f.share, source: cthru, series: [S('HomeBASE share', share, P.berk)]}),
      chart({title: 'Homeless students in Massachusetts public schools', labels: years, type: 'bar', stacked: false, fmt: f.int, source: src('MA Department of Elementary and Secondary Education, McKinney-Vento counts', 'https://www.doe.mass.edu/sfs/mv/'),
        series: [S('All homeless students', years.map(function (k) { return hs[k].total; }), P.red), S('In shelters', years.map(function (k) { return hs[k].shelters; }), P.bay), S('In hotels or motels', years.map(function (k) { return hs[k].hotels; }), P.berk)]}),
      card('Weekly state cost per shelter family', 'Statewide average.', ['Report date', 'Weekly cost per family'], Object.keys(wk).map(function (k) { return [k, f.usdFull(wk[k])]; }), src('A&F and EOHLC emergency assistance reports')),
      orgs.length ? card('Shelter money paid to organizations with a ' + town + ' mailing address, FY' + d.checkbook.fy, 'A mailing address is where the check goes, not where the shelters are. Payments to private individuals are not listed.', ['Organization', 'Paid'],
        orgs.map(function (r) { return [r[0], f.usdFull(r[1])]; }), src('CTHRU, state comptroller payments, shelter accounts', 'https://cthru.data.socrata.com/')) : '<div class="card"><p>No state shelter account paid an organization with a ' + esc(town) + ' mailing address in FY' + d.checkbook.fy + '.</p></div>'
    ]);
    return mine + '<h2>The statewide system</h2><div class="co blue">The figures below are for all of Massachusetts, not ' + esc(town) + '.</div>' + kpis([
      kpi(ea[full], mil, 'State emergency shelter spending ' + full, 'red'),
      kpi(hb[full], mil, 'State HomeBASE spending ' + full, 'green'),
      [f.int(ms[md[md.length - 1]]), 'Median days in state shelter, ' + md[md.length - 1], 'amber']
    ]) + grid([
      chart({title: 'State spending: emergency shelter vs HomeBASE ($M)', note: 'Actual spending, statewide. The newest year is year to date.', labels: fy.map(function (k) { return k.replace('_ytd', ' YTD'); }), type: 'bar', fmt: function (v) { return '$' + v + 'M'; }, source: cthru,
        series: [S('Emergency shelter', fy.map(function (k) { return ea[k]; })), S('HomeBASE rehousing', fy.map(function (k) { return hb[k]; }), P.bay)]}),
      chart({title: 'Median stay in state shelter, days', note: 'Families in emergency shelter on each report date, statewide.', labels: md, fmt: f.int, source: src('EOHLC and A&F emergency assistance reports'), series: [S('Days', md.map(function (k) { return ms[k]; }))]})
    ]) + extra + cant('No report since September 2025 gives a count by town, and none gives the town a family moves to.');
  }

  // One tile per program. The programs overlap, so they are never added together.
  function assistTab() {
    var a = d.assistance, dta = a.dta;
    var from = function (text, url) { return '<p class="src">Source: <a href="' + esc(url) + '">' + esc(text) + '</a>. Read ' + esc(a.read) + '.</p>'; };
    var roll = function (key, label, color) {
      var v = dta[key], hidden = v[1] && !v[0];
      return [hidden ? 'Hidden' : f.int(v[0]) + (v[1] ? '+' : ''), label, color];
    };
    var est = function (v, label, color) { return [f.int(v[0]), label + ' (margin of error ±' + f.int(v[1]) + ')', color]; };
    var month = a.month.split(' ')[0], h = a.history;
    var trend = function (key, name, color, full) {
      var years = h.years;
      return chart({title: name + ', each ' + month + ', ' + years[0] + '–' + years[years.length - 1], full: full, labels: years.map(String), fmt: f.int,
        note: 'People. Where the state hid a ZIP code\'s count under 11, the figure is a floor. Program rules changed over these years, so a rise or fall is not only a change in need.',
        source: from('MA Department of Transitional Assistance, annual caseload summary reports and the ' + a.month + ' report', 'https://www.mass.gov/lists/department-of-transitional-assistance-caseload-by-zip-code-reports'),
        series: [S('People', h[key], color)]});
    };
    var census = function (rows, title, label, color) {
      return chart({title: title, x: 'Period', labels: a.periods, fmt: f.int,
        note: 'Three separate five-year averages. Margins of error: ' + rows.map(function (v) { return '±' + f.int(v[1]); }).join(', ') + '. A difference smaller than these may be noise.',
        source: from('U.S. Census Bureau, American Community Survey five-year estimates', 'https://data.census.gov/'),
        series: [S(label, rows.map(function (v) { return v[0]; }), color)]});
    };
    return '<div class="co red"><strong>Read before quoting:</strong> Each program is counted on its own. Do not add them together: the same person can be on more than one.</div>' +
      '<h2>State welfare rolls, ' + esc(a.month) + '</h2>' +
      (dta ? kpis([
        roll('SNAP', 'People on SNAP (food stamps)', 'red'),
        roll('TAFDC', 'People on TAFDC: cash aid to families with children', 'blue'),
        roll('EAEDC', 'People on EAEDC: cash aid to the elderly, disabled and children', 'green')
      ]) + '<div class="co blue">Counts everyone who received benefits at any point in the month, by the city or town the state has on file. The state hides counts under 11 in a ZIP code: a + means at least that many, and "Hidden" means every count was under 11. Some small towns are missing from the state\'s file, so this figure may include neighbors who share a mailing address.</div>'
        : '<div class="co blue">The state\'s file lists no row for ' + esc(town) + '. Its residents are probably filed under a neighboring town\'s name, so there is no figure to show. That is not zero.</div>') +
      from('MA Department of Transitional Assistance, caseload by ZIP code report, ' + a.month, a.report) +
      (h ? grid([trend('SNAP', 'SNAP', P.red, true), trend('TAFDC', 'TAFDC cash aid', P.bay), trend('EAEDC', 'EAEDC cash aid', P.berk)]) : '') +
      '<h2>Census survey, ' + esc(a.acs) + '</h2>' + kpis([
        est(a.medicaid, 'People on MassHealth (Medicaid) or similar coverage', 'amber'),
        est(a.ssi_households, 'Households receiving SSI (Supplemental Security Income)', 'blue')
      ]) + '<div class="co blue">Survey estimates averaged over five years, not head counts. They cover a different period than the state rolls above, so do not compare the two.</div>' +
      from('U.S. Census Bureau, American Community Survey five-year estimates, tables C27007 and B19056', 'https://data.census.gov/') +
      grid([census(a.medicaid_history, 'MassHealth (Medicaid) or similar coverage, people', 'People', P.bay), census(a.ssi_history, 'Households receiving SSI', 'Households', P.red)]);
  }

  // District against state, or teachers against students, each starting at 100.
  function rebase(vals) { var b = vals.filter(has)[0]; return vals.map(function (v) { return has(v) && b ? Math.round(v / b * 100) : null; }); }
  function indexed(title, key, dist, years, lab, source) {
    var pick = function (o) { return years.map(function (y) { return has(o[key][y]) ? o[key][y] : null; }); };
    if (!pick(dist).some(has)) return '';
    var from = years.filter(function (y) { return has(dist[key][y]); })[0];
    return chart({title: title + ' (' + (from - 1) + '-' + String(from).slice(2) + ' = 100)', labels: lab, fmt: f.int, source: source, series: [S(dist.name, rebase(pick(dist))), S('Massachusetts', rebase(pick(d.schools.state)), P.bay, [6, 4])]});
  }
  function pair(title, dist, years, lab, source) {
    var pick = function (k) { return years.map(function (y) { return has(dist[k][y]) ? dist[k][y] : null; }); };
    if (!pick('teachers').some(has)) return '';
    return chart({title: title + ' (first year shown = 100)', labels: lab, fmt: f.int, source: source, series: [S('Teachers', rebase(pick('teachers'))), S('Students', rebase(pick('enrollment')), P.bay)]});
  }

  function schoolTab() {
    var sc = d.schools;
    if (!sc || !sc.districts.length) return '<p class="note">The state lists no home school district for this town.</p>';
    var dese = src('MA Department of Elementary and Secondary Education', 'https://educationtocareer.data.mass.gov/');
    var years = []; for (var y = 2017; y <= sc.sy; y++) years.push(y);
    var yr = function (y) { return (y - 1) + '-' + String(y).slice(2); };
    var lab = years.map(yr);
    var pick = function (o, k) { return years.map(function (y) { return has(o[k][y]) ? o[k][y] : null; }); };
    var reasons = Object.keys(sc.where_residents_go).sort(function (a, b) { return sc.where_residents_go[b] - sc.where_residents_go[a]; });
    var total = reasons.reduce(function (a, r) { return a + sc.where_residents_go[r]; }, 0);
    var d0 = sc.districts[0], en = last(years, pick(d0, 'enrollment')), gr = last(years, pick(d0, 'grad')), pp = last(years, pick(d0, 'per_pupil'));
    var html = kpis([
      [f.int(total), 'Public school students from ' + town + ', ' + yr(sc.sy), 'red'],
      en[1] ? [f.int(en[0]), d0.name + ' enrollment ' + yr(en[1]), 'green'] : null,
      gr[1] ? [f.share(gr[0]), 'Four-year graduation rate, ' + gr[1], 'blue'] : null,
      pp[1] ? [f.usdFull(pp[0]), 'In-district spending per pupil, ' + pp[1], 'amber'] : null
    ]) + grid(['<div class="card full"><h3>Where public school students from ' + esc(town) + ' go</h3><table><tr><th>How they enroll, ' + yr(sc.sy) + '</th><th>Students</th></tr>' +
      reasons.map(function (r) { return '<tr><td>' + esc(r) + '</td><td>' + f.int(sc.where_residents_go[r]) + '</td></tr>'; }).join('') + '</table>' + dese + '</div>']);
    sc.districts.forEach(function (dist) {
      var both = function (title, note, k, fmt) {
        return pick(dist, k).some(has) ? chart({title: title, note: note, labels: lab, fmt: fmt, source: dese, series: [S(dist.name, pick(dist, k)), S('Massachusetts', pick(sc.state, k), P.bay, [6, 4])]}) : '';
      };
      var gaps = [];
      if (!pick(dist, 'grad').some(has) && dist.grades_to && dist.grades_to < 12) gaps.push('No graduation rate: this district ends at grade ' + dist.grades_to + '.');
      if (!pick(dist, 'ela').some(has)) gaps.push('The state publishes no grades 3–8 MCAS results for this district.');
      html += '<h2>' + esc(dist.name) + ' district</h2><p class="note">' + f.int(dist.residents) + ' students from ' + esc(town) + ' attend as residents. Figures below cover the whole district.' + (gaps.length ? ' ' + esc(gaps.join(' ')) : '') + '</p>' + grid([
        chart({title: 'Enrollment', note: 'Students each October.', labels: lab, type: 'bar', fmt: f.int, source: dese, series: [S('Students', pick(dist, 'enrollment'), P.bay)]}),
        chart({title: 'Teachers', note: 'Full-time equivalent.', labels: lab, type: 'bar', fmt: f.num, source: dese, series: [S('Teachers', pick(dist, 'teachers'), P.bay)]}),
        both('MCAS English, grades 3–8: met or exceeded expectations', 'Spring tests by school year. No MCAS in 2020.', 'ela', f.share),
        both('MCAS math, grades 3–8: met or exceeded expectations', 'Spring tests by school year. No MCAS in 2020.', 'math', f.share),
        both('Four-year graduation rate', 'Cohort graduating that spring.', 'grad', f.share),
        both('Chronically absent students', 'Missed 10% or more of days enrolled, end of year.', 'chronic', f.share),
        both('In-district spending per pupil', 'What the district spends on each student it educates itself.', 'per_pupil', f.usd),
        both('Students per teacher', 'Enrollment divided by full-time-equivalent teachers.', 'stu_per_teacher', f.num),
        chart({title: 'Students by language', note: 'First language not English, and students still learning English.', labels: lab, fmt: f.int, source: dese, series: [S('First language not English', pick(dist, 'flne')), S('English learners', pick(dist, 'el'), P.bay)]}),
        indexed('First language not English vs the state', 'flne', dist, years, lab, dese),
        pair('Teachers vs students', dist, years, lab, dese),
        chart({title: 'Students with disabilities, share of enrollment', labels: lab, fmt: f.share, source: dese, series: [S(dist.name, pick(dist, 'swd_pct')), S('Massachusetts', pick(sc.state, 'swd_pct'), P.bay, [6, 4])]}),
        pick(dist, 'nss_actual').some(has) ? chart({title: 'School spending vs the state\'s required minimum', note: 'Net school spending. Below the required line is below what state law asks. The state\'s open data for this district stops at ' + yr(Math.max.apply(null, Object.keys(dist.nss_actual).map(Number))) + '.', labels: lab, fmt: f.usd, source: dese,
          series: [S('Actually spent', pick(dist, 'nss_actual'), P.berk), S('Required minimum', pick(dist, 'nss_required'), P.bay, [6, 4])]}) : ''
      ]);
    });

    var res = sc.residents, sy = Object.keys(res['Resident/Member'] || {}).sort(), series = function (k) { return sy.map(function (y) { return res[k] ? res[k][y] || 0 : 0; }); };
    var main = sc.districts[0], f0 = main.flne[sc.sy - 5], f1 = main.flne[sc.sy], e0 = main.enrollment[sc.sy - 5], e1 = main.enrollment[sc.sy];
    var lead = f0 && f1 && e0 && e1 ? 'In ' + main.name + ' schools, students whose first language isn\'t English ' + rose(f0, f1) + ' from ' + f.int(f0) + ' to ' + f.int(f1) + ' between ' + yr(sc.sy - 5) + ' and ' + yr(sc.sy) + ', while total enrollment ' + rose(e0, e1) + ' from ' + f.int(e0) + ' to ' + f.int(e1) + '.' : '';
    var away = grid([chart({title: town + ' students attending charter and school choice schools', note: 'Resident students, each October.', full: true, labels: sy.map(function (y) { return yr(+y); }), fmt: f.int, source: dese,
      series: [S('Charter schools', series('Charter School')), S('School choice', series('School Choice Program'), P.bay)]})]);
    return finding(lead) + html + away + cant('Language and English-learner status say nothing about immigration status or arrival date.');
  }

  function aidTab() {
    var y = aidYears[aidYears.length - 1], labels = aidYears.map(String);
    var now = function (k) { return d.aid[k][y] || null; }, base = d.aid.receipts[2015];
    var b = d.budget, rv = b.revenue;
    var rest = rv['Total Revenues'].map(function (v, i) { return has(v) ? v - (rv.Taxes[i] || 0) - (rv['State Revenue'][i] || 0) : null; });
    var reg = d.regions || [], blank = function (k) { return !aid(k).some(Boolean); }, why = [];
    if (blank('chapter70') && reg.length) why.push(town + '\'s own cherry sheet shows no Chapter 70 school aid. The state puts it on the regional school district\'s sheet, shown below.');
    if (blank('charter_tuition') && blank('choice_tuition')) why.push('No charter school or school choice tuition is charged on ' + town + '\'s own cherry sheet' + (reg.length ? '; a regional district is charged for its own grades, shown below.' : '.'));
    var dash = function (v) { return has(v) ? f.usdFull(v) : 'none listed'; };
    var regional = reg.length ? '<div class="card full"><h3>Regional school districts: what is on their own cherry sheets, FY' + reg[0].fy + '</h3><p class="cs">Each figure covers the whole district and all its member towns, not ' + esc(town) + ' alone. Estimates.</p><div class="scroll"><table><tr><th>District</th><th>Chapter 70 aid</th><th>Transportation aid</th><th>Charter tuition charged</th><th>School choice charged</th></tr>' +
      reg.map(function (r) { return '<tr><td><a href="' + esc(r.url) + '">' + esc(r.name) + '</a></td><td>' + dash(r.chapter70) + '</td><td>' + dash(r.transportation) + '</td><td>' + dash(r.charter_charged) + '</td><td>' + dash(r.choice_charged) + '</td></tr>'; }).join('') +
      '</table></div>' + src('MA Division of Local Services, regional school cherry sheet estimates', reg[0].url) + '</div>' : '';

    var a0 = d.aid.receipts[2015], a1 = now('receipts');
    var lead = a0 && a1 ? finding('State aid on ' + town + '\'s cherry sheet ' + rose(a0, a1) + ' from ' + f.m(a0) + ' in FY2015 to ' + f.m(a1) + ' in FY' + y + ', before the state\'s charges.') : '';

    return lead + (why.length ? '<div class="co blue">' + esc(why.join(' ')) + '</div>' : '') + kpis([
      kpi(now('receipts'), f.m, 'Total aid ' + f.fy(y), 'blue'),
      kpi(now('chapter70'), f.m, 'Chapter 70 ' + f.fy(y), 'red'),
      kpi(now('ugga'), f.m, 'Unrestricted local aid ' + f.fy(y), 'green'),
      base && now('receipts') ? [(now('receipts') / base).toFixed(1) + '×', 'Total aid since FY15', 'amber'] : null
    ]) + grid([
      chart({title: 'State aid to ' + town + ', ' + span(aidYears, aid('receipts'), 'FY'), full: true, note: 'Cherry sheet receipts. The newest two years are estimates, not year-end payments.', labels: labels, fmt: f.usd, source: cherrySrc(),
        series: [S('Total aid', aid('receipts'), P.bay), S('Chapter 70', aid('chapter70'), P.red), S('Unrestricted local aid', aid('ugga'), P.berk)]}),
      chart({title: 'Where general fund revenue comes from, ' + span(b.years, rv['Total Revenues'], 'FY'), note: 'As reported to the state.', labels: b.years.map(String), type: 'bar', stacked: true, fmt: f.usd,
        source: src('MA Division of Local Services, Schedule A general fund, as filed by the town', DLS + 'ScheduleA.GeneralFund'),
        series: [S('Local taxes', rv.Taxes, P.red), S('State revenue', rv['State Revenue'], P.bay), S('Other', rest, P.berk)]}),
      chart({title: 'Cherry sheet aid and charges', note: 'What the state sends, and what it charges against it.', labels: labels, fmt: f.usd, source: cherrySrc(), series: [S('Aid to the town', aid('receipts'), P.bay), S('Charged back', aid('charges'), P.red)]}),
      chart({title: 'Tuition charged to ' + town, note: 'Charter school and school choice sending tuition.', labels: labels, fmt: f.usd, source: cherrySrc(), series: [S('Charter schools', aid('charter_tuition')), S('School choice', aid('choice_tuition'), P.bay)]}),
      regional
    ]) + checkbook() + aidMore() + cant('Cherry sheet figures for the newest two years are estimates. The state checkbook records when money was sent, so the two do not match year by year.');
  }

  // What the Comptroller actually paid the town last year.
  function checkbook() {
    var c = d.checkbook;
    if (!c.total) return '<div class="card"><p>The state checkbook shows no payment under the name of ' + esc(town) + ' in FY' + c.fy + '.</p></div>';
    var rows = c.top.map(function (r) { return [r[0], f.usdFull(r[1])]; }).concat(c.other ? [['Everything else', f.usdFull(c.other)]] : []).concat([['Total', f.usdFull(c.total)]]);
    return grid([card('What the state\'s checkbook paid ' + town + ', FY' + c.fy, 'Includes grants and one-time money, not only the cherry sheet.', ['Account', 'Paid'], rows, src('CTHRU, state comptroller payments', 'https://cthru.data.socrata.com/'))]);
  }

  function aidMore() {
    var y = aidYears[aidYears.length - 1], base = 2015, labels = aidYears.map(String), rec = aid('receipts'), chargedAll = aid('charges');
    var net = rec.map(function (v, i) { return has(v) ? v - (chargedAll[i] || 0) : null; });
    var now = at(aidYears, net, y);
    var names = Object.keys(d.charges).filter(function (k) { return !/^(Sub-Total|Total)/.test(k) && (d.charges[k][base] || d.charges[k][y]); });
    var rows = names.map(function (k) { return [k, f.usdFull(d.charges[k][base] || 0), f.usdFull(d.charges[k][y] || 0)]; });
    var b = d.budget, rv = b.revenue;
    var pct = function (part) { return rv['Total Revenues'].map(function (t, i) { return t && has(rv[part][i]) ? rv[part][i] / t : null; }); };
    return (now && d.population ? kpis([[f.m(now), 'State aid kept after charges, ' + f.fy(y), 'green'], [f.usdFull(now / d.population), 'Kept per resident, ' + f.fy(y), 'blue']]) : '') + grid([
      chart({title: 'State aid kept vs charged back', note: 'Cherry sheet receipts minus cherry sheet charges.', labels: labels, type: 'bar', stacked: true, fmt: f.usd, source: cherrySrc(), series: [S('Kept', net, P.berk), S('Charged back', chargedAll, P.red)]}),
      chart({title: 'Share of general fund revenue from the state and from local taxes', labels: b.years.map(String), fmt: f.share, source: src('MA Division of Local Services, Schedule A general fund revenues', DLS + 'ScheduleA.GeneralFund'), series: [S('Local taxes', pct('Taxes'), P.red), S('State revenue', pct('State Revenue'), P.bay)]}),
      rows.length ? card('What the state charges back, FY' + base + ' vs FY' + y, '', ['Charge', 'FY' + base, 'FY' + y], rows, cherrySrc()) : ''
    ]);
  }

  function pensionTab() {
    var p = d.pension, o = d.opeb, html = '';
    if (p) {
      html += kpis([
        [f.pct(p.funded_pct), 'Funded, valuation ' + p.valuation_date, 'green'],
        kpi(p.return_assumption_pct, f.pct, 'Assumed investment return', 'blue'),
        kpi(p.full_funding_fy, String, 'Year the schedule pays off the gap', 'amber')
      ]) + '<div class="card"><p>' + esc(p.system) + ' retirement system.' + (p.own ? '' : ' ' + esc(town) + ' belongs to this county or regional system: every pension figure and chart here covers all of its members, not ' + esc(town) + ' alone.') + '</p>' +
        src('PERAC, funded ratios', 'https://www.mass.gov/info-details/funded-ratios') + (p.membership_url ? src('PERAC appropriation letter listing member towns', p.membership_url) : '') + '</div>' + billBlock() + pensionCharts(p);
    } else html += '<p class="note">We could not confirm which retirement system covers this town.</p>';
    html += '<h2>Retiree health care</h2>';
    var os = src('PERAC OPEB summary report, May 2026', 'https://www.mass.gov/info-details/opeb-summary-reports');
    if (o && o.no_plan) html += '<div class="card"><p>PERAC lists ' + esc(town) + ' among the entities with no retiree health plan.</p>' + os + '</div>';
    else if (o) {
      html += kpis([
        kpi(o.total_liability, f.m, 'Retiree health liability, measured ' + o.measured, 'red'),
        kpi(o.assets, f.m, 'Assets set aside', 'blue'),
        kpi(o.funded_pct, f.pct, 'Funded', 'green')
      ]);
      var was = o.prior;
      html += was ? grid([chart({title: 'Retiree health: what is owed and what is set aside', full: true, type: 'bar', fmt: f.usd,
        note: 'The two most recent PERAC reports that list cities and towns (2021 and 2026), by the date each was measured.',
        labels: [was.measured, o.measured], source: os,
        series: [S('Liability', [was.total_liability, o.total_liability], P.red), S('Assets set aside', [was.assets, o.assets], P.bay)]})]) : '<div class="card">' + os + '</div>';
    } else html += '<p class="note">PERAC\'s report has no entry for this town.</p>';
    // The two promises side by side, and the retirement system valuation by valuation.
    var h = p && p.history, ys = h ? Object.keys(h.years).sort() : [], owed = ys.length ? h.years[ys[ys.length - 1]].unfunded : null;
    if (p && owed && o && has(o.net_liability)) html += grid([chart({title: 'Retiree health gap vs the pension gap', full: true, type: 'bar', fmt: f.usd,
      note: (p.own ? '' : 'The pension gap is for the whole ' + p.system + ' system; the health gap is ' + town + ' alone. ') + 'Pension: ' + ys[ys.length - 1] + ' annual report. Health: measured ' + o.measured + '.',
      labels: ['Pension, unfunded', 'Retiree health, unfunded'], source: os, series: [S('Unfunded', [owed, o.net_liability], P.red)]})]);
    if (ys.length) html += grid([card('Retirement system funding, report by report', '', ['Annual report', 'Active', 'Retired', 'Benefits paid', 'Unfunded'],
      ys.map(function (yr) { var r = h.years[yr]; return [yr, show(r.active, f.int), show(r.retired, f.int), show(r.benefits, f.m), show(r.unfunded, f.m)]; }), src('PERAC Annual Reports, 2021–2025', h.url))]);
    html += cant('The retiree health breakdown and the pension split by department are only in ' + town + '\'s audit and the retirement system\'s valuation. The state does not publish them town by town.' +
      (d.pension_bill ? '' : ' So is ' + town + '\'s own yearly pension bill.'));
    var lead = p ? finding('The ' + p.system + ' retirement system was ' + f.pct(p.funded_pct) + ' funded at its ' + p.valuation_date + ' valuation' + (owed ? ', and was ' + f.m(owed) + ' short in PERAC\'s ' + ys[ys.length - 1] + ' report' : '') + '.') : '';
    html = lead + html;
    var old = o && o.measured && +o.measured.split('/').pop() < 24;
    if (old) html += '<p class="note">The newest state summary still uses a valuation dated ' + esc(o.measured) + ' for ' + esc(town) + '.</p>';
    return html;
  }

  // What this town itself is billed, line by line as the county letter prints it.
  function billBlock() {
    var b = d.pension_bill;
    if (!b) return '';
    var source = src('PERAC appropriation letter for FY' + b.fy + ', read from the scanned page', b.url);
    var note = (b.lines.length > 1 ? 'These are the town government\'s own lines.' : 'This is the town government\'s own line.') + ' Housing authorities, water and fire districts and regional school districts are billed separately.' +
      (b.basis === 'paid in two installments' ? ' Amount if paid in two installments.' : '');
    return '<div style="height:12px"></div>' + kpis([[f.usdFull(b.total), town + '\'s own pension bill, FY' + b.fy, 'red'], d.population ? [f.usdFull(b.total / d.population), 'Per resident, FY' + b.fy, 'blue'] : null]) +
      (b.lines.length > 1 ? grid([card('The lines that make up the bill', note, ['Line', 'FY' + b.fy], b.lines.map(function (l) { return [l[0], f.usdFull(l[1])]; }), source)]) :
        '<div class="card" style="margin-bottom:18px"><p>' + esc(note) + '</p>' + source + '</div>');
  }

  // History of the retirement system, from its page in PERAC's annual reports.
  function pensionCharts(p) {
    var h = p.history;
    if (!h) return '';
    var from = src('PERAC Annual Reports, 2021–2025', h.url);
    var ry = Object.keys(h.returns).sort(), yrs = Object.keys(h.years).sort(), fys = Object.keys(h.appropriation).sort();
    var col = function (k) { return yrs.map(function (y) { return h.years[y][k]; }); };
    var line = h.funded;
    var repeats = ' Systems are revalued every year or two, so a figure can repeat.';
    var a = [
      chart({title: 'Funded ratio at each valuation', note: 'Share of promised pensions covered by assets. Read from the line chart in PERAC\'s 2025 annual report, to within about 0.2 points.',
        labels: line.map(function (v) { return String(v[0]); }), fmt: f.pct, source: from, series: [S('Funded', line.map(function (v) { return v[1]; }), P.bay)]}),
      chart({title: 'Investment return each year', note: 'Against the return the system assumes today.', labels: ry, type: 'bar', fmt: f.pct, source: from,
        series: [S('Actual return', ry.map(function (y) { return h.returns[y]; }), P.bay),
          {label: 'Assumed now', data: ry.map(function () { return p.return_assumption_pct; }), color: P.red, type: 'line', dash: [6, 4]}]}),
      chart({title: 'Pension appropriation by fiscal year', note: 'What the system bills its member employers, all of them together.', labels: fys.map(function (y) { return 'FY' + y; }), type: 'bar', fmt: f.usd, source: from,
        series: [S('Appropriation', fys.map(function (y) { return h.appropriation[y]; }), P.red)]}),
      chart({title: 'Members working vs retired', note: 'As printed in each annual report.' + repeats, labels: yrs, fmt: f.int, source: from,
        series: [S('Working', col('active'), P.bay), S('Retired', col('retired'), P.red)]}),
      chart({title: 'Unfunded pension liability', note: 'Promised pensions not yet covered by assets.' + repeats, labels: yrs, type: 'bar', fmt: f.usd, source: from, series: [S('Unfunded', col('unfunded'), P.red)]}),
      chart({title: 'Pension benefits paid', note: 'To retired members.' + repeats, labels: yrs, type: 'bar', fmt: f.usd, source: from, series: [S('Benefits paid', col('benefits'), P.berk)]})
    ].join('');
    return a ? '<div class="grid">' + a + '</div>' : '';
  }

  function taxTab() {
    var t = d.tax, b = t.bill_years.map(String), y = t.years.map(String);
    var bill = src('MA Division of Local Services, average single-family tax bill', DLS + 'AverageSingleTaxBill.SingleFamTaxBill_wRange');
    var levy = src('MA Division of Local Services, levies by class', DLS + 'PropertyTaxInformation.taxlevies.LeviesByClass');
    var bl = last(t.bill_years, t.bill), r = last(t.years, t.res_rate), c = last(t.years, t.com_rate), s = last(t.years, t.cip_pct);
    var lv = d.levy, un = last(lv.years, lv.unused), lsrc = src('MA Division of Local Services, levy limits and unused capacity', DLS + 'Prop2.5.ExcessLevyCapandOverride_MAIN');
    var late = bl[1] && bl[1] < 2027 ? '<div class="co blue">The state had no fiscal 2027 tax figures for ' + esc(town) + ' when this page was built; the newest are fiscal ' + bl[1] + '.</div>' : '';

    return late + kpis([
      kpi(un[0], f.m, 'Unused taxing room under Prop 2½, FY' + un[1], 'amber'),
      kpi(bl[0], f.usdFull, 'Average single-family tax bill FY' + bl[1], 'red'),
      kpi(r[0], f.rate, 'Residential rate per $1,000, FY' + r[1], 'blue'),
      kpi(c[0], f.rate, 'Commercial rate per $1,000, FY' + c[1], 'green'),
      kpi(s[0], f.pct, 'Business and personal property share, FY' + s[1], 'amber')
    ]) + grid([
      chart({title: 'Average single-family tax bill', note: 'Fiscal years start July 1.', labels: b, type: 'bar', fmt: f.usd, source: bill, series: [S('Tax bill', t.bill, P.red)]}),
      chart({title: 'Average single-family assessed value', labels: b, type: 'bar', fmt: f.usd, source: bill, series: [S('Assessed value', t.value, P.bay)]}),
      chart({title: 'Tax rate per $1,000', labels: y, fmt: f.rate, source: src('MA Division of Local Services, tax rates by class', DLS + 'PropertyTaxInformation.taxratesbyclass.taxratesbyclass'), series: [S('Residential', t.res_rate), S('Commercial', t.com_rate)]}),
      chart({title: 'Property tax levy by class', labels: y, type: 'bar', stacked: true, fmt: f.usd, source: levy, series: [S('Residential', t.res_levy), S('Commercial', t.com_levy), S('Industrial', t.ind_levy), S('Personal property', t.pp_levy)]}),
      chart({title: 'Business and personal property share of the levy', labels: y, fmt: f.pct, source: levy, series: [S('Share of levy', t.cip_pct)]}),
      chart({title: 'Unused taxing room', note: 'How much more the town could have taxed that year under Proposition 2½ without a town-wide vote.', labels: lv.years.map(String), type: 'bar', fmt: f.usd, source: lsrc, series: [S('Unused', lv.unused, P.berk)]})
    ]) + voteBlock();
  }

  // Where to check it yourself, and questions this town's own figures raise.
  function recordsTab() {
    var link = function (t, u) { return '<a href="' + esc(u) + '">' + esc(t) + '</a>'; };
    var sources = [
      ['Budget, payroll, tax bills and rates', link('Division of Local Services data', 'https://dls-gw.dor.state.ma.us/reports/rdPage.aspx?rdReport=CommunityPage')],
      ['Debt, free cash, rainy-day funds, override votes', link('Division of Local Services dashboards', 'https://www.mass.gov/info-details/municipal-finance-trend-dashboard-reports')],
      ['State aid and payments', link('Cherry sheets', 'https://www.mass.gov/info-details/cherry-sheet-state-payment-reports') + ' · ' + link('CTHRU state checkbook', 'https://cthru.data.socrata.com/')],
      ['Schools', link('School and district data', 'https://educationtocareer.data.mass.gov/')],
      ['Crime and police staffing', link('FBI Crime Data Explorer', 'https://cde.ucr.cjis.gov/')],
      ['Pensions and retiree health', link('PERAC', 'https://www.mass.gov/orgs/public-employee-retirement-administration-commission')],
      ['Water use', link('MassDEP supplier records', 'https://www.mass.gov/info-details/public-water-supplier-document-search')],
      ['Shelter', link('State shelter data', 'https://www.mass.gov/info-details/emergency-assistance-ea-family-shelter-resources-and-data')],
      ['State assistance', link('DTA caseload reports', 'https://www.mass.gov/lists/department-of-transitional-assistance-caseload-by-zip-code-reports') + ' · ' + link('Census data', 'https://data.census.gov/')]
    ];
    var q = [], b = d.budget, t = last(b.years, b.spending['Total Expenditures']), base = at(b.years, b.spending['Total Expenditures'], 2015);
    if (t[1] && t[1] < 2025) q.push('Why has the town not filed spending after fiscal ' + t[1] + ' with the state?');
    if (base && t[0] > base) q.push('General fund spending rose ' + Math.round((t[0] / base - 1) * 100) + '% from FY2015 to FY' + t[1] + '. Which departments drove it?');
    var debt = last(d.debt.years, d.debt.total), debt0 = d.debt.total.filter(has)[0];
    if (debt[0] > debt0) q.push('Long-term debt went from ' + f.m(debt0) + ' to ' + f.m(debt[0]) + '. What was borrowed for, and what will it cost each year?');
    var fc = last(d.free_cash.years, d.free_cash.amount);
    if (fc[0] > 0) q.push('The state certified ' + f.m(fc[0]) + ' in free cash for FY' + fc[1] + '. What is the plan for it?');
    var ov = d.votes.filter(function (v) { return v.kind === 'Override' && v.win && v.amount; })[0];
    if (ov) q.push('Voters passed a ' + f.m(ov.amount) + ' override on ' + ov.date + ' for "' + ov.desc + '". Where has the money gone?');
    var o = d.opeb;
    if (o && has(o.funded_pct) && o.funded_pct < 20) q.push('Retiree health care is ' + f.pct(o.funded_pct) + ' funded. What is the plan to pay the rest?');
    if (d.pension && d.pension.funded_pct < 80) q.push('The retirement system is ' + f.pct(d.pension.funded_pct) + ' funded. How much will the town\'s yearly payment grow before the gap is paid off?');
    return grid([card('Do your own research', 'Every figure on this page can be checked here.', ['What', 'Where'], [], '').replace('</table>', sources.map(function (r) { return '<tr><td>' + esc(r[0]) + '</td><td>' + r[1] + '</td></tr>'; }).join('') + '</table>'),
      q.length ? '<div class="card full"><h3>Questions to ask at town hall</h3><p class="cs">Each one comes from a figure on this page. A question is not an accusation.</p><ol>' + q.map(function (x) { return '<li>' + esc(x) + '</li>'; }).join('') + '</ol></div>' : '']);
  }

  // ----------------------------------------------------------------- render
  // Ids follow all-things-haverhill.html; Taxes, which it has no tab for, sits second.
  var tabs = [['payroll', 'Payroll &amp; Budget', budgetTab], ['tax', 'Taxes', taxTab], ['debt','Debt &amp; Reserves', debtTab], ['crime', 'Crime', crimeTab],['housing', 'Housing', homeTab], ['water', 'Water', waterTab],
    ['shelter', 'Shelter &amp; HomeBASE', shelterTab], ['assist', 'State Assistance', assistTab], ['schools', 'Schools', schoolTab], ['aid', 'State Aid', aidTab], ['pension', 'Pension', pensionTab], ['records','Records &amp; Questions', recordsTab]];

  var sf = d.home.sales.sf, full = Object.keys(sf).map(Number).sort().reverse().filter(function (y) { return sf[y].median_price; })[0];
  var w0 = d.water.suppliers.length === 1 ? d.water.suppliers[0] : null, wl = w0 ? last(d.water.years, w0.rgpcd) : [null, null];
  var bill = last(d.tax.bill_years, d.tax.bill), sal = last(d.payroll.years, d.payroll.salaries), emp = last(d.payroll.years, d.payroll.employees);
  var ay = aidYears[aidYears.length - 1];
  var owed = last(d.debt.years, d.debt.per_capita);
  var beds = d.shelter_town, md0 = mainDistrict, sy = d.schools && d.schools.sy, l0 = md0 && md0.flne[sy - 5], l1 = md0 && md0.flne[sy];
  var stats = [
    has(owed[0]) ? [f.usdFull(owed[0]), 'Town debt per resident FY' + String(owed[1]).slice(2)] : null,
    [f.int(beds.families[beds.families.length - 1]), 'Shelter families, Sep 2025 (last town count)'],    // 0 is a count: the box never changes places
    l0 && l1 ? [chg(l0, l1), 'Non-English-first students, 5 yrs'] : null,
    wl[0] ? [f.int(wl[0]) + ' gal', 'Home water per resident, ' + wl[1]] : null,
    full && !thinSales ? [f.usd(sf[full].median_price), 'Median single family, ' + full + (full === +d.checked.slice(0, 4) ? ' to date' : '')] : null,
    bill[0] ? [f.usdFull(bill[0]), 'Average tax bill ' + f.fy(bill[1])] : null,
    d.aid.receipts[ay] ? [f.m(d.aid.receipts[ay]), 'State aid ' + f.fy(ay)] : null,
    d.aid.chapter70[ay] ? [f.m(d.aid.chapter70[ay]), 'Chapter 70 ' + f.fy(ay)] : null,
    sal[0] ? [f.m(sal[0]), 'Salaries ' + f.fy(sal[1])] : null,
    emp[0] ? [f.int(emp[0]), 'Employees ' + f.fy(emp[1])] : null,
    d.pension ? [f.pct(d.pension.funded_pct), d.pension.own ? 'Pension funded' : 'County pension funded'] : null
  ].filter(Boolean);

  app.innerHTML = '<header class="hero"><a class="back" href="../">&larr; All towns</a><div class="wrap">' +
    '<h1>All Things ' + esc(town) + '</h1><p class="sub">Payroll, debt, reserves, crime, housing, water use, schools, state aid, taxes and tax votes, from state, FBI and MLS PIN records. Every chart names its source.' +
    (d.full_page ? ' <a href="../../' + esc(d.full_page) + '">Open the full ' + esc(town) + ' dashboard, with written analysis.</a>' : '') + '</p><div class="stats" style="--per:' + perRow(stats.length) + '">' +
    stats.map(function (s) { return '<div class="stat"><b>' + esc(s[0]) + '</b><span>' + esc(s[1]) + '</span></div>'; }).join('') + '</div></div></header>' +
    '<nav role="tablist">' + tabs.map(function (t) { return '<button role="tab" data-t="' + t[0] + '" aria-selected="false">' + t[1] + '</button>'; }).join('') + '</nav><main></main>' +
    '<footer>' + esc(d.county) + ' County. Figures read ' + esc(d.checked) + '. Every figure comes from a public record or MLS PIN. An empty chart or "n/a" means the source published nothing for that year.</footer>';

  var main = app.querySelector('main'), built = {};
  function open(id) {
    var tab = tabs.filter(function (t) { return t[0] === id; })[0] || tabs[0];
    app.querySelectorAll('nav button').forEach(function (b) { b.setAttribute('aria-selected', b.dataset.t === tab[0]); });
    main.querySelectorAll('.tab').forEach(function (s) { s.hidden = s.id !== tab[0]; });
    if (!built[tab[0]]) {
      var from = charts.length, el = document.createElement('section');
      el.className = 'tab'; el.id = tab[0]; el.innerHTML = tab[2](); even(el); main.appendChild(el); built[tab[0]] = 1;
      charts.slice(from).forEach(draw);
    }
  }
  app.querySelector('nav').addEventListener('click', function (e) {
    if (e.target.dataset.t) { history.replaceState(null, '', '#' + e.target.dataset.t); open(e.target.dataset.t); }
  });
  window.addEventListener('hashchange', function () { open(location.hash.slice(1)); });
  open(location.hash.slice(1));
})();
