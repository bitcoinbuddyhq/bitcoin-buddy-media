// One clock for picture and sound. Each row: voice line, first word, last word, time the first word starts.
export const DUR = 90, BPM = 112, BEAT = 60 / BPM, BAR = BEAT * 4;
export const SEG = [
  ['n1', 0, 3, .55], ['n1', 4, 8, 2.15], ['b1', 0, 5, 4.45], ['n2', 0, 3, 6.75], ['n2', 4, 4, 8.0],
  ['B1', 0, 50, 8.75], ['n2', 5, 5, 10.66], ['n2', 6, 6, 11.74], ['n2', 7, 8, 12.80], ['n2', 9, 13, 14.70],
  ['n2', 14, 18, 16.12], ['n3', 0, 3, 18.0], ['B3', 0, 0, 19.45], ['n4', 0, 8, 20.9], ['n4', 9, 13, 24.1],
  ['n4', 14, 16, 25.7], ['n4', 17, 20, 27.15], ['n5', 0, 4, 29.5], ['n5', 5, 11, 31.75], ['n5', 12, 16, 34.6],
  ['n6', 0, 2, 36.6], ['n6', 3, 10, 38.2], ['n6', 11, 16, 40.75], ['n6', 17, 23, 42.86], ['n6', 24, 29, 45.6],
  ['n6', 30, 33, 47.0], ['n6', 34, 42, 48.34], ['n6', 43, 48, 50.7], ['n7', 0, 2, 52.9], ['n7', 3, 11, 54.5],
  ['n7', 12, 20, 57.35], ['n7', 21, 27, 60.2], ['n8', 0, 4, 63.2], ['b2', 0, 2, 66.15], ['n9', 0, 5, 69.0],
  ['n9', 6, 11, 71.9], ['n9b', 0, 9, 75.85], ['b3', 0, 5, 79.7], ['B2', 0, 1, 82.1], ['n10', 0, 1, 84.64],
  ['n10', 2, 10, 86.0],
];
// moments set by the music and the action rather than by a word: picture and sound both read them here
export const at = (bar, beat = 1) => (bar - 1) * BAR + (beat - 1) * BEAT;
export const MARK = { catch: 52.36, paper: at(31), scare: at(31, 3), warm: at(33, 2), beeps: [at(35, 2), at(35, 3), at(35, 4)],
  shot: at(36), shut: at(38, 1.5) };
let VO = null;
export const setVO = v => { VO = v; };
export const word = (id, i) => {
  const s = SEG.find(s => s[0] === id && i >= s[1] && i <= s[2]);
  return s[3] + VO[id].words[i].s - VO[id].words[s[1]].s;
};
export const wordEnd = (id, i) => {
  const s = SEG.find(s => s[0] === id && i >= s[1] && i <= s[2]);
  return s[3] + VO[id].words[i].e - VO[id].words[s[1]].s;
};
export const segs = () => SEG.map(([id, a, b, t]) => ({
  id, a, b, t, who: VO[id].who,
  words: VO[id].words.slice(a, b + 1).map((w, k) => ({ w: w.w, s: word(id, a + k), e: wordEnd(id, a + k) })),
}));
