// 作品を消すため（12/1）：sakasama-drop から koukoku のルールとデータを消す（ほかのゲームの部分はそのまま）
import { token, api } from './fb.mjs';
function strip(s) {
  let o = '', i = 0, q = null;
  while (i < s.length) {
    const c = s[i], n = s[i + 1];
    if (q) { o += c; if (c === '\\') { o += n; i += 2; continue; } if (c === q) q = null; i++; continue; }
    if (c === '"' || c === "'") { q = c; o += c; i++; continue; }
    if (c === '/' && n === '/') { while (i < s.length && s[i] !== '\n') i++; continue; }
    if (c === '/' && n === '*') { i += 2; while (i < s.length && !(s[i] === '*' && s[i + 1] === '/')) i++; i += 2; continue; }
    o += c; i++;
  }
  return o.replace(/,(\s*[}\]])/g, '$1');
}
const tk = await token();
await api('DELETE', '/koukoku.json', undefined, tk);
const left = await api('GET', '/koukoku.json?shallow=true', undefined, tk);
console.log('データ：', left.trim() === 'null' ? '消しました' : '残っています ' + left.slice(0, 100));
const cur = await api('GET', '/.settings/rules.json', undefined, tk);
let obj; try { obj = JSON.parse(cur); } catch (e) { obj = JSON.parse(strip(cur)); }
const keys = Object.keys(obj.rules); const had = 'koukoku' in obj.rules;
delete obj.rules.koukoku;
await api('PUT', '/.settings/rules.json', JSON.stringify(obj, null, 2), tk);
const at = await api('GET', '/.settings/rules.json', undefined, tk);
let after; try { after = JSON.parse(at); } catch (e) { after = JSON.parse(strip(at)); }
const ok = !('koukoku' in after.rules) && Object.keys(after.rules).length === keys.length - (had ? 1 : 0);
console.log(ok ? 'ルール：koukoku を消しました（ほかの ' + Object.keys(after.rules).length + ' 個はそのまま）' : 'ルールの確認が合いません');
if (!ok || left.trim() !== 'null') process.exit(1);
