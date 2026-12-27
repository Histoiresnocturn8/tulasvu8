from PIL import Image, ImageDraw, ImageFont
F = lambda s: ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Black.otf', s)
INK, YEL = (20, 22, 30), (255, 210, 50)
im = Image.open('night.jpg').convert('RGB'); d = ImageDraw.Draw(im)
def fit(text, width):
    s = 100
    while F(s+2).getlength(text) <= width: s += 2
    return F(s)
d.rounded_rectangle((286, 353, 793, 487), 67, fill=YEL)
d.text((540, 420), 'DOSSIER 3', font=F(78), fill=INK, anchor='mm')
for text, y, width, col in [('TROUVE', 1288, 780, 'white'), ("L'INTRUS", 1474, 886, YEL)]:
    f = fit("L'ANOMALIE" if text != 'TROUVE' else text, width)  # même taille que les autres miniatures
    d.text((540, y+10), text, font=f, fill=(12, 13, 18), anchor='mm', stroke_width=20, stroke_fill=(12, 13, 18))
    d.text((540, y), text, font=f, fill=col, anchor='mm', stroke_width=20, stroke_fill=INK)
im.save('../miniature-difficile.jpg', quality=93)
