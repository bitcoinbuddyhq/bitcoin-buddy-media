// every sound cue, read from the same tables the pictures use
import { readFileSync, writeFileSync } from 'node:fs';
import * as T from '../film/timeline.js';
import { FRIENDS, SHEETS } from '../film/s7.js';
import { LINES, LAND } from '../film/s8.js';
T.setVO(JSON.parse(readFileSync(new URL('../film/vo.json', import.meta.url), 'utf8')));
const w = T.word, M = T.MARK, segs = T.segs().map(s => ({ id: s.id, a: s.a, b: s.b, t: s.t, who: s.who, end: s.words.at(-1).e,
  words: s.words })), side = x => +(x / 16).toFixed(2), each = (list, f) => list.map(q => [+f(q).toFixed(3), side(q.px ?? q.x)]);
const o = { segs, ...M, land: w('n7', 2) + .03, gath: w('n7', 13), tower: w('n6', 45) + .12, bonk: w('n6', 48) + .10, rome:
  w('n2', 5) + .05, au: w('n2', 6) + .05, broken: w('b2', 0), too: w('n9b', 9), question: w('b3', 0), asked:
  T.wordEnd('b3', 5) - .03, ans: w('B2', 0), friend: LAND, lines: LINES.map(l => l.slice(0, 2)),
  books: [0, 1, 2].map(i => w('n2', 7) + .06 +
  i * .30) .concat(Array.from({ length: 17 }, (_, q) => w('n2', 9) + .10 + q / 17 * 2.55)), crowd:
  each(FRIENDS, f => w('n7', 25) - .22 + f.d * .034), coins: each(FRIENDS, f => w('n7', 27) + .02 + f.d * .014), flips:
  each(FRIENDS, f => M.warm + f.w), gather: each(FRIENDS, f => f.q), sheets: each(SHEETS, s => s.t) };
writeFileSync(new URL('../build/cues.json', import.meta.url), JSON.stringify(o));
for (const s of segs) console.log(s.id.padEnd(4), s.t.toFixed(2), '→', s.end.toFixed(2), s.words.map(q => q.w)
  .join(' ') .slice(0, 70));
for (const [q, v] of Object.entries(o)) if (typeof v === 'number') process.stdout.write(q + '=' + v.toFixed(3) + ' ');
console.log();
