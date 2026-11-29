# PVの音（明るい伴奏・ひよこの声・まちがいの音・正解のファンファーレ）を作る
#   python3 tools/pv_audio.py timeline.json 出力.wav
import sys, json, wave, numpy as np
TL = json.load(open(sys.argv[1])); SR = 44100; T = TL['total']; n = int(SR * T); out = np.zeros(n + SR)
def add(sig, at):
    i = int(at * SR)
    if i < 0 or i >= n: return
    j = min(len(out), i + len(sig)); out[i:j] += sig[:j - i]
def env(m, a=.005, d=6): x = np.arange(m) / SR; return np.minimum(1, x / a) * np.exp(-x * d)
def pluck(f, dur=.35, amp=.2): m = int(dur * SR); x = np.arange(m) / SR; return amp * (np.sin(2 * np.pi * f * x) + .35 * np.sin(4 * np.pi * f * x) + .12 * np.sin(6 * np.pi * f * x)) * env(m, .004, 9)
def bass(f, dur=.3, amp=.22): m = int(dur * SR); x = np.arange(m) / SR; return amp * np.sin(2 * np.pi * f * x) * env(m, .008, 7)
def chirp(f0, f1, dur, amp=.2): m = int(dur * SR); x = np.arange(m) / SR; f = f0 * (f1 / f0) ** (x / dur); return amp * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, x / .008) * np.minimum(1, (dur - x) / .02)
def hat(amp=.05): m = int(.05 * SR); return amp * np.random.default_rng(3).standard_normal(m) * env(m, .001, 70)
# 伴奏：ハ長調、1拍0.4秒
N = {'C': 261.63, 'D': 293.66, 'E': 329.63, 'F': 349.23, 'G': 392.0, 'A': 440.0, 'B': 493.88}
chords = [('C', ['C', 'E', 'G', 'E']), ('A', ['A', 'C', 'E', 'C']), ('F', ['F', 'A', 'C', 'A']), ('G', ['G', 'B', 'D', 'B'])]
beat = .4; end = TL['end']; t = 0.; k = 0
while t < end - .2:
    root, arp = chords[(k // 4) % 4]; note = arp[k % 4]; f = N[note] * (2 if note in ('C', 'D', 'E') and root != 'C' else 1)
    if k % 4 == 0: add(bass(N[root] / 2, .5), t)
    if k % 2 == 1: add(hat(), t)
    add(pluck(f * 2, .32, .11), t); add(hat(.025), t + beat / 2); t += beat; k += 1
# できごとの音
for x in TL['piyo']: add(chirp(2300, 3300, .07, .2), x); add(chirp(2600, 3600, .08, .2), x + .09)
for x in TL['off']: add(chirp(900, 500, .07, .12), x)
for x in TL['tap']: add(chirp(700, 900, .05, .12), x)
for x in TL['paint']: add(chirp(500, 640, .035, .07), x)
for x in TL['bad']:
    m = int(.3 * SR); xx = np.arange(m) / SR
    add(.22 * np.sign(np.sin(2 * np.pi * 160 * xx)) * env(m, .005, 6), x + .03); add(.2 * np.sign(np.sin(2 * np.pi * 120 * xx)) * env(m, .005, 6), x + .17)
for x in TL['win']:
    for i, f in enumerate((523.25, 659.25, 783.99, 1046.5, 1318.5)): add(pluck(f, .5, .2), x + .05 + i * .09)
    add(chirp(2300, 3300, .07, .16), x + .6); add(chirp(2600, 3600, .08, .16), x + .69)
# 題字：和音をひびかせて終わる
m = int((T - end) * SR); x = np.arange(m) / SR; ch = sum(np.sin(2 * np.pi * f * x) * (1 + .3 * np.sin(4 * np.pi * f * x)) for f in (261.63, 329.63, 392.0, 523.25, 659.25))
add(.06 * ch * np.minimum(1, x * 6) * np.exp(-x * .9), end)
for i, f in enumerate((523.25, 659.25, 783.99, 1046.5)): add(pluck(f, .9, .16), end + i * .11)
out = out[:n]; out = np.tanh(out * 1.6) * .82; fade = int(.3 * SR); out[-fade:] *= np.linspace(1, 0, fade)
pcm = (np.stack([out, out], 1) * 32767).astype('<i2'); w = wave.open(sys.argv[2], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes()); w.close(); print('audio', T, 's')
