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
VO = {'i1': (0, 4.3), 'n1': (5.7, 9.6), 'r1': (11.02, 12.1), 'n2': (13.0, 17.85), 'r2': (19.15, 21), 'n3': (21.85, 26.2), 'q3': (26.35, 27.3), 'r3': (28.35, 29.7),
      'n4': (30.48, 34.2), 'q4': (34.32, 37.2), 'r4': (38.3, 41.4), 'fin': (42.28, 47.49)}
# (début dans la phrase, sous-titre)
TXT = {'i1': [(0, 'Quatre serrures, un coffre…'), (2.15, 'et la dernière va te rendre fou !')],
       'n1': [(0, 'Niveau 1'), (.97, 'Une seule clé entre dans cette serrure.'), (3.3, 'Laquelle ?')], 'r1': [(0, "C'est la clé B !")],
       'n2': [(0, 'Niveau 2'), (1.02, "Les petites balances sont à l'équilibre."), (3.2, 'Combien de billes pour la grande ?')], 'r2': [(0, '8 billes, réponse C !')],
       'n3': [(0, 'Niveau 3'), (1.05, 'Vert : bien placé'), (2.72, 'Orange : mal placé')], 'q3': [(0, 'Trouve le code !')], 'r3': [(0, "C'était le code D !")],
       'n4': [(0, 'Niveau 4, le pire !'), (2.1, 'Où sort le laser ?')], 'q4': [(0, 'Attention : après chaque rebond, le miroir pivote !')],
       'r4': [(0, 'Il sort en A !'), (1.45, "Si tu l'avais, respect !")],
       'fin': [(0, 'Le coffre est ouvert !'), (1.5, 'Ton score sur 4 ?'), (2.75, 'Écris-le en commentaire'), (3.9, 'et abonne-toi pour la suite !')]}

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

def pt(p): return p[0], p[1] - UP
def ring(im, x, y, r, w=16):
    d = ImageDraw.Draw(im)
    d.ellipse((x-r-6, y-r-6, x+r+6, y+r+6), outline='white', width=w+12); d.ellipse((x-r, y-r, x+r, y+r), outline=RED, width=w)
def badge(im, x, y, txt, r=44, fill=YEL, ink=INK, size=54):
    d = ImageDraw.Draw(im); d.ellipse((x-r-5, y-r-5, x+r+5, y+r+5), fill=INK); d.ellipse((x-r, y-r, x+r, y+r), fill=fill)
    d.text((x, y), txt, font=F(size), fill=ink, anchor='mm')

# ---- habillage propre à chaque niveau ----
LET = 'ABCD'
def tags(im, pulse=0, k=lambda i: 1):                   # lettre de chaque réponse
    for i, p in enumerate(P['tags']):
        if k(i) > .1: x, y = pt(p); badge(im, x, y, LET[i], int((38 + 4*pulse) * k(i)), size=max(8, int(48*k(i))))
smooth = lambda u: (lambda v: v*v*(3-2*v))(min(1, max(0, u)))
GOOD = {1: 1, 2: 2, 3: 3, 4: 0}
def ans(im, l, t):
    if l == 1:                                          # clé entière : cadre au lieu d'un cercle
        (a, b), (c, e) = map(pt, P['key']); d = ImageDraw.Draw(im)
        d.rounded_rectangle((a-6, b-6, c+6, e+6), 30, outline='white', width=26); d.rounded_rectangle((a, b, c, e), 26, outline=RED, width=14)
    else:
        x, y = pt(P['rec' if l == 4 else 'opt'][GOOD[l]]); ring(im, x, y, int((104 if l == 4 else 132) * grow(t)), 14)
    tags(im)

def frame(img, level, cap, count=None, total=8, over=None, big=None, prev=None, slide=1):
    im = shot(img).copy()
    if over: over(im)
    if slide < 1:                       # changement de niveau : le nouveau décor glisse
        o = int(W * (1 - slide) ** 3); new = im; im = Image.new('RGB', (W, H))
        im.paste(new, (o, 0)); im.paste(shot(prev), (o - W, 0))
    im = Image.composite(im, Image.new('RGB', (W, H), CREAM), WMASK)
    d = ImageDraw.Draw(im)
    center(d, 150, "DOSSIER 008 · LE COFFRE", F(42), INK)
    if level: center(d, 248, f'NIVEAU {level}/4', F(58), INK, box=YEL)
    if count is not None:
        left = str(int(np.ceil(count - 1e-3)))
        d.ellipse((470, 372, 610, 512), fill=INK)
        d.arc((478, 380, 602, 504), -90, -90 + 360*count/total, fill=YEL, width=12)
        d.text((540 - d.textlength(left, font=F(66))/2, 393), left, font=F(66), fill='white')
    if big: center(d, 385 if len(big) < 15 else 392, big, F(62 if len(big) < 15 else 44), 'white', box=RED)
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
grow = lambda t: min(1, .4 + 2.4 * t) if t < .25 else 1
puls = lambda t: max(0, np.sin(2*np.pi*t))
LAST = {n: len(glob.glob(f'shots/{n}_*.jpg')) - 1 for n in ('h', 'r1', 'r2', 'r3', 'r4', 'f')}
fr = lambda n, t: f'{n}_{min(max(N(t), 0), LAST[n]):03d}'
CAP = {1: 'Quelle clé entre ?', 2: 'Combien de billes ?', 3: 'Vert : bien placé. Orange : mal placé.', 4: 'Après chaque rebond, le miroir pivote !'}
FXR = {1: [('slide', .1), ('slide', .8), ('knock', 1.75)], 2: [('tock2', P['b2'][0] + .2 + k * P['b2'][1]) for k in range(8)],
       3: [('knock', k) for k in P['r3']], 4: [('zap', .1)] + [('blink2', k) for k in P['hit'][:-1]]}
LEAD = .45                                              # la voix de la réponse part juste avant la fin du mouvement
Q = {3: ('q3', .1), 4: ('q4', .1)}                      # phrase dite pendant le chrono
def level(l, ann, look, rev, big, sol, prev):
    sfx.append(('whoosh', clock)); first = f'r{l}_000'
    add(ann, lambda t: frame(first, l, caption(f'n{l}', t - .1), over=lambda im: tags(im), prev=prev, slide=t/.4), f'n{l}')
    for k in range(look): sfx.append(('tick', clock + k))
    if l in Q: voices.append((Q[l][0], clock + Q[l][1]))
    def think(t):
        c = caption(f'n{l}', ann + t - .1)
        if l in Q: c = caption(Q[l][0], max(0, t - Q[l][1]))
        return frame(first, l, c or CAP[l], count=max(look - t, .001), total=look, over=lambda im: tags(im, puls(t)))
    add(look, think)
    g0 = clock; voices.append((f'r{l}', g0 + rev - LEAD))
    for name, at in FXR[l]: sfx.append((name, g0 + at))
    rc = lambda t: caption(f'r{l}', t) if t >= 0 else None
    add(rev, lambda t: frame(fr(f'r{l}', t), l, rc(t - rev + LEAD), over=lambda im: tags(im)))
    sfx.append(('ding', clock))
    add(sol, lambda t: frame(fr(f'r{l}', 99), l, rc(t + LEAD), big=big, over=lambda im: ans(im, l, t)))
sfx += [('slide', .4), ('slide', 1.7), ('off', 2.75)]
add(4.2, lambda t: frame(fr('h', t), 0, caption('i1', t - .05), big='CRAQUE LE COFFRE'), 'i1')
level(1, 3.7, 6, 2.1, 'CLÉ B !', 1.4, fr('h', 99))
level(2, 4.6, 8, 2.1, '8 BILLES !', 1.7, fr('r1', 99))
level(3, 4.2, 10, 2.0, 'CODE 375 !', 1.4, fr('r2', 99))
level(4, 3.5, 12, 3.5, 'SORTIE A !', 2.7, fr('r3', 99))
sfx += [('slide', clock), ('off', clock + .75), ('ding', clock + 1.5)]
add(5.5, lambda t: frame(fr('f', t), 0, caption('fin', t - .1), big='TON SCORE ? /4' if t > 1.5 else None), 'fin')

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
      'tock2': (tone(900, .1, 40) + .5*tone(450, .1, 30), .28),
      'zap': (tone(1500, .3, 9) * np.sign(np.sin(2*np.pi*55*t(.3))), .09),
      'blink2': (tone(1400, .14, 26) + .5*tone(2100, .14, 30), .13),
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
