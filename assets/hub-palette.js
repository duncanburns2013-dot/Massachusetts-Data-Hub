/* hub-palette.js -- the ONE place chart colours come from.
 *
 * hub-theme.css rethemes pages by redefining CSS custom properties, but chart
 * libraries (Chart.js, ApexCharts) take hex strings in JavaScript, so the theme
 * never reaches a chart. Every page hard-coded its own series colours, and
 * rebuilds copied whichever page was nearest: gold, slate, purple, cyan and the
 * TEXT green #2A6B44 (chroma 0.092, reads grey) all ended up as chart marks,
 * and Berkshire Green #388557 almost vanished from the charts.
 *
 * The palette is the three official Massachusetts colours (PLAYBOOK.md s.7),
 * by meaning: cranberry = the subject / the money, Bay Blue = the comparison /
 * the state / water, Berkshire Green = the land / the third series.
 *
 * Validated (dataviz validate_palette.js, light surface, 2026-12-11):
 *   "#14558F,#388557,#A81733"  lightness, chroma, normal-vision, contrast PASS;
 *   CVD WARN: #A81733 vs #388557 deltaE 7.6 (deutan), in the 6-8 band that is
 *   legal ONLY with secondary encoding. So any chart using red AND green must
 *   name each line at its end (or label each bar) and vary width or dash.
 *
 * Gold (#B07C20 / #C98A1E, #EFC66B on the hero) stays as the site's highlight
 * colour for hero figures, tab underlines and accent text (Duncan, 2026-12-11).
 * It is chrome, never a chart series.
 * Cranberry #680A1D is too dark to be a mark (L 0.335): headlines and text only.
 * #2A6B44 is the green for TEXT on light grounds, never a chart mark.
 * Run scripts/check-palette.py after touching any chart.
 */
(function (g) {
  'use strict';
  var HUB_PALETTE = {
    // chart marks, in fixed order: assign by meaning first, else by this order
    bay:   '#14558F',   // Bay Blue       -- state, comparison, water
    red:   '#A81733',   // cranberry mark -- the subject, the money
    berk:  '#388557',   // Berkshire Green -- the land, third series
    series: ['#14558F', '#A81733', '#388557'],
    // A 4th-6th series reuses a hue at 55% (mixed with white): same family,
    // lighter, and a legend or end label carries identity. Hex, so pages that
    // append alpha suffixes (c + 'cc') still work.
    tint: { bay: '#7EA2C1', red: '#CF7F8F', berk: '#92BCA3' },
    // text inks
    cranText: '#680A1D',
    berkText: '#2A6B44',
    ink:      '#0B1113',
    muted:    '#5A6467',
    // ground
    grid:     'rgba(0,0,0,.06)',
    paper:    '#E9EBEA',
    surface:  '#FFFFFF'
  };
  g.HUB_PALETTE = HUB_PALETTE;
})(typeof window !== 'undefined' ? window : this);
