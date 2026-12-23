// Writes the caption file next to the video. The storyteller's lines have no name; the characters' lines do.
import { readFileSync, writeFileSync } from 'node:fs';
import * as T from '../film/timeline.js';
T.setVO(JSON.parse(readFileSync(new URL('../film/vo.json', import.meta.url), 'utf8')));
const NAME = { n: '', b: 'FRIEND: ', B: 'BITCOIN FRIEND: ', b2: 'ONE OF THEM: ' }; // b2 is one of the forty friends
const NOTES = [
  { t: 9.3, end: 10.6, text: '[A long lecture on the history of money begins]' },
  { t: 67.95, end: 68.95, text: '[Everyone gets nervous]' },
  { t: 74.4, end: 75.8, text: '[They pose for a group photo]' },
];
const spoken = T.segs().filter(s => s.id !== 'B1').map(s => ({
  t: s.t,
  end: s.words.at(-1).e + .5,
  text: (NAME[s.id] ?? NAME[s.who]) + s.words.map(w => w.w).join(' ').replace('forty', '40'),
}));
const rows = [...spoken, ...NOTES].sort((a, b) => a.t - b.t);
rows.forEach((r, i) => { if (rows[i + 1]) r.end = Math.min(r.end, rows[i + 1].t - .04); });
const two = n => String(n).padStart(2, '0');
const clock = t => {
  const ms = Math.round(t * 1000);
  return `00:${two(Math.floor(ms / 60000))}:${two(Math.floor(ms / 1000) % 60)},${String(ms % 1000).padStart(3, '0')}`;
};
const srt = rows.map((r, i) => `${i + 1}\n${clock(r.t)} --> ${clock(r.end)}\n${r.text}\n`).join('\n');
writeFileSync(new URL('../../bitcoin-buddy-explainer.srt', import.meta.url), srt);
console.log(rows.length, 'captions, shortest', Math.min(...rows.map(r => r.end - r.t)).toFixed(2), 's');
