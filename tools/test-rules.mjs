// ルールが思ったとおりに動くかを、遊ぶ人と同じ立場（鍵なし）で試す。試したデータは最後に管理者として消す。
import { token, api, DBURL } from './fb.mjs';
const B = DBURL + '/koukoku/';
const req = async (m, p, body) => { const r = await fetch(B + p, { method: m, headers: { 'Content-Type': 'application/json' }, body: body === undefined ? undefined : JSON.stringify(body) }); return { s: r.status, t: (await r.text()).slice(0, 160) }; };
const out = []; let bad = 0;
const chk = (name, cond, info) => { out.push((cond ? 'OK ' : 'NG ') + name + (cond ? '' : ' ' + JSON.stringify(info))); if (!cond) bad++; };
const id = 'zzzztest', u = 'testtesttest', G = '0011101112331223342233444', TS = { '.sv': 'timestamp' }, INC = { '.sv': { increment: 1 } };
let r;
try {
  r = await req('PUT', 'p/' + id + '.json', { n: 5, g: G, a: 'テスト', at: TS, c: 0, w: 0 }); chk('問題を出せる', r.s === 200, r);
  r = await req('PUT', 'p/' + id + '.json', { n: 5, g: '0000000000000000000000000', a: 'x', at: TS, c: 0, w: 0 }); chk('出した問題は書きかえられない', r.s !== 200, r);
  r = await req('PUT', 'p/' + id + '/g.json', '1111111111111111111111111'); chk('絵だけの書きかえもできない', r.s !== 200, r);
  r = await req('PUT', 'p/' + id + '/c.json', INC); chk('挑戦の人数を1増やせる', r.s === 200, r);
  r = await req('PUT', 'p/' + id + '/c.json', INC); chk('挑戦の人数をもう1増やせる', r.s === 200 && r.t.trim() === '2', r);
  r = await req('PUT', 'p/' + id + '/c.json', 50); chk('人数を好きな数にはできない', r.s !== 200, r);
  r = await req('PUT', 'p/' + id + '/w.json', INC); chk('正解の人数を1増やせる', r.s === 200, r);
  r = await req('DELETE', 'p/' + id + '.json'); chk('問題は消せない', r.s !== 200, r);
  r = await req('PUT', 'p/zzzzbad1.json', { n: 5, g: '001', a: 'x', at: TS, c: 0, w: 0 }); chk('マスの数が合わない問題は出せない', r.s !== 200, r);
  r = await req('PUT', 'p/zzzzbad2.json', { n: 5, g: G, a: 'x', at: TS, c: 99, w: 0 }); chk('最初から人数が入った問題は出せない', r.s !== 200, r);
  r = await req('PUT', 'p/zzzzbad3/c.json', INC); chk('ない問題の人数は増やせない', r.s !== 200, r);
  r = await req('PUT', 'p/zzzzbad4.json', { n: 5, g: G, a: 'x', at: TS, c: 0, w: 0, z: 1 }); chk('よけいな中身は入れられない', r.s !== 200, r);
  r = await req('PUT', 'p/zzzzbad5.json', { n: 8, g: '0'.repeat(63) + '8', a: 'x', at: TS, c: 0, w: 0 }); chk('色の番号が大きすぎる問題は出せない', r.s !== 200, r);
  r = await req('GET', 'p.json?orderBy="at"&limitToLast=5'); chk('新しい順に読める', r.s === 200, r);
  r = await req('GET', 'p.json?orderBy="c"&limitToLast=5'); chk('人気順に読める', r.s === 200, r);
  r = await req('GET', 'p/' + id + '.json'); chk('1問だけ読める', r.s === 200 && r.t.includes(G), r);
  r = await req('PUT', 'o/o99/c.json', INC); chk('公式の挑戦の人数', r.s === 200, r);
  r = await req('PUT', 'o/o99/c.json', INC); chk('公式の人数2回目', r.s === 200 && r.t.trim() === '2', r);
  r = await req('PUT', 'o/o99/w.json', INC); chk('公式の正解の人数', r.s === 200, r);
  r = await req('PUT', 'o/o99/c.json', 100); chk('公式の人数を好きな数にできない', r.s !== 200, r);
  r = await req('PUT', 'o/xx/c.json', INC); chk('公式でない場所には書けない', r.s !== 200, r);
  r = await req('PUT', 'r/' + id + '/' + u + '.json', { n: 'テスト', t: 5000, k: 1, at: TS }); chk('記録を書ける', r.s === 200, r);
  r = await req('PUT', 'r/' + id + '/' + u + '.json', { n: 'テスト', t: 6000, k: 1, at: TS }); chk('おそい記録では上書きできない', r.s !== 200, r);
  r = await req('PUT', 'r/' + id + '/' + u + '.json', { n: 'テスト', t: 4000, k: 2, at: TS }); chk('速い記録で上書きできる', r.s === 200, r);
  r = await req('PUT', 'r/' + id + '/' + u + '.json', { n: 'テスト', t: 10, k: 2, at: TS }); chk('1秒より速い記録は書けない', r.s !== 200, r);
  r = await req('PUT', 'r/' + id + '/short.json', { n: 'テスト', t: 3000, k: 2, at: TS }); chk('人の番号の形がちがうと書けない', r.s !== 200, r);
  r = await req('GET', 'r/' + id + '.json?orderBy="t"&limitToFirst=50'); chk('ランキングを読める', r.s === 200 && r.t.includes('4000'), r);
  r = await req('GET', 'r/' + id + '/' + u + '.json'); chk('自分の記録を読める', r.s === 200 && r.t.includes('4000'), r);
  r = await req('DELETE', 'r/' + id + '/' + u + '.json'); chk('記録は消せない', r.s !== 200, r);
} catch (e) { chk('試している途中で止まった', false, String(e)); }
try { const tk = await token(); for (const p of ['/koukoku/p/' + id, '/koukoku/o/o99', '/koukoku/r/' + id]) await api('DELETE', p + '.json', undefined, tk); const left = await api('GET', '/koukoku.json?shallow=true', undefined, tk); out.push('片づけ後の中身：' + left.slice(0, 120)); } catch (e) { chk('片づけ', false, String(e)); }
console.log((bad ? '::error::' : '::notice::') + out.join(' ／ '));
if (bad) process.exit(1);
