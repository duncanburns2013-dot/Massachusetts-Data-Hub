// Checks nativityHeadline against the real series, including the two traps that
// broke the hand-written version of this box: a conclusion welded to a sign, and
// the October 2025 CPS gap leaving the newest month uncomparable.
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const src = fs.readFileSync(path.join(HERE, 'fetch-bls-data.js'), 'utf8').split('\r\n').join('\n');

const take = (name) => {
  const start = src.indexOf(`function ${name}`);
  if (start < 0) throw new Error(`${name} not found`);
  const rest = src.slice(start);
  const end = rest.indexOf('\n}\n');
  if (end < 0) throw new Error(`end of ${name} not found`);
  return rest.slice(0, end + 3);
};

const MON = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
const mkey = p => p.year * 100 + p.mon;
const nativityHeadline = eval(
  `(function(){ const MON = ${JSON.stringify(MON)}; const mkey = ${mkey.toString()};
    ${take('nativityHeadline')}
    return nativityHeadline; })()`
);

// Real values from api.bls.gov v1, retrieved 2026-12-02.
// LNU01073395 foreign-born / LNU01073413 native-born civilian labor force, NSA.
// October 2025 is absent in both: the CPS was not conducted that month.
const build = (byYear) => {
  const out = [];
  for (const [y, vals] of Object.entries(byYear)) {
    vals.forEach((v, i) => { if (v != null) out.push({ year: +y, mon: i, value: v }); });
  }
  return out.sort((a, b) => mkey(a) - mkey(b));
};
const FB = build({
  2025: [33307,33241,33719,33004,32706,32572,32066,32239,32073,null,32205,32426],
  2026: [33058,32711,33401,32851,32612,31872,31516,31860,32279,33121],
});
const NB = build({
  2025: [136507,136874,136935,137646,137510,138771,139580,138796,139144,null,139262,138297],
  2026: [136554,137495,136700,136697,137189,138326,138719,138188,138019,137785],
});

let fails = 0;
const check = (name, cond, got) => {
  console.log(`${cond ? 'ok  ' : 'FAIL'}  ${name}${got ? '\n        ' + got : ''}`);
  if (!cond) fails++;
};

// 1. Real data: Sep 2026 is the newest comparable month (Oct 2026 has no year-ago),
//    and foreign-born is UP while native-born is down.
{
  const h = nativityHeadline(FB, NB);
  check('picks Sep 2026, the newest month both series can compare',
    h.cmp.year === 2026 && h.cmp.mon === 8, `cmp = ${MON[h.cmp.mon]} ${h.cmp.year}`);
  check('reads the signs off the data (FB +206, NB -1125)',
    Math.round(h.fbChange) === 206 && Math.round(h.nbChange) === -1125,
    `FB ${h.fbChange}, NB ${h.nbChange}`);
  check('headline states growth, not the old "has stopped growing"',
    /Growing Again/.test(h.head) && !/Stopped Growing/.test(h.head), h.head);
  check('body discloses that the newest print cannot be compared',
    h.body.includes('Oct 2026') && h.body.includes('no year-ago comparison'), h.body);
}

// 2. The trap the old box fell into: when the sign is negative the headline must
//    say so rather than carrying a stale growth claim.
{
  const fbFalling = FB.filter(p => mkey(p) <= 202603);   // ends Apr 2026, FB -153
  const nbFalling = NB.filter(p => mkey(p) <= 202603);
  const h = nativityHeadline(fbFalling, nbFalling);
  check('flips the headline when the year-over-year change is negative',
    Math.round(h.fbChange) === -153 && /Shrinking/.test(h.head),
    `${MON[h.cmp.mon]} ${h.cmp.year}: FB ${h.fbChange} -> "${h.head}"`);
  check('names native-born as the faster decline when it is (-949 vs -153)',
    /Native-Born Faster/.test(h.head), h.head);
}

// 3. No comparable month at all -> null, so the box keeps its placeholder rather
//    than publishing a half-built sentence.
{
  const h = nativityHeadline(FB.filter(p => p.year === 2026), NB.filter(p => p.year === 2026));
  check('returns null when nothing can be compared', h === null, String(h));
}

// 4. When the newest month IS comparable, no disclosure sentence is added.
{
  const fbNoGap = FB.filter(p => mkey(p) <= 202608);
  const nbNoGap = NB.filter(p => mkey(p) <= 202608);
  const h = nativityHeadline(fbNoGap, nbNoGap);
  check('omits the disclosure when the newest month is the compared month',
    mkey(h.latest) === mkey(h.cmp) && !h.body.includes('no year-ago comparison'),
    `cmp = latest = ${MON[h.cmp.mon]} ${h.cmp.year}`);
}

console.log(fails ? `\n${fails} assertion(s) failed` : '\nall assertions passed');
process.exit(fails ? 1 : 0);
