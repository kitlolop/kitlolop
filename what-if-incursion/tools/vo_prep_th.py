"""Thai narration prep: forced alignment of the known script (Thai wav2vec2 CTC, 20 ms steps), then only the silences
between phrases are trimmed or lengthened. The voice itself is never stretched.
  python tools/vo_prep_th.py build_th/vo_raw_X.wav  -> build_th/vo_48k.wav, build_th/words.json"""
import json, os, subprocess, sys, numpy as np, soundfile as sf, torch
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
SR = 48000; f = sys.argv[1]; LIMIT = 56.6
pcm = lambda sr: np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','1','-ar',str(sr),'-'],capture_output=True,check=True).stdout,np.float32).copy()
raw, r16 = pcm(SR), pcm(16000); L = json.load(open('tools/script_th.json'))
n = 'airesearch/wav2vec2-large-xlsr-53-th'; pr = Wav2Vec2Processor.from_pretrained(n); cache = f+'.logp.npy'
if not os.path.exists(cache):                      # the slow step, once per take
    md = Wav2Vec2ForCTC.from_pretrained(n).eval()
    with torch.no_grad(): np.save(cache, torch.log_softmax(md(pr(r16, sampling_rate=16000, return_tensors='pt').input_values).logits[0], -1).numpy())
lp = np.load(cache)
V = pr.tokenizer.get_vocab(); blank = pr.tokenizer.pad_token_id; step = len(r16)/16000/len(lp)
print('heard:', pr.decode(lp.argmax(-1)))
ch = []                                            # (line, position in the spoken text, token)
for i, l in enumerate(L):
    for p, c in enumerate(l.get('say', l['text'])):
        if c in V and c.strip() and c != '|': ch.append((i, p, V[c]))
S = [blank]; [S.extend((t, blank)) for _, _, t in ch]; S = np.array(S); N = len(S); cost = np.full(N, -np.inf); cost[0] = lp[0, blank]; cost[1] = lp[0, S[1]]
bk = np.zeros((len(lp), N), np.int8); skip = np.zeros(N, bool); skip[3::2] = S[3::2] != S[1:-2:2]
for t in range(1, len(lp)):
    a = cost; b = np.r_[-np.inf, cost[:-1]]; c = np.where(skip, np.r_[-np.inf, -np.inf, cost[:-2]], -np.inf); m = np.stack([a, b, c]); k = m.argmax(0); bk[t] = k; cost = m[k, np.arange(N)] + lp[t, S]
j = N-1 if cost[-1] > cost[-2] else N-2; path = [j]
for t in range(len(lp)-1, 0, -1): j -= int(bk[t, j]); path.append(j)
path = np.array(path[::-1]); first = {}; conf = {}
for t, s in enumerate(path):
    if s % 2: first.setdefault((s-1)//2, t*step); conf.setdefault((s-1)//2, []).append(lp[t, S[s]])
assert len(first) == len(ch), 'alignment lost characters'
at = {(l, p): first[q] for q, (l, p, _) in enumerate(ch)}
for i in range(len(L)): print('line', i, 'confidence', round(float(np.exp(np.mean([np.mean(conf[q]) for q, c in enumerate(ch) if c[0] == i]))), 2))
hop = int(.005*SR); e = np.sqrt(np.convolve(raw**2, np.ones(hop*4)/(hop*4), 'same')[::hop]); thr = e.max()*.012
runs = []; k = 0                                   # silent runs of at least 90 ms
while k < len(e):
    if e[k] < thr:
        q = k
        while q < len(e) and e[q] < thr: q += 1
        if (q-k)*.005 >= .09: runs.append((k*.005, q*.005))
        k = q
    else: k += 1
for i in range(len(runs)-1, 0, -1):                 # a breath or click between two silences is not speech
    if runs[i][0]-runs[i-1][1] < .07: runs[i-1] = (runs[i-1][0], runs.pop(i)[1])
def start(i, w):                                   # a word start, snapped to the end of a silence just before it
    x = L[i].get('say', L[i]['text']); q = x.index(w); t = at[(i, next(p for p in range(q, 999) if (i, p) in at))]
    if q and x[q-1] not in ' \n': return max(0, t-.03)   # inside a phrase: nothing to snap to
    return min([b for a, b in runs if abs(b-t) < .22 and a < t], key=lambda b: abs(b-t), default=max(0, t-.03))
key = {k: start(i, w) for i, l in enumerate(L) for k, w in l['keys'].items()}
lines = [start(i, next(iter(l['keys'].values())) if i != 0 else l['text'][:2]) for i, l in enumerate(L)]
for i, l in enumerate(L):                          # the line start is its first character, not its first trigger
    lines[i] = start(i, l.get('say', l['text'])[:2])
want = {round(lines[i], 3): l['gap'] for i, l in enumerate(L)}; want[round(key['speed'], 3)] = .45
out = []; shift = []; prev = 0.; T = 0. if runs[0][0] < .05 else L[0]['gap']
cap = float(sys.argv[2]) if len(sys.argv) > 2 else .24  # longest pause kept inside a line
for a, b in runs + [(len(raw)/SR, len(raw)/SR)]:
    if a > prev: shift.append((prev, T-prev)); out.append((T, prev, a)); T += a-prev
    g = next((v for s, v in want.items() if abs(s-b) < .12), None); T += (g if g is not None else min(b-a, cap)) if b < len(raw)/SR else 0; prev = b
mp = lambda t: t + [d for s, d in shift if s <= t+1e-3][-1]
end = T; vo = np.zeros(int((end+.05)*SR), np.float32)
for t, a, b in out:
    x = raw[int(max(0, a-.012)*SR):int((b+.03)*SR)].copy(); q = int(.006*SR); x[:q] *= np.linspace(0, 1, q); x[-q:] *= np.linspace(1, 0, q); s = max(0, int((t-min(a, .012))*SR)); x = x[:len(vo)-s]; vo[s:s+len(x)] += x
K = {k: round(mp(v), 3) for k, v in key.items()}; K['moon7'] = round(K['thousands']+.9, 3); K['you'] = max(K['you'], round(K['another']+.22, 3))   # two signs, two beats
ls = [round(mp(v), 3) for v in lines]
seq = list(key.values()); assert seq == sorted(seq), 'triggers out of order'
sf.write('build_th/vo_48k.wav', vo, SR); json.dump({'duration': round(end, 3), 'words': [], 'lines': ls, 'T': K}, open('build_th/words.json', 'w'), indent=0)
print('raw', round(len(raw)/SR, 2), 's ->', round(end, 2), 's', '' if end <= LIMIT else f'TOO LONG for the title (limit {LIMIT})'); print(K); print('line starts', ls)
