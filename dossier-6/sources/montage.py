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
VO = {'intro': (0, 3.85), 'n1': (5.15, 9.5), 'q1': (10.68, 12.4), 'r1': (13.5, 16.5), 'n2': (17.38, 20.65), 'q2': (21.6, 22.95),
      'r2': (24.1, 26.95), 'n3': (27.68, 32.4), 'q3': (33.3, 34.35), 'r3': (35.46, 39.35), 'n4': (40.1, 47.65), 'q4': (48.68, 49.5),
      'r4': (50.6, 53.4), 'fin': (54.27, 58.48)}
# (début dans la phrase, sous-titre)
TXT = {'intro': [(0, "Quelqu'un vole les gâteaux !"), (2.15, 'À toi de démasquer le coupable.')],
       'n1': [(0, 'Niveau 1'), (1.15, "C'était un gâteau à la myrtille."), (3.1, 'Regarde bien les suspects.')],
       'r1': [(0, "C'est le cochon !"), (1.2, 'Il a encore du bleu sur le museau.')],
       'n2': [(0, 'Niveau 2'), (1.2, 'Le voleur a laissé des traces de pas.')],
       'r2': [(0, "C'est le poussin !"), (1.3, 'Trois doigts, comme les traces.')],
       'n3': [(0, 'Niveau 3'), (1.25, "L'un des trois ment."), (2.8, "Compare ce qu'ils disent avec la pièce.")],
       'r3': [(0, "C'est le renard !"), (1.2, "La plante est toute sèche, il ne l'a jamais arrosée.")],
       'n4': [(0, 'Niveau 4, le plus sournois !'), (2.4, "La lumière va s'éteindre."), (4.2, 'Le voleur quittera sa place :'), (6.15, "ses yeux n'y brilleront plus.")],
       'r4': [(0, "C'est le panda !"), (1.2, 'Sa place est restée toute noire.')],
       'fin': [(0, 'Ton score sur 4 ?'), (1.2, 'Écris-le en commentaire'), (2.5, 'et abonne-toi pour la prochaine enquête !')]}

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
def tags(im, level):                    # numéro de chaque suspect, sur le ventre
    for i, p in enumerate(P['heads'][str(level)]):
        x, y = pt(p); badge(im, x, y + (128 if level != 2 else 118), str(i+1), 34 if level != 2 else 30, size=44 if level != 2 else 38)
def lens(im, img, src, at, s, q=80, r=165):    # loupe sur un détail
    x, y = src; R = max(2, int(r*s))
    part = shot(img).crop((int(x-q), int(y-q), int(x+q), int(y+q))).resize((2*R, 2*R), Image.LANCZOS)
    m = Image.new('L', (2*R, 2*R), 0); ImageDraw.Draw(m).ellipse((0, 0, 2*R-1, 2*R-1), fill=255)
    im.paste(part, (int(at[0]-R), int(at[1]-R)), m); ring(im, *at, R)
def ans1(im, t, img):
    tags(im, 1); x, y = pt(P['smear']); lens(im, img, (x, y-20), (x, y-330), grow(t), 72, 180); ring(im, *pt(P['heads']['1'][1]), 118, 12); tags(im, 1)
def ans2(im, t, img):
    tags(im, 2); x, y = pt(P['feet'][2]); a, b = pt(P['print'])
    lens(im, img, (x, y), (775, 1405), grow(t), 85, 145); lens(im, img, (a, b), (300, 1405), grow(t), 85, 145); ring(im, x, y-155, 100, 12); tags(im, 2)
SAY = ["J'ai arrosé la plante.", 'Je buvais mon thé.', 'Je regardais la pluie.']
def bubbles(im, n=3):
    d = ImageDraw.Draw(im); f = F(37)
    for i, p in list(enumerate(P['bub']))[:n]:
        x, y = pt(p); x = min(max(x, 205), 875); w, h = 158, 74
        d.polygon([(x-24, y+h-6), (x+24, y+h-6), (pt(p)[0], y+h+42)], fill=INK); d.rounded_rectangle((x-w-5, y-h-5, x+w+5, y+h+5), 32, fill=INK)
        d.rounded_rectangle((x-w, y-h, x+w, y+h), 28, fill='white'); d.polygon([(x-16, y+h-8), (x+16, y+h-8), (pt(p)[0], y+h+28)], fill='white')
        a, b = SAY[i].rsplit(' ', 2 if i != 1 else 1)[0], None
        ws = SAY[i].split(); k = 2; l1, l2 = ' '.join(ws[:k]), ' '.join(ws[k:])
        d.text((x, y-25), l1, font=f, fill=INK, anchor='mm'); d.text((x, y+25), l2, font=f, fill=INK, anchor='mm')
def ans3(im, t, img):
    bubbles(im); tags(im, 3); x, y = pt(P['plant']); ring(im, x, y, int(175*grow(t))); ring(im, *pt(P['heads']['3'][0]), 128, 12); tags(im, 3)
def ans4(im, t, img):
    x, y = pt(P['heads']['4'][2]); ring(im, x, y + 40, int(135*grow(t)))
    d = ImageDraw.Draw(im); d.text((x, y+40), '?', font=F(130), fill='white', anchor='mm')

def frame(img, level, cap, count=None, total=8, over=None, big=None, prev=None, slide=1):
    im = shot(img).copy()
    if over: over(im)
    if slide < 1:                       # changement de niveau : le nouveau décor glisse
        o = int(W * (1 - slide) ** 3); new = im; im = Image.new('RGB', (W, H))
        im.paste(new, (o, 0)); im.paste(shot(prev), (o - W, 0))
    im = Image.composite(im, Image.new('RGB', (W, H), CREAM), WMASK)
    d = ImageDraw.Draw(im)
    center(d, 150, 'DOSSIER 006 · LA PÂTISSERIE', F(42), INK)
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
def level(l, ann, look, img, ans_img, big, cap, over, ans, r, prev, first=None):
    """annonce, recherche avec chrono, réponse"""
    sfx.append(('whoosh', clock)); s0 = clock
    add(ann, lambda t: frame(loop(img, s0 + t), l, caption(f'n{l}', t - .1), over=first and (lambda im: first(im, t)) or over, prev=prev, slide=t/.5), f'n{l}')
    search(l, look, img, cap, over)
    solve(l, ans_img, big, ans, r)
def search(l, dur, img, cap, over):
    for k in range(dur): sfx.append(('tick', clock + k))
    s = clock; add(dur, lambda t: frame(loop(img, s + t), l, cap, count=max(dur - t, .001), total=dur, over=over), f'q{l}')
def solve(l, img, big, ans, r):
    s = clock; sfx.append(('ding', s))
    add(r, lambda t: frame(loop(img, s + t), l, caption(f'r{l}', t - .1), big=big, over=lambda im: ans(im, t, loop(img, s + t))), f'r{l}')

add(4.2, lambda t: frame(loop('s1', t), 0, caption('intro', t - .1), big='TROUVE LE COUPABLE'), 'intro')
level(1, 4.7, 10, 's1', 's1', 'LE COCHON !', 'Qui est le coupable ?', lambda im: tags(im, 1), ans1, 4, 's1_006')
level(2, 3.6, 10, 's2', 's2', 'LE POUSSIN !', 'À qui sont ces traces ?', lambda im: tags(im, 2), ans2, 4, 's1_000')
b3 = lambda im: (bubbles(im), tags(im, 3))
for i in range(3): sfx.append(('pop', clock + 1.4 + .5*i))
level(3, 5.2, 14, 's3', 's3', 'LE RENARD MENT !', 'Qui est le menteur ?', b3, ans3, 5, 's2_000',
      first=lambda im, t: (bubbles(im, max(0, min(3, int((t - .9) / .5)))), tags(im, 3)))
sfx.append(('whoosh', clock)); s4 = clock
add(8, lambda t: frame(loop('a4', s4 + t), 4, caption('n4', t - .1), over=lambda im: tags(im, 4), prev='s3_000', slide=t/.5), 'n4')
sfx.append(('off', clock)); D = P['dark']
for a in P['blinks']: sfx.append(('blink', clock + a))
add(D, lambda t: frame(f'n4_{min(N(t), D*FPS-1):03d}', 4, 'Quelle place reste noire ?', over=lambda im: tags(im, 4)))
sfx.append(('off', clock)); search(4, 5, 'b4', 'Qui a bougé ?', lambda im: tags(im, 4))
solve(4, 'r4', 'LE PANDA !', ans4, 4.4)
s5 = clock
add(5.4, lambda t: frame(loop('b4', s5 + t), 0, caption('fin', t - .1), big='TON SCORE ? /4'), 'fin')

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
                          '-af', 'loudnorm=I=-14:TP=-1:LRA=11', '-ar', '44100', '-c:a', 'aac', '-b:a', '192k',
                          '-movflags', '+faststart', '-shortest', 'video.mp4'], stdin=subprocess.PIPE)
    with get_context('fork').Pool(4) as pool:
        for data in pool.imap(raw_frame, range(int(round(clock*FPS))), chunksize=8): p.stdin.write(data)
    p.stdin.close(); assert p.wait() == 0
print('duree', round(clock, 1))
