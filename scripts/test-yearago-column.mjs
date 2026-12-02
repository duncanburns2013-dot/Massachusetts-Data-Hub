// Checks yearAgoColumn against the real October-2025 CPS hole.
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const HERE = path.dirname(fileURLToPath(import.meta.url));

const src = fs.readFileSync(path.join(HERE, 'fetch-bls-data.js'), 'utf8')
  .split('\r\n').join('\n');
const start = src.indexOf('function yearAgoColumn');
if (start < 0) throw new Error('yearAgoColumn not found');
// Take up to the first line that is exactly "}" at column 0 after the start.
const rest = src.slice(start);
const end = rest.indexOf('\n}\n');
if (end < 0) throw new Error('could not find end of yearAgoColumn');
const body = rest.slice(0, end + 3);
const yearAgoColumn = eval('(' + body.replace('function yearAgoColumn', 'function') + ')');

const MON = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
const mk = pairs => pairs.map(([y, mo, v]) => ({ year: y, mon: mo, value: v }));
let fails = 0;
const check = (name, cond, got) => {
  console.log(`${cond ? 'ok  ' : 'FAIL'}  ${name}${got ? '  -> ' + got : ''}`);
  if (!cond) fails++;
};

// 1. The real case: latest Oct 2026, Oct 2025 absent, Sep and Nov 2025 present.
{
  const s = () => mk([[2025, 8, 60], [2025, 10, 61], [2026, 8, 65], [2026, 9, 66]]);
  const r = yearAgoColumn([s(), s(), s()], { year: 2026, mon: 9 });
  // Sep and Nov 2025 are equidistant; the earlier one wins, so the window the
  // chart calls "a year" is never shortened.
  check('drifts to the nearest complete month when Oct 2025 is missing',
    r.year === 2025 && r.mon === 8 && r.drifted === true && r.values === '60.0,60.0,60.0',
    `${MON[r.mon]} ${r.year} drifted=${r.drifted} values=${r.values}`);
}

// 2. An exact year-ago month must always win over a nearby one.
{
  const s = () => mk([[2025, 8, 59], [2025, 9, 60], [2025, 10, 61], [2026, 9, 66]]);
  const r = yearAgoColumn([s(), s()], { year: 2026, mon: 9 });
  check('exact month wins', r.mon === 9 && r.year === 2025 && r.drifted === false,
    `${MON[r.mon]} ${r.year} drifted=${r.drifted}`);
}

// 3. A month only some series have must be refused, or bars would compare
//    different months inside one group.
{
  const a = mk([[2025, 9, 60], [2026, 9, 66]]);
  const b = mk([[2026, 9, 66]]);
  const r = yearAgoColumn([a, b], { year: 2026, mon: 9 }, 0);
  check('incomplete column refused', r.missing === true && r.values === 'null,null',
    `missing=${r.missing} values=${r.values}`);
}

// 4. Never drift forward into the latest month, which would compare it to itself.
{
  const s = () => mk([[2026, 8, 65], [2026, 9, 66]]);
  const r = yearAgoColumn([s(), s()], { year: 2026, mon: 9 });
  check('never compares the latest month against itself',
    !(r.year === 2026 && r.mon === 9),
    r.missing ? 'missing' : `${MON[r.mon]} ${r.year}`);
}

// 5. Year boundary: Jan 2026 latest, Jan 2025 missing, Dec 2024 present.
{
  const s = () => mk([[2024, 11, 58], [2026, 0, 64]]);
  const r = yearAgoColumn([s(), s()], { year: 2026, mon: 0 });
  check('crosses the year boundary correctly', r.year === 2024 && r.mon === 11,
    `${MON[r.mon]} ${r.year}`);
}

// 6. Nothing in reach: stays missing rather than reaching years back.
{
  const s = () => mk([[2020, 5, 50], [2026, 9, 66]]);
  const r = yearAgoColumn([s(), s()], { year: 2026, mon: 9 });
  check('gives up rather than reaching years back', r.missing === true,
    `missing=${r.missing}`);
}

console.log(fails ? `\n${fails} assertion(s) failed` : '\nall assertions passed');
process.exit(fails ? 1 : 0);
