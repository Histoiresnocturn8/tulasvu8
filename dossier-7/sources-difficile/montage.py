"""python3 montage.py [--preview] : preview -> sheet.jpg, sinon video.mp4 (images de shots.js + voix.mp3)."""
import glob, json, os, subprocess, sys, wave
from multiprocessing import get_context
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FPS, SR = 30, 44100
W, H = 1080, 1920
P = json.load(open('pos.json'))
F = lru_cache(None)(lambda s: ImageFont.truetype('Poppins-Bold.ttf', s))
INK, YEL, RED = (24, 26, 32), (255, 210, 30), (232, 44, 60)
CREAM = (241, 237, 228)
UP = 76                                 # décalage du décor vers le haut
WIN = (30, 345, 1050, 1600)             # fenêtre du décor, sur fond crème

# (début, fin) de chaque phrase dans voix.mp3
VO = {'i1': (0, 2.2), 'i2': (4.3, 7.1), 'n1': (8.46, 11.26), 'q1': (12.35, 13.3), 'g1': (14.63, 15.66), 'r1': (16.77, 19.75),
      'n2': (21, 23.87), 'q2': (25.03, 26.57), 'g2': (27.82, 28.9), 'r2': (30.06, 34.33), 'n3': (35.51, 41.4), 'q3': (42.5, 44.9),
      'g3': (46.01, 46.8), 'r3': (47.93, 52.32), 'n4': (53.51, 60.9), 'q4': (62.11, 63.47), 'g4': (64.71, 65.43), 'r4': (66.62, 69.45), 'fin': (70.63, 75.0)}
# (début dans la phrase, sous-titre)
TXT = {'i1': [(0, 'Stop !'), (.8, 'Tu sais où cette bille va tomber ?')], 'i2': [(0, "Quatre machines, et cette fois, c'est corsé !")],
       'n1': [(0, 'Niveau 1'), (1.05, 'Dans quel seau finit la bille ?')], 'q1': [(0, 'Tu peux mettre pause.')], 'g1': [(0, "Et c'est reparti !")],
       'r1': [(0, "C'est le seau D !"), (1.3, 'Un seul trou était assez large.')],
       'n2': [(0, 'Niveau 2'), (1.05, 'Quel verre se remplit en premier ?')], 'q2': [(0, 'Suis bien chaque tuyau.')], 'g2': [(0, "J'ouvre le robinet !")],
       'r2': [(0, "C'est le verre C !"), (1.4, 'Un tuyau était bouché, un autre remontait trop haut.')],
       'n3': [(0, 'Niveau 3'), (1.05, 'La manivelle tourne dans le sens de la flèche.'), (3.65, 'Un seul animal va monter. Lequel ?')],
       'q3': [(0, 'Regarde bien de quel côté pend la corde.')], 'g3': [(0, 'On tourne !')],
       'r3': [(0, "C'est le cochon !"), (1.25, 'Le sens de la roue, le côté de la corde : tout comptait.')],
       'n4': [(0, 'Niveau 4, le plus sournois !'), (2.45, "Quatre billes partent, l'une après l'autre."), (4.85, 'À chaque passage, la flèche change de côté.')],
       'q4': [(0, 'Où finit la bille dorée ?')], 'g4': [(0, 'On lâche tout !')], 'r4': [(0, "C'est la case A !"), (1.35, "Si tu l'avais, chapeau !")],
       'fin': [(0, 'Ton score sur 4 ?'), (1.3, 'Écris-le en commentaire'), (2.5, 'et abonne-toi pour les prochaines machines !')]}

def rounded(box, r):
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rounded_rectangle(box, r, fill=255)
    return m
WMASK = rounded(WIN, 44)

@lru_cache(30)
def shot(n):
    im = Image.new('RGB', (W, H), CREAM); im.paste(Image.open(f'shots/{n}.jpg').convert('RGB'), (0, -UP))
    return im

def center(d, y, text, font, fill, box=None, pad=(30, 14), r=26):
    lines = ['']
    for w in text.replace(' ?', '\xa0?').replace(' !', '\xa0!').replace(' :', '\xa0:').split(' '):
        t = (lines[-1] + ' ' + w).strip()
        if d.textlength(t, font=font) > 860 and lines[-1]: lines.append(w)
        else: lines[-1] = t
    for line in lines:
        w = d.textlength(line, font=font); h = font.size * 1.25
        if box: d.rounded_rectangle((540 - w/2 - pad[0], y - pad[1], 540 + w/2 + pad[0], y + h + pad[1]), r, fill=box)
        d.text((540 - w/2, y), line, font=font, fill=fill)
        y += h + pad[1]*2 + 6

P['ball'] = P['freeze']
def pt(p): return p[0], p[1] - UP
def ring(im, x, y, r, w=16):
    d = ImageDraw.Draw(im)
    d.ellipse((x-r-6, y-r-6, x+r+6, y+r+6), outline='white', width=w+12); d.ellipse((x-r, y-r, x+r, y+r), outline=RED, width=w)
def badge(im, x, y, txt, r=44, fill=YEL, ink=INK, size=54):
    d = ImageDraw.Draw(im); d.ellipse((x-r-5, y-r-5, x+r+5, y+r+5), fill=INK); d.ellipse((x-r, y-r, x+r, y+r), fill=fill)
    d.text((x, y), txt, font=F(size), fill=ink, anchor='mm')

# ---- habillage propre à chaque niveau ----
LET = 'ABCD'
def tags(im, l, pulse=0, dy=lambda i: 0, skip=()):      # lettre de chaque seau
    for i, p in enumerate(P['tags'][str(l)]):
        if i not in skip: x, y = pt(p); badge(im, x, y - dy(i), LET[i], int(40 + 4*pulse), size=50)
smooth = lambda u: (lambda v: v*v*(3-2*v))(min(1, max(0, u)))
lift = lambda s: lambda i: 126.6 * P['up3'][i] * smooth(s / (P['t3'] - .6))      # niveau 3 : la lettre suit le panier
def nums(im):                                           # niveau 4 : ordre de départ
    for i, p in enumerate(P['num']): x, y = pt(p); badge(im, x, y - 62, str(i+1), 26, 'white', size=34)
GOOD = {1: 3, 2: 2, 3: 1, 4: 0}
def ans(im, l, t):
    dy = lift(99) if l == 3 else (lambda i: 0); k = GOOD[l]; x, y = pt(P['tags'][str(l)][k])
    ring(im, x, y - dy(k) - (75 if l == 3 else 25), int({1: 110, 2: 112, 3: 138, 4: 112}[l] * grow(t))); tags(im, l, dy=dy)

def frame(img, level, cap, count=None, total=8, over=None, big=None, prev=None, slide=1):
    im = shot(img).copy()
    if over: over(im)
    if slide < 1:                       # changement de niveau : le nouveau décor glisse
        o = int(W * (1 - slide) ** 3); new = im; im = Image.new('RGB', (W, H))
        im.paste(new, (o, 0)); im.paste(shot(prev), (o - W, 0))
    im = Image.composite(im, Image.new('RGB', (W, H), CREAM), WMASK)
    d = ImageDraw.Draw(im)
    center(d, 150, "DOSSIER 007 · L'ATELIER", F(42), INK)
    if level: center(d, 248, f'NIVEAU {level}/4', F(58), INK, box=YEL)
    if count is not None:
        left = str(int(np.ceil(count)))
        d.ellipse((470, 372, 610, 512), fill=INK)
        d.arc((478, 380, 602, 504), -90, -90 + 360*count/total, fill=YEL, width=12)
        d.text((540 - d.textlength(left, font=F(66))/2, 393), left, font=F(66), fill='white')
    if big: center(d, 385, big, F(62), 'white', box=RED)
    if cap: center(d, 1650, cap, F(52), 'white', box=INK)
    return im

def caption(seg, t):
    if t > VO[seg][1] - VO[seg][0] + .6: return None
    return [x for at, x in TXT[seg] if t >= at or at == 0][-1]

scenes, voices, sfx = [], [], []
clock = 0.0
def add(dur, fn, vo=None):
    global clock
    if vo: voices.append((vo, clock + .1))
    scenes.append((clock, dur, fn)); clock += dur

N = lambda t: int(t * FPS + 1e-3)
loop = lambda k, t: f'{k}_{N(t) % 120:03d}'
grow = lambda t: min(1, .4 + 2.4 * t) if t < .25 else 1
puls = lambda t: max(0, np.sin(2*np.pi*t))
fr = lambda name, t, last: f'{name}_{min(max(N(t), 0), last):03d}'
LAST = {l: len(glob.glob(f'shots/r{l}_*.jpg')) - 1 for l in (1, 2, 3, 4)}
if '--preview' in sys.argv and '--full' not in sys.argv: LAST = {1: 329, 2: 329, 3: 149, 4: 254}
F1 = 2.0                                                # instant où la bille du niveau 1 se fige
def rest(l, t): return f's3_{N(t) % 120:03d}' if l == 3 else fr('r1', F1, 999) if l == 1 else f'r{l}_000'
def level(l, ann, look, cap, big, sol, prev, end):
    if prev: sfx.append(('whoosh', clock))
    extra = nums if l == 4 else lambda im: None
    a0 = clock; add(ann, lambda t: frame(rest(l, a0 + t), l, caption(f'n{l}', t - .1), over=lambda im: (tags(im, l), extra(im)), prev=prev, slide=t/.5 if prev else 1), f'n{l}')
    for k in range(look): sfx.append(('tick', clock + k))
    q = f'q{l}' if f'q{l}' in VO else None
    add(look, lambda t: frame(rest(l, a0 + ann + t), l, (q and caption(q, t - .1)) or cap, count=max(look - t, .001), total=look, over=lambda im: (tags(im, l, puls(t)), extra(im))), q)
    t0 = F1 if l == 1 else 0; g0 = clock
    for name, at in FXRUN[l]:
        if at >= t0: sfx.append((name, g0 + at - t0))
    add(end - t0, lambda t: frame(fr(f'r{l}', t0 + t, LAST[l]), l, caption(f'g{l}', t - .1), over=lambda im: tags(im, l, dy=lift(t) if l == 3 else lambda i: 0)), f'g{l}')
    sfx.append(('ding', clock))
    add(sol, lambda t: frame(fr(f'r{l}', end + (t if l == 1 else 0), LAST[l]), l, caption(f'r{l}', t - .1), big=big, over=lambda im: ans(im, l, t)), f'r{l}')
FXRUN = {1: [('knock', t) for t in P['hit']], 2: [('water', .3 + k) for k in range(11)],
         3: [('tock', .25 + .16*k) for k in range(25)], 4: [('pop', t) for t in P['flips']] + [('knock', t) for t in P['land']]}
END1 = 9.2
# accroche : la bille roule, puis tout se fige
S0 = .7
for t0 in P['hit']:
    if S0 <= t0 < F1: sfx.append(('knock', t0 - S0))
sfx.append(('roll', .35))
add(F1 - S0, lambda t: frame(fr('r1', S0 + t, 999), 0, None, big='DEVINE LA SUITE'))
sfx.append(('stop', clock))
def halt(im, t):
    x, y = pt(P['ball']); ring(im, x, y, int((44 + 5*puls(t)) * grow(t)), 12)
add(2.45, lambda t: frame(fr('r1', F1, 999), 0, caption('i1', t - .1), big='STOP !', over=lambda im: halt(im, t)), 'i1')
add(3.1, lambda t: frame(fr('r1', F1, 999), 0, caption('i2', t - .1), big='DEVINE LA SUITE', over=lambda im: halt(im, t)), 'i2')
level(1, 3, 10, 'Dans quel seau ?', 'SEAU D !', 3.4, None, END1)
level(2, 3.1, 12, 'Quel verre en premier ?', 'VERRE C !', 4.8, 'r1_%03d' % N(10.9), P['t2'])
level(3, 6.2, 13, 'Quel animal va monter ?', 'LE COCHON !', 4.9, f'r2_{LAST[2]:03d}', P['t3'])
level(4, 7.7, 15, 'Où finit la bille dorée ?', 'CASE A !', 3.4, f'r3_{LAST[3]:03d}', P['t4'] + .1)
add(5.4, lambda t: frame(fr('r4', 999/30, LAST[4]), 0, caption('fin', t - .1), big='TON SCORE ? /4'), 'fin')

# ---- son ----
NS = int(clock * SR) + SR
mix = np.zeros(NS, np.float32)
def put(x, at, g=1.0):
    i = int(at * SR); x = x[:NS - i]; mix[i:i+len(x)] += x * g
t = lambda d: np.arange(int(d*SR)) / SR
def tone(f, d, k): x = t(d); return np.sin(2*np.pi*f*x) * np.exp(-k*x)
rng = np.random.default_rng(1)
FX = {'tick': (tone(1800, .08, 60), .22),
      'ding': (tone(1047, .9, 5) + .6*tone(1568, .9, 6), .22),
      'hint': (np.concatenate([tone(784, .12, 12), tone(1175, .6, 7)]), .2),
      'pop': (tone(660, .15, 25) + .5*tone(990, .15, 25), .25),
      'slide': (np.convolve(rng.standard_normal(int(.45*SR)), np.ones(60)/60, 'same') * np.sin(np.pi*t(.45)/.45)**2, .45),
      'knock': (tone(420, .15, 45) + .7*tone(230, .15, 35), .4),
      'tock': (tone(700, .06, 80) + .5*tone(350, .06, 60), .16),
      'stop': (np.concatenate([tone(300, .07, 25), tone(200, .35, 10)]), .6),
      'roll': (np.convolve(rng.standard_normal(int(1.3*SR)), np.ones(120)/120, 'same') * np.sin(np.pi*t(1.3)/1.3)**.5, .5),
      'water': (np.convolve(rng.standard_normal(int(1.4*SR)), np.ones(12)/12, 'same') * np.sin(np.pi*t(1.4)/1.4)**2, .16),
      'off': (np.concatenate([tone(180, .05, 40), tone(90, .3, 14)]), .7),
      'blink': (tone(1320, .12, 30), .07),
      'whoosh': (np.convolve(rng.standard_normal(int(.5*SR)), np.ones(30)/30, 'same') * np.sin(np.pi*t(.5)/.5)**2, .5)}
for name, at in sfx: put(FX[name][0], at, FX[name][1])
notes = [261.6, 329.6, 392.0, 329.6, 220.0, 261.6, 329.6, 261.6]
i = 0
while i * .4 < clock:
    f = notes[i % 8]
    put(tone(f, .5, 9) + .3*tone(2*f, .5, 12), i * .4, .055)
    if i % 4 == 0: put(tone(f / 4, 1.4, 2.5), i * .4, .09)
    i += 1
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'voix.mp3', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
v = np.frombuffer(raw, np.float32)
for seg, at in voices:
    a, b = VO[seg]; x = v[int(a*SR):int(b*SR)].copy(); n = int(.015*SR)
    x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); put(x, at)
with wave.open('son.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(mix, -1, 1)[:int(clock*SR)] * 32767).astype(np.int16).tobytes())

# ---- image ----
def at(now):
    st, _, fn = [x for x in scenes if x[0] <= now + 1e-6][-1]
    return fn(now - st)
def raw_frame(f): return at(f / FPS).tobytes()
if '--preview' in sys.argv:
    marks = [1.8] + [m for s, d, _ in scenes[1:-1] for m in (s + .15, s + d - .6)] + [clock - 1]
    s = Image.new('RGB', (270*9, 480*((len(marks) + 8)//9)), 'white')
    for k, m in enumerate(marks): s.paste(at(m).resize((270, 480)), ((k % 9)*270, (k//9)*480))
    s.save('sheet.jpg')
else:
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', 'son.wav', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p',
                          '-af', 'loudnorm=I=-14:TP=-1:LRA=11,volume=3dB,alimiter=limit=0.88:level=false', '-ar', '44100', '-c:a', 'aac', '-b:a', '192k',
                          '-movflags', '+faststart', '-shortest', 'video.mp4'], stdin=subprocess.PIPE)
    with get_context('fork').Pool(4) as pool:
        for data in pool.imap(raw_frame, range(int(round(clock*FPS))), chunksize=8): p.stdin.write(data)
    p.stdin.close(); assert p.wait() == 0
print('duree', round(clock, 1))
