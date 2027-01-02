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
VO = {'i1': (0, 4.7), 'n1': (5.9, 10.3), 'r1': (11.5, 12.6), 'n2': (13.2, 17.1), 'q2': (18.0, 19.5), 'r2': (20.14, 21.2), 'n3': (21.84, 25.2),
      'r3': (25.98, 27.4), 'n4': (28.05, 33.2), 'r4': (33.87, 37.2), 'fin': (37.8, 42.16)}
# (début dans la phrase, sous-titre)
TXT = {'i1': [(0, 'Concentre-toi bien :'), (1.22, "tu n'as droit qu'à un seul essai."), (3.2, 'Interdit de mettre pause !')],
       'n1': [(0, 'Niveau 1'), (1.18, 'Une valise va rester coincée dans le scanner.'), (3.7, 'Laquelle ?')], 'r1': [(0, "C'est la B !")],
       'n2': [(0, 'Niveau 2'), (1.08, "3 valises s'allument."), (2.4, 'Ne les quitte pas des yeux !')], 'q2': [(0, "Laquelle s'était allumée ?")], 'r2': [(0, "C'est la D !")],
       'n3': [(0, 'Niveau 3'), (1.16, "Combien de passagers restent dans l'avion ?")], 'r3': [(0, 'Il en reste 5 !')],
       'n4': [(0, 'Niveau 4, le pire !'), (2.05, 'Un animal est passé au niveau 2.'), (4.35, 'Lequel ?')],
       'r4': [(0, "C'était le pingouin !"), (1.5, 'Retourne voir, il était bien là.')],
       'fin': [(0, 'Alors, ton score sur 4 ?'), (1.85, 'Écris-le en commentaire'), (3.05, 'et abonne-toi pour la suite !')]}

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
def tags(im, l, pulse=0):                                # lettre de chaque réponse
    r = 32 if l == 2 else 42
    for i, p in enumerate(P['tags'][str(l)]): x, y = pt(p); badge(im, x, y, LET[i], int(r + 4*pulse), size=int(r*1.26))
GOOD = {1: 1, 2: 3, 3: 2, 4: 0}
def ans(im, l, t):
    if l == 3:
        for i, p in enumerate(P['seats']):
            if t > .12 + .16*i: x, y = pt(p); badge(im, x, y - 112, str(i + 1), 30, size=36)
    tags(im, l); x, y = pt(P['tags'][str(l)][GOOD[l]]); ring(im, x, y, int(62 * grow(t)), 13)
def nopause(im, t):                                      # panneau « interdit de mettre pause »
    d = ImageDraw.Draw(im); x, y, r = 540, 1000, int(210 * grow(t))
    d.ellipse((x-r-10, y-r-10, x+r+10, y+r+10), fill='white'); d.ellipse((x-r, y-r, x+r, y+r), outline=RED, width=int(r*.17))
    for s in (-1, 1): d.rounded_rectangle((x + s*r*.25 - r*.12, y - r*.48, x + s*r*.25 + r*.12, y + r*.48), 10, fill=INK)
    k = r*.64; d.line((x-k, y-k, x+k, y+k), fill=RED, width=int(r*.17))

def frame(img, level, cap, count=None, total=8, over=None, big=None, prev=None, slide=1):
    im = shot(img).copy()
    if over: over(im)
    if slide < 1:                       # changement de niveau : le nouveau décor glisse
        o = int(W * (1 - slide) ** 3); new = im; im = Image.new('RGB', (W, H))
        im.paste(new, (o, 0)); im.paste(shot(prev), (o - W, 0))
    im = Image.composite(im, Image.new('RGB', (W, H), CREAM), WMASK)
    d = ImageDraw.Draw(im)
    center(d, 150, "DOSSIER 010 · L'AÉROPORT", F(42), INK)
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
LAST = {n: len(glob.glob(f'shots/{n}_*.jpg')) - 1 for n in ('h', 's1', 's2', 's3', 's4', 'r1', 'r2', 'r3', 'r4', 'f')}
fr = lambda n, t: f'{n}_{min(max(N(t), 0), LAST[n]):03d}'
CAP = {1: 'Quelle valise est coincée ?', 2: "Laquelle s'était allumée ?", 3: "Combien dans l'avion ?", 4: "Quel animal est passé ?"}
REV = {1: .9, 2: .35, 3: .5, 4: .15}
def level(l, watch, look, sol, big, prev, q=None):
    sfx.append(('whoosh', clock)); n = f's{l}'
    add(watch, lambda t: frame(fr(n, t), l, caption(f'n{l}', t - .1), prev=prev, slide=t/.4, big='REGARDE BIEN !' if l < 4 and t > VO[f'n{l}'][1] - VO[f'n{l}'][0] + .7 and t < watch - .5 else None), f'n{l}')
    if q: voices.append((q, clock - .3))
    for k in range(look): sfx.append(('tick', clock + k))
    add(look, lambda t: frame(fr(n, 999), l, CAP[l], count=max(look - t, .001), total=look, over=lambda im: tags(im, l, puls(t))))
    voices.append((f'r{l}', clock + .1)); rv = REV[l]
    sfx.append(('ding', clock + rv))
    add(sol, lambda t: frame(fr(f'r{l}', t), l, caption(f'r{l}', t - .1), big=big if t >= rv else None, over=lambda im: ans(im, l, t - rv) if t >= rv else tags(im, l)))
E1, E2, E3 = P['end']
sfx += [('whoosh', .2), ('whoosh', 1.5), ('whoosh', 2.6), ('stop', 3.3)]
add(4.85, lambda t: frame(fr('h', t), 0, caption('i1', t - .05), big='1 SEUL ESSAI' if t > 1.25 else 'RESTE CONCENTRÉ', over=(lambda im: nopause(im, t - 3.25)) if t > 3.25 else None), 'i1')
c0 = clock; sfx += [('blink2', c0 + 2.9 + .4 + 2.3 + .5*k) for k in range(7)]
level(1, E1, 4, 2.3, 'RÉPONSE B !', fr('h', 999), None); sfx.append(('slide', clock - 2.3))
c0 = clock; sfx += [('hint', c0 + 1.4), ('slide', c0 + 3.75)]
level(2, E2, 4, 1.9, 'RÉPONSE D !', fr('r1', 999), 'q2')
c0 = clock; sfx += [('tock', c0 + 2.9 + a + (1.2 if s > 0 else .2)) for a, s in ((0, 1), (.5, 1), (1, 1), (1.6, -1), (2, 1), (2.5, 1), (3, 1), (3.4, 1), (3.7, -1), (4.15, -1), (4.55, 1), (5, 1), (5.7, -1))]
level(3, E3, 4, 2.4, '5 PASSAGERS !', fr('r2', 999))
sfx += [('pop', clock - 1.8 + .16*k) for k in range(5)]
level(4, 5.25, 4, 1.35, 'LE PINGOUIN !', fr('r3', 999))
T0 = 6.35                                               # on revoit le passage du pingouin au niveau 2
def replay(t):
    i = min(len(P['walk']) - 1, N(T0 - 5.2 + t)); im = frame(fr('s2', T0 + t), 4, caption('r4', t + 1.25), prev=fr('r4', 999), slide=t/.3)
    if t > .3:
        x, y = pt(P['walk'][i]); ring(im, int(x), int(y), int(135 * grow(t - .3)), 14)
    center(ImageDraw.Draw(im), 385, 'REVOIR NIVEAU 2', F(50), 'white', box=RED)
    return im
sfx += [('whoosh', clock), ('hint', clock + .35)]
add(2.5, replay)
sfx += [('whoosh', clock), ('pop', clock + .3)]
add(4.95, lambda t: frame(fr('f', t), 0, caption('fin', t - .1), big='TON SCORE ? /4' if t > .5 else None, prev=fr('s2', T0 + 2.45), slide=t/.4), 'fin')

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
