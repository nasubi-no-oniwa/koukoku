# あの広告で見た！のPV（縦 1080×1920・30コマ）。ゲームの時計を1コマずつ進めて撮る
#   python3 tools/pv.py http://localhost:8765/koukoku/ 出力フォルダ ja
import sys, json, re, time
from playwright.sync_api import sync_playwright
URL, OUT, LANG = sys.argv[1], sys.argv[2], (sys.argv[3] if len(sys.argv) > 3 else 'ja'); FPS = 30
CAP = {'ja': ['広告でよく見る、あのパズル。', '1色に1羽。縦・横の列にも1羽ずつ。', 'となり合うのは、斜めもダメ。', '何秒で解ける？', '自分で描いて、出題できる。', '合言葉とリンクで、友だちに挑戦状。', '公式50問 ＋ みんなの問題', '無料・登録なし'],
       'en': ['That puzzle from the ads.', 'One chick per color, row and column.', 'No touching. Not even diagonally.', 'How fast can you solve it?', 'Draw your own and post it.', 'Share the code. Challenge your friends.', '50 official puzzles + player puzzles', 'Free. No sign-up.']}[LANG]
HELP = """() => {
  const st = document.createElement('style'); st.textContent = '#pvcap{position:fixed;left:14px;right:14px;bottom:26px;z-index:90;text-align:center;font:900 19px/1.4 "Hiragino Maru Gothic ProN","Noto Sans CJK JP","Noto Sans JP",sans-serif;color:#fff;background:#3a2413;border:3px solid #fff;border-radius:16px;padding:10px 8px;box-shadow:0 6px 0 #0003;opacity:0;pointer-events:none}#pvf{position:fixed;left:0;top:0;width:44px;height:44px;margin:-22px 0 0 -22px;border-radius:50%;background:#ffffffaa;border:3px solid #3a2413;box-shadow:0 3px 10px #0005;z-index:95;pointer-events:none;opacity:0}#pvend{position:fixed;inset:0;z-index:99;opacity:0;pointer-events:none;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;background:linear-gradient(#7fcbff,#c8ecff 55%,#fff3c4);font-family:"Hiragino Maru Gothic ProN","Noto Sans CJK JP","Noto Sans JP",sans-serif;color:#3a2413;text-align:center}#toast{display:none!important}';
  document.head.appendChild(st);
  const c = document.createElement('div'); c.id = 'pvcap'; document.body.appendChild(c);
  const f = document.createElement('div'); f.id = 'pvf'; document.body.appendChild(f);
  const e = document.createElement('div'); e.id = 'pvend'; document.body.appendChild(e);
  window.__cap = (t, a) => { c.textContent = t; c.style.opacity = a; };
  window.__fin = (x, y, a, s) => { f.style.transform = 'translate(' + x + 'px,' + y + 'px) scale(' + s + ')'; f.style.opacity = a; };
  window.__ctr = sel => { const r = document.querySelector(sel).getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; };
  window.__pe = (type, x, y) => { const el = document.elementFromPoint(x, y); if (el) el.dispatchEvent(new PointerEvent(type, { bubbles: true, cancelable: true, clientX: x, clientY: y, pointerId: 1 })); };
  window.__end = (h) => { e.innerHTML = h; };
}"""
store = {'p': {}, 'r': {}}
def handle(route):
    req = route.request; path = re.sub(r'\?.*', '', req.url.split('/koukoku/')[1]).replace('.json', ''); parts = [x for x in path.split('/') if x]
    if req.method == 'GET': return route.fulfill(status=200, content_type='application/json', body='null')
    body = json.loads(req.post_data); return route.fulfill(status=200, content_type='application/json', body=json.dumps(body if not isinstance(body, dict) or '.sv' not in body else 1))
with sync_playwright() as p:
    b = p.chromium.launch()
    c = b.new_context(viewport={'width': 405, 'height': 720}, device_scale_factor=8 / 3, has_touch=True, locale='ja-JP' if LANG == 'ja' else 'en-US')
    pg = c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    for pat in ['**/googletagmanager.com/**', '**/nasubi-no-oniwa.github.io/**', '**/nasubi-no-oniwa.com/**', '**/ft-red-default-rtdb**']: pg.route(pat, lambda r: r.abort())
    pg.route('**/sakasama-drop-default-rtdb**', handle)
    pg.add_init_script("try{localStorage.setItem('kk_mute','1');localStorage.setItem('kk_lang','\"%s\"')}catch(e){}" % LANG)
    pg.clock.install(); pg.goto(URL + '?lang=' + LANG); pg.wait_for_timeout(1200); pg.evaluate(HELP)
    pg.clock.pause_at(pg.evaluate("Date.now()") + 50)
    offs = pg.evaluate("window.KK_OFFICIAL.filter(s => s[0] === '5').map(s => s.slice(2))"); G5 = max(offs, key=lambda g: min(g.count(str(k)) for k in range(5)))  # 描いて見せる絵：答えが1つの5×5で、色の広さがそろっているもの
    n = 0; EV = {'piyo': [], 'off': [], 'tap': [], 'paint': [], 'bad': [], 'win': [], 'cap': []}; fx, fy = 330.0, 640.0; capt = ['', 0, 0, 0]  # 文字・始まり・終わり
    def sec(): return n / FPS
    def grab():
        global n
        t, a0, a1 = capt[0], capt[1], capt[2]; al = 0 if not t else max(0, min(1, (n - a0) / 6, (a1 - n) / 6))
        pg.evaluate("a => window.__cap(a[0], a[1])", [t, al]); pg.clock.run_for(int((n + 1) * 1000 / FPS) - int(n * 1000 / FPS)); pg.wait_for_timeout(4)
        pg.screenshot(path='%s/f%04d.jpg' % (OUT, n), type='jpeg', quality=92); n += 1
    def cap(i, dur): capt[0], capt[1], capt[2] = CAP[i], n, n + int(dur * FPS); EV['cap'].append(sec())
    def hold(s):
        for _ in range(int(s * FPS)): grab()
    def move(x, y, fr=7):
        global fx, fy
        sx, sy = fx, fy
        for i in range(1, fr + 1):
            k = i / fr; k = k * k * (3 - 2 * k); fx, fy = sx + (x - sx) * k, sy + (y - sy) * k; pg.evaluate("a => window.__fin(a[0], a[1], 1, 1)", [fx, fy]); grab()
    def press(js, kind='tap'):
        pg.evaluate("a => window.__fin(a[0], a[1], 1, .78)", [fx, fy]); pg.evaluate(js); EV[kind].append(sec()); grab(); pg.evaluate("a => window.__fin(a[0], a[1], 1, 1)", [fx, fy]); grab()
    def tap(sel, kind='tap', fr=7): x, y = pg.evaluate("s => window.__ctr(s)", sel); move(x, y, fr); press("document.querySelector(%s).click()" % json.dumps(sel), kind)
    def cell(bd, i, kind='piyo', fr=6): sel = '#%s .c[data-i="%d"]' % (bd, i); x, y = pg.evaluate("s => window.__ctr(s)", sel); move(x, y, fr); press("window.__pe('pointerdown', %f, %f)" % (x, y), kind)
    # A：タイトル
    pg.evaluate("document.querySelector('#title [data-home], [data-home]').click()"); cap(0, 2.6); hold(2.7)
    tap('#bOff', fr=9); hold(.55); tap('#oGrid button[data-i="12"]', fr=8); hold(.5); tap('#rdGo', fr=8); hold(.7)
    # B：解く（6×6）。1回まちがえてから正解
    sol = pg.evaluate("""()=>{const z=__kk.P.z,n=z.n,g=z.g;let res=null;const cu=[],ku=[],out=[];(function rec(r,prev){if(res)return;if(r===n){res=out.slice();return;}for(let c=0;c<n;c++){if(cu[c]||Math.abs(c-prev)<=1)continue;const k=g[r*n+c];if(ku[k])continue;cu[c]=ku[k]=true;out.push(r*n+c);rec(r+1,c);out.pop();cu[c]=ku[k]=false;}})(0,-9);return res;}""")
    N = 6; last = sol[-1]; prevc = sol[-2] % N; wrong = (N - 1) * N + (prevc + 1 if prevc + 1 < N and (N - 1) * N + prevc + 1 != last else prevc - 1)
    cap(1, 3.4)
    for i in sol[:-1]: cell('pBd', i, fr=8); hold(.12)
    cell('pBd', wrong, fr=8); hold(.15); tap('#pSubmit', 'bad', fr=8); cap(2, 2.6); hold(1.35)
    cell('pBd', wrong, 'off', fr=7); hold(.1); cell('pBd', last, fr=7); hold(.2); tap('#pSubmit', 'win', fr=8); pg.evaluate("a => window.__fin(a[0], a[1], 0, 1)", [fx, fy]); hold(1.2)
    cap(3, 1.9); hold(2.0)
    # C：描いて出す（5×5）
    pg.evaluate("document.querySelector('#result [data-home]').click()"); hold(.25); tap('#bDraw', fr=8); hold(.45); cap(4, 4.4)
    for col in (1, 2, 3, 4):
        tap('#dPal button[data-c="%d"]' % col, fr=6)
        ids = [i for i in range(25) if G5[i] == str(col)]; ids.sort(key=lambda i: (i // 5, (i % 5) if (i // 5) % 2 == 0 else -(i % 5)))
        x, y = pg.evaluate("s => window.__ctr(s)", '#dBd .c[data-i="%d"]' % ids[0]); move(x, y, 5); pg.evaluate("a => { window.__fin(a[0], a[1], 1, .78); window.__pe('pointerdown', a[0], a[1]); }", [x, y]); EV['paint'].append(sec()); grab()
        for i in ids[1:]:
            x, y = pg.evaluate("s => window.__ctr(s)", '#dBd .c[data-i="%d"]' % i); fx, fy = x, y
            pg.evaluate("a => { window.__fin(a[0], a[1], 1, .78); document.getElementById('dBd').dispatchEvent(new PointerEvent('pointermove', { bubbles: true, clientX: a[0], clientY: a[1], pointerId: 1 })); }", [x, y]); EV['paint'].append(sec()); grab(); grab()
        pg.evaluate("a => { window.__fin(a[0], a[1], 1, 1); document.getElementById('dBd').dispatchEvent(new PointerEvent('pointerup', { bubbles: true, pointerId: 1 })); }", [fx, fy]); grab()
    hold(.5); print('stat:', pg.evaluate("document.getElementById('dStat').textContent"))
    pg.evaluate("document.getElementById('dName').value = %s" % json.dumps('なすP')); hold(.2)
    pg.evaluate("document.getElementById('dPost').scrollIntoView({block:'center'})"); hold(.15); tap('#dPost', 'win', fr=9)
    for _ in range(8): pg.wait_for_timeout(60); grab()
    pg.evaluate("a => window.__fin(a[0], a[1], 0, 1)", [fx, fy]); cap(5, 2.7); hold(2.8); print('posted:', pg.evaluate("!document.getElementById('posted').hidden"), pg.evaluate("document.getElementById('poCode').textContent"))
    # E：終わりの題字
    capt[0] = ''; EV['end'] = sec(); title = pg.evaluate("document.getElementById('tH1').innerHTML")
    pg.evaluate("h => window.__end(h)", '<div style="display:inline-block;background:#e8452c;color:#fff;font-weight:900;font-size:15px;padding:4px 16px;border-radius:999px;transform:rotate(-3deg);box-shadow:3px 3px 0 #3a2413">' + pg.evaluate("document.getElementById('tBadge').textContent") + '</div><div style="font-size:%dpx;font-weight:900;line-height:1.2;text-shadow:3px 3px 0 #ffc928;padding:0 14px">' % (46 if LANG == 'ja' else 40) + title.replace('<em>', '<em style="font-style:normal;color:#e8452c">') + '</div><div id="pvb" style="width:230px"></div><div style="font-size:21px;font-weight:900">' + CAP[6] + '</div><div style="font-size:17px;font-weight:800;color:#5b3d22">' + CAP[7] + '</div><div style="font-size:18px;font-weight:900;background:#fff;border:3px solid #3a2413;border-radius:999px;padding:8px 18px">nasubi-no-oniwa.com/koukoku</div>')
    pg.evaluate("document.getElementById('pvb').innerHTML = document.getElementById('tDemo').innerHTML")
    N2 = int(3.2 * FPS)
    for i in range(N2): pg.evaluate("k => { document.getElementById('pvend').style.opacity = k; }", min(1, i / 10)); grab()
    EV['total'] = sec(); open(OUT + '/timeline.json', 'w').write(json.dumps(EV)); print('frames', n, 'sec', sec(), 'errs', errs[:3]); b.close()
