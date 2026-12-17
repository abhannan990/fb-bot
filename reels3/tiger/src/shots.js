// "How the Tiger Tank Actually Worked" — timeline. ?sb=1 = the 12-frame storyboard.
import { SB, initSB } from './sb.js';
const Q = new URLSearchParams(location.search);
export async function init() { await initSB(); }
import { LINES, TOTAL } from './lines.js';
import { CHAPTERS } from './chapters.js';
const SBMODE = Q.has('sb');
// chapter c runs from 3.2 s before its first line (title card in that gap) to the next chapter's start
const chStart = c => c === 1 ? 0 : LINES.find(l => l[0] === c)[1] - 3.2;
export const SHOTS = SBMODE ? SB.map((b, i) => ({ start: i, end: i + 1, build: b }))
  : CHAPTERS.map((b, i) => ({ start: chStart(i + 1), end: i + 1 < CHAPTERS.length ? chStart(i + 2) : TOTAL, build: b }));
export const DURATION = SBMODE ? SB.length : TOTAL, FADES = [], LABELS = [];
const NUM = [["one thousand, three hundred and forty-seven","1,347"],["Fifty-seven tonnes","57 tonnes"],["fifty-seven tonnes","57 tonnes"],["fifty-seven tonne","57-tonne"],["One hundred millimetres","100 mm"],["Eighty millimetres","80 mm"],["Just twenty-five","Just 25 mm"],["Up to two hundred millimetres","Up to 200 mm"],["famous eighty-eight","famous 88 mm"],["six hundred and fifty horsepower","650 horsepower"],["two hundred and fifty-first","251st"],["about seven hundred","about 700"],["about forty-five kilometres an hour","about 45 km/h"],["around thirty-eight","around 38"],["seventy-two and a half centimetres","72.5 cm"],["fifty-two centimetres","52 cm"],["four hundred and ninety-five","495"],["two hundred and ninety thousand Reichsmarks","290,000 Reichsmarks"],["five hundred and forty litres","540 litres"],["about one hundred and ninety-five kilometres","about 195 km"],["about one hundred and ten","about 110 km"],["Tiger one-three-one","Tiger 131"]];
const capText = t => NUM.reduce((a, [f, r]) => a.split(f).join(r), t);
export const CAPTIONS = SBMODE || Q.has('nocap') ? [] : LINES.map(l => [l[1], capText(l[3]), l[2] + 0.3]);
