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
    var h = list.filter(Boolean).map(function (k) { return '<div class="kpi ' + k[2] + '"><div class="v">' + esc(k[0]) + '</div><div class="lb">' + esc(k[1]) + '</div></div>'; }).join('');
    return h ? '<div class="kg">' + h + '</div>' : '';
  };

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
    var tbl = '<details><summary>Table</summary><div class="scroll"><table><tr><th>Year</th>' +
      rows.map(function (s) { return '<th>' + esc(s.label) + '</th>'; }).join('') + '</tr>' +
      o.labels.map(function (y, i) { return '<tr><td>' + esc(y) + '</td>' + rows.map(function (s) { return '<td>' + show(s.data[i], fmt) + '</td>'; }).join('') + '</tr>'; }).join('') +
      '</table></div></details>';
    return '<div class="card' + (o.full ? ' full' : '') + '"><h3>' + esc(o.title) + '</h3>' + (o.note ? '<p class="cs">' + esc(o.note) + '</p>' : '') +
      '<div class="plot"><canvas id="' + id + '" role="img" aria-label="' + esc(o.title) + '"></canvas></div>' + tbl + (o.source || '') + '</div>';
  }
  function draw(c) {
    var type = c.o.type || 'line';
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
          x: {stacked: !!c.o.stacked, grid: {display: false}, ticks: {maxRotation: 0, autoSkip: true}}}}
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

    return finding + kpis([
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
    })]) + kpis([
      kpi(sal[0], f.m, 'Salaries & wages ' + f.fy(sal[1]), 'red'),
      sal0 && sal[0] ? [chg(sal0, sal[0]), 'Salaries since FY2015', 'blue'] : null,
      emp[0] ? [f.int(emp[0]), 'Employees reported ' + f.fy(emp[1]), 'amber'] : null,
      emp0 && emp[0] && emp[1] > 2023 ? [f.int(emp0) + ' → ' + f.int(emp[0]), 'Employees, FY23 to ' + f.fy(emp[1]), 'green'] : null
    ]) + grid([
      chart({title: 'Total salaries & wages, ' + span(p.years, p.salaries, 'FY'), note: 'As reported to the state.', labels: p.years.map(String), fmt: f.usd, source: ps, series: [S('Salaries', p.salaries, P.red)]}),
      chart({title: 'Employees reported, ' + span(p.years, p.employees, 'FY'), note: 'Head count, as reported to the state.', labels: p.years.map(String), fmt: f.int, source: ps, series: [S('Employees', p.employees, P.bay)]})
    ]);
  }

  function crimeTab() {
    var c = d.crime;
    if (!c) return '<p class="note">The FBI\'s Massachusetts agency list has no police department for ' + esc(town) + ', so it has no town crime rate to show.</p>';
    var y = c.years.map(String);
    var s = src('FBI Crime Data Explorer, sum of monthly rates per 100,000 people', 'https://cde.ucr.cjis.gov/');
    var gaps = c.years.filter(function (yr, i) { return !has(c.violent.town[i]); });
    var v = last(c.years, c.violent.town), p = last(c.years, c.property.town);
    return kpis([
      kpi(v[0], f.int, 'Violent crime per 100K, ' + v[1], 'red'),
      v[1] ? kpi(at(c.years, c.violent.ma, v[1]), f.int, 'Massachusetts, ' + v[1], 'blue') : null,
      kpi(p[0], f.int, 'Property crime per 100K, ' + p[1], 'green'),
      p[1] ? kpi(at(c.years, c.property.ma, p[1]), f.int, 'Massachusetts property crime, ' + p[1], 'amber') : null
    ]) + (gaps.length ? '<p class="note">No town figure for ' + gaps.join(', ') + ': the department did not report all 12 months.</p>' : '') + grid(
      [['violent', 'Violent crime per 100,000 people'], ['property', 'Property crime per 100,000 people']].map(function (k) {
        return chart({title: k[1] + ', ' + span(c.years, c[k[0]].ma), note: town + ' Police Department vs. Massachusetts.', labels: y, fmt: f.num, source: s,
          series: [S(town, c[k[0]].town), S('Massachusetts', c[k[0]].ma, P.bay, [6, 4])]});
      }));
  }

  function homeTab() {
    var h = d.home, years = Object.keys(h.sales.sf).map(Number).sort(), now = years[years.length - 1];
    var labels = years.map(function (y) { return y === now ? y + ' YTD' : String(y); });
    var col = function (t, k) { return years.map(function (y) { var c = h.sales[t][y]; return c ? c[k] : null; }); };
    var mls = src('MLS PIN closed sales');
    var aff = h.affordability, a = aff[aff.length - 1], ay = aff.map(function (x) { return String(x.year); });
    var aSrc = src('MLS PIN; Census ACS 5-year household income; Freddie Mac 30-year rate');
    var med = function (t, label, color) { var c = h.sales[t][now]; return c ? kpi(c.median_price, f.usd, label + ', median ' + now + ' to date', color) : null; };
    var sold = ['sf', 'co', 'mf'].reduce(function (sum, t) { return sum + (h.sales[t][now] ? h.sales[t][now].count : 0); }, 0);
    return (thinSales ? '<div class="co red">MLS PIN shows only ' + f.int(allSales) + ' closed sales in ' + esc(town) + ' since ' + years[0] + '. Treat these prices as a partial picture of the market.</div>' : '') + kpis([med('sf', 'Single family', 'blue'), med('co', 'Condo', 'green'), med('mf', 'Multi-family', 'red'), [f.int(sold), 'Homes sold ' + now + ' to date', 'amber']]) +
      '<p class="note">' + now + ' runs from January 1 to ' + esc(d.checked) + '. No median is shown for a year with fewer than ' + h.min_sales + ' sales.</p>' + grid([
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
    return reporting.map(function (s) {
      var l = last(w.years, s.rgpcd), first = w.years.filter(function (y, i) { return has(s.rgpcd[i]); })[0];
      return kpis([
        kpi(l[0], f.int, 'Gallons per resident, ' + l[1], 'blue'),
        first !== l[1] ? [f.int(at(w.years, s.rgpcd, first)) + ' → ' + f.int(l[0]), s.name + ', ' + first + ' to ' + l[1], 'green'] : null,
        [f.int(w.standard), 'State standard', 'amber']
      ]) + grid([chart({title: s.name + ': home water use per resident, ' + span(w.years, s.rgpcd), full: true, note: 'Residential gallons per capita per day. State standard dashed blue.',
        labels: w.years.map(String), fmt: f.num, source: ws, series: [S(s.name, s.rgpcd), S('State standard', w.years.map(function () { return w.standard; }), P.bay, [6, 4])]})]);
    }).join('') + (blank.length ? '<div class="card"><p>MassDEP publishes no household water-use figure for ' + esc(blank.join(', ')) + '.</p>' + ws + '</div>' : '');
  }

  function shelterTab() {
    var sh = d.shelter;
    var ea = sh.spending_actual_m.ea_line_7004_0101, hb = sh.spending_actual_m.homebase_7004_0108, fy = Object.keys(ea);
    var full = fy.filter(function (k) { return k.indexOf('ytd') < 0; }).pop();
    var ms = sh.median_stay_days, md = Object.keys(ms);
    var mil = function (v) { return '$' + v.toFixed(1) + 'M'; };
    var cthru = src('CTHRU, state comptroller spending', 'https://cthru.data.socrata.com/');
    return '<div class="co blue">These are Massachusetts figures, not ' + esc(town) + ' figures. The state stopped publishing town counts in its September 18, 2025 report.</div>' + kpis([
      kpi(ea[full], mil, 'State emergency shelter spending ' + full, 'red'),
      kpi(hb[full], mil, 'State HomeBASE spending ' + full, 'green'),
      [f.int(ms[md[md.length - 1]]), 'Median days in state shelter, ' + md[md.length - 1], 'amber']
    ]) + grid([
      chart({title: 'State spending: emergency shelter vs HomeBASE ($M)', note: 'Actual spending, statewide. The newest year is year to date.', labels: fy.map(function (k) { return k.replace('_ytd', ' YTD'); }), type: 'bar', fmt: function (v) { return '$' + v + 'M'; }, source: cthru,
        series: [S('Emergency shelter', fy.map(function (k) { return ea[k]; })), S('HomeBASE rehousing', fy.map(function (k) { return hb[k]; }), P.bay)]}),
      chart({title: 'Median stay in state shelter, days', note: 'Families in emergency shelter on each report date, statewide.', labels: md, fmt: f.int, source: src('EOHLC and A&F emergency assistance reports'), series: [S('Days', md.map(function (k) { return ms[k]; }))]})
    ]);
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
      html += '<h2>' + esc(dist.name) + ' district</h2><p class="note">' + f.int(dist.residents) + ' students from ' + esc(town) + ' attend as residents. Figures below cover the whole district.</p>' + grid([
        chart({title: 'Enrollment', note: 'Students each October.', labels: lab, type: 'bar', fmt: f.int, source: dese, series: [S('Students', pick(dist, 'enrollment'), P.bay)]}),
        chart({title: 'Teachers', note: 'Full-time equivalent.', labels: lab, type: 'bar', fmt: f.num, source: dese, series: [S('Teachers', pick(dist, 'teachers'), P.bay)]}),
        both('MCAS English, grades 3–8: met or exceeded expectations', 'Spring tests by school year. No MCAS in 2020.', 'ela', f.share),
        both('MCAS math, grades 3–8: met or exceeded expectations', 'Spring tests by school year. No MCAS in 2020.', 'math', f.share),
        both('Four-year graduation rate', 'Cohort graduating that spring.', 'grad', f.share),
        both('Chronically absent students', 'Missed 10% or more of days enrolled, end of year.', 'chronic', f.share),
        both('In-district spending per pupil', 'What the district spends on each student it educates itself.', 'per_pupil', f.usd)
      ]);
    });
    return html;
  }

  function aidTab() {
    var y = aidYears[aidYears.length - 1], labels = aidYears.map(String);
    var now = function (k) { return d.aid[k][y] || null; }, base = d.aid.receipts[2015];
    var b = d.budget, rv = b.revenue;
    var rest = rv['Total Revenues'].map(function (v, i) { return has(v) ? v - (rv.Taxes[i] || 0) - (rv['State Revenue'][i] || 0) : null; });
    return kpis([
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
      chart({title: 'Tuition charged to ' + town, note: 'Charter school and school choice sending tuition.', labels: labels, fmt: f.usd, source: cherrySrc(), series: [S('Charter schools', aid('charter_tuition')), S('School choice', aid('choice_tuition'), P.bay)]})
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
        src('PERAC, funded ratios', 'https://www.mass.gov/info-details/funded-ratios') + (p.membership_url ? src('PERAC appropriation letter listing member towns', p.membership_url) : '') + '</div>' + pensionCharts(p);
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
    return html;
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
    return kpis([
      kpi(bl[0], f.usdFull, 'Average single-family tax bill FY' + bl[1], 'red'),
      kpi(r[0], f.rate, 'Residential rate per $1,000, FY' + r[1], 'blue'),
      kpi(c[0], f.rate, 'Commercial rate per $1,000, FY' + c[1], 'green'),
      kpi(s[0], f.pct, 'Business and personal property share, FY' + s[1], 'amber')
    ]) + grid([
      chart({title: 'Average single-family tax bill', note: 'Fiscal years start July 1.', labels: b, type: 'bar', fmt: f.usd, source: bill, series: [S('Tax bill', t.bill, P.red)]}),
      chart({title: 'Average single-family assessed value', labels: b, type: 'bar', fmt: f.usd, source: bill, series: [S('Assessed value', t.value, P.bay)]}),
      chart({title: 'Tax rate per $1,000', labels: y, fmt: f.rate, source: src('MA Division of Local Services, tax rates by class', DLS + 'PropertyTaxInformation.taxratesbyclass.taxratesbyclass'), series: [S('Residential', t.res_rate), S('Commercial', t.com_rate)]}),
      chart({title: 'Property tax levy by class', labels: y, type: 'bar', stacked: true, fmt: f.usd, source: levy, series: [S('Residential', t.res_levy), S('Commercial', t.com_levy), S('Industrial', t.ind_levy), S('Personal property', t.pp_levy)]}),
      chart({title: 'Business and personal property share of the levy', labels: y, fmt: f.pct, source: levy, series: [S('Share of levy', t.cip_pct)]})
    ]);
  }

  // ----------------------------------------------------------------- render
  // Order and ids follow all-things-haverhill.html; Taxes, which it has no tab for, goes last.
  var tabs = [['payroll', 'Payroll &amp; Budget', budgetTab], ['crime', 'Crime', crimeTab], ['housing', 'Housing', homeTab], ['water', 'Water', waterTab],
    ['shelter', 'Shelter &amp; HomeBASE', shelterTab], ['schools', 'Schools', schoolTab], ['aid', 'State Aid', aidTab], ['pension', 'Pension', pensionTab], ['tax', 'Taxes', taxTab]];

  var sf = d.home.sales.sf, full = Object.keys(sf).map(Number).sort().reverse().filter(function (y) { return sf[y].median_price; })[0];
  var w0 = d.water.suppliers.length === 1 ? d.water.suppliers[0] : null, wl = w0 ? last(d.water.years, w0.rgpcd) : [null, null];
  var bill = last(d.tax.bill_years, d.tax.bill), sal = last(d.payroll.years, d.payroll.salaries), emp = last(d.payroll.years, d.payroll.employees);
  var ay = aidYears[aidYears.length - 1];
  var stats = [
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
    '<h1>All Things ' + esc(town) + '</h1><p class="sub">Payroll, crime, housing, water use, schools, state aid and taxes, from state, FBI and MLS PIN records. Every chart names its source.' +
    (d.full_page ? ' <a href="../../' + esc(d.full_page) + '">Open the full ' + esc(town) + ' dashboard, with written analysis.</a>' : '') + '</p><div class="stats">' +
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
      el.className = 'tab'; el.id = tab[0]; el.innerHTML = tab[2](); main.appendChild(el); built[tab[0]] = 1;
      charts.slice(from).forEach(draw);
    }
  }
  app.querySelector('nav').addEventListener('click', function (e) {
    if (e.target.dataset.t) { history.replaceState(null, '', '#' + e.target.dataset.t); open(e.target.dataset.t); }
  });
  window.addEventListener('hashchange', function () { open(location.hash.slice(1)); });
  open(location.hash.slice(1));
})();
