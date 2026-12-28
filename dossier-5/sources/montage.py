"""python3 montage.py [--preview] : preview -> sheet.jpg, sinon video.mp4 (images de shots.js + voix.mp3)."""
import json, os, subprocess, sys, wave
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
VO = {'intro': (0, 3.65), 'n1': (4.85, 7.55), 'q1': (8.62, 10.3), 'r1': (11.33, 12.65), 'n2': (13.63, 16.55), 'q2': (17.6, 18.7),
      'hint': (19.65, 21.55), 'r2': (22.55, 25.7), 'n3': (26.7, 30.45), 'q3': (31.47, 32.5), 'r3': (33.5, 34.8),
      'n4': (35.77, 42.2), 'q4': (43.18, 43.98), 'r4': (44.95, 47.25), 'fin': (48.17, 52.43)}
# (début dans la phrase, sous-titre)
TXT = {'intro': [(0, 'Bienvenue à la fête foraine !'), (1.75, '4 niveaux, 4 jeux différents.')],
       'n1': [(0, 'Niveau 1'), (1.15, 'Ne quitte pas la balle des yeux.')],
       'r1': [(0, 'Gobelet numéro 3 !')],
       'n2': [(0, 'Niveau 2'), (1.15, 'Une seule de ces ombres est la vraie.')],
       'r2': [(0, "C'est l'ombre C !"), (1.35, 'Les autres ont toutes un détail faux.')],
       'n3': [(0, 'Niveau 3'), (1.2, 'Compte les ballons rouges.'), (2.6, 'Seulement les rouges !')],
       'r3': [(0, 'Il y en avait 9 !')],
       'n4': [(0, 'Niveau 4, le plus sournois !'), (2.6, 'Quand la roue passe derrière la cabane,'), (4.8, 'un passager est remplacé.')],
       'r4': [(0, 'Le lapin !'), (1.05, 'Il est ressorti en chat !')],
       'fin': [(0, 'Ton score sur 4 ?'), (1.25, 'Écris-le en commentaire'), (2.5, 'et abonne-toi pour le prochain défi !')]}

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
    for w in text.split():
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
def cups(im, s=0):                      # numéros des gobelets, puis réponse
    for i, p in enumerate(P['slots']):
        x, y = pt(p); badge(im, x, y + 45, str(i+1), 58, size=72)
    if s: x, y = pt(P['ball']); ring(im, x, y, int(105*s))
PW, PH = 205, 160                       # demi-taille d'un panneau d'ombre
def panels(im, out=(), s=0):
    for i, p in enumerate(P['pan']):
        x, y = pt(p); box = (x-PW, y-PH, x+PW, y+PH)
        if i in out:
            m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rounded_rectangle((x-PW-14, y-PH-12, x+PW+14, y+PH+12), 14, fill=175)
            im.paste(INK, (0, 0), m)
        d = ImageDraw.Draw(im)
        if s and i == 2:
            d.rounded_rectangle((x-PW-20, y-PH-18, x+PW+20, y+PH+18), 22, outline='white', width=26)
            d.rounded_rectangle((x-PW-14, y-PH-12, x+PW+14, y+PH+12), 18, outline=RED, width=15)
        elif s: fx, fy = pt(P['flaw'][i]); ring(im, fx, fy, int(48*s), 9)
        badge(im, x-PW+34, y-PH+36, 'ABCD'[i], 36, size=46)
def count_up(im, t):                    # numérote les ballons rouges un par un
    for i, p in enumerate(P['grid']):
        if t > .9 + i*.17:
            x, y = pt(p); d = ImageDraw.Draw(im); d.text((x, y), str(i+1), font=F(92), fill='white', anchor='mm', stroke_width=7, stroke_fill=INK)
def swap(im, s):                        # le passager avant et après
    x, y = pt(P['cab']); y -= 0; q = 88; R = max(2, int(165*s))
    for cx, tag, n in [(320, 'AVANT', 's4_000'), (760, 'APRÈS', S4END)]:
        part = shot(n).crop((int(x-q), int(y-q-12), int(x+q), int(y+q-12))).resize((2*R, 2*R), Image.LANCZOS)
        m = Image.new('L', (2*R, 2*R), 0); ImageDraw.Draw(m).ellipse((0, 0, 2*R-1, 2*R-1), fill=255)
        cy = 1040; im.paste(part, (cx-R, cy-R), m); ring(im, cx, cy, R)
        d = ImageDraw.Draw(im); d.rounded_rectangle((cx-100, cy+R+18, cx+100, cy+R+86), 20, fill=INK); d.text((cx, cy+R+52), tag, font=F(40), fill='white', anchor='mm')
    ring(im, x, y, int(108*s), 12)

def frame(img, level, cap, count=None, total=8, over=None, big=None, prev=None, slide=1):
    im = shot(img).copy()
    if over: over(im)
    if slide < 1:                       # changement de niveau : le nouveau décor glisse
        o = int(W * (1 - slide) ** 3); new = im; im = Image.new('RGB', (W, H))
        im.paste(new, (o, 0)); im.paste(shot(prev), (o - W, 0))
    im = Image.composite(im, Image.new('RGB', (W, H), CREAM), WMASK)
    d = ImageDraw.Draw(im)
    center(d, 150, 'DOSSIER 005 · LA FÊTE FORAINE', F(42), INK)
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
last = lambda k: max(int(f[len(k)+1:-4]) for f in os.listdir('shots') if f.startswith(k + '_'))
S1END, S3END, S4END = (f"{k}_{last(k):03d}" for k in ('s1', 's3', 's4'))
seq = lambda k, t: f"{k}_{min(N(max(0, t)), last(k)):03d}"
loop = lambda t: f's2_{N(t) % 60:03d}'
grow = lambda t: min(1, .4 + 2.4 * t) if t < .25 else 1
def ticks(n):
    for k in range(n): sfx.append(('tick', clock + k))
def timer(dur, img, level, cap, over=None):
    ticks(int(dur)); add(dur, lambda t: frame(img, level, cap, count=max(dur - t, .001), total=dur, over=over), f'q{level}')
def answer(dur, img, level, big, over):
    sfx.append(('ding', clock)); add(dur, lambda t: frame(img(t), level, caption(f'r{level}', t - .1), big=big, over=lambda im: over(im, t)), f'r{level}')

add(4.2, lambda t: frame(seq('s4', t), 0, caption('intro', t - .1), big='4 JEUX DIFFÉRENTS'), 'intro')
# 1 : bonneteau
sfx.append(('whoosh', clock))
for a in P['swaps']: sfx.append(('slide', clock + a))
add(P['mixEnd'] + .1, lambda t: frame(seq('s1', t), 1, caption('n1', t - .1) or ('Suis la balle…' if t > P['mixStart'] else None), prev='s4_126', slide=t/.5), 'n1')
timer(5, S1END, 1, 'Sous quel gobelet ?', cups)
answer(3.4, lambda t: seq('r1', t), 1, 'GOBELET 3 !', lambda im, t: cups(im, grow(t - .45) if t > .45 else 0))
# 2 : ombres chinoises
sfx.append(('whoosh', clock))
s2 = clock
add(3.3, lambda t: frame(loop(t), 2, caption('n2', t - .1), over=panels, prev=f"r1_{last('r1'):03d}", slide=t/.5), 'n2')
ticks(12); voices += [('q2', clock + .1), ('hint', clock + 7.6)]; sfx.append(('hint', clock + 8.7))
add(12, lambda t: frame(loop(3.3 + t), 2, "Quelle est la bonne ombre ?" if t < 7.6 else "Indice : j'en élimine 2 !", count=max(12 - t, .001), total=12,
                        over=lambda im: panels(im, (0, 3) if t > 8.7 else ())))
answer(4.6, lambda t: loop(15.3 + t), 2, "L'OMBRE C !", lambda im, t: panels(im, (), grow(t)))
# 3 : ballons rouges
sfx.append(('whoosh', clock))
add(3.6, lambda t: frame('s3_000', 3, caption('n3', t - .1), over=None, prev=loop(19.9), slide=t/.5), 'n3')
add(P['flight'], lambda t: frame(seq('s3', t), 3, 'Compte les rouges !'))
timer(4, S3END, 3, 'Alors, combien ?')
for i in range(9): sfx.append(('pop', clock + .9 + i*.17))
answer(4.6, lambda t: seq('r3', t), 3, '9 BALLONS ROUGES !', count_up)
# 4 : grande roue
sfx.append(('whoosh', clock))
add(7, lambda t: frame('s4_000', 4, caption('n4', t - .1) or 'Mémorise les passagers !', prev=f"r3_{last('r3'):03d}", slide=t/.5), 'n4')
add(P['turn'], lambda t: frame(seq('s4', t), 4, 'Qui va changer ?'))
timer(4, S4END, 4, 'Qui a changé ?')
answer(4.6, lambda t: S4END, 4, 'LE LAPIN !', lambda im, t: swap(im, grow(t)))
add(5.4, lambda t: frame(S4END, 0, caption('fin', t - .1), big='TON SCORE ? /4'), 'fin')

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
                          '-af', 'loudnorm=I=-14:TP=-1:LRA=11', '-ar', '44100', '-c:a', 'aac', '-b:a', '192k',
                          '-movflags', '+faststart', '-shortest', 'video.mp4'], stdin=subprocess.PIPE)
    with get_context('fork').Pool(4) as pool:
        for data in pool.imap(raw_frame, range(int(round(clock*FPS))), chunksize=8): p.stdin.write(data)
    p.stdin.close(); assert p.wait() == 0
print('duree', round(clock, 1))
