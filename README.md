# Trouve l'anomalie

Vidéos TikTok verticales : quatre pièces, une anomalie par pièce, réponse montrée à chaque niveau.

## dossier-2
Cuisine (la bouilloire disparaît), bureau (le livre bleu devient orange), miroir (le reflet de la plante disparaît), salon la nuit (la porte s'ouvre lentement, puis deux yeux apparaissent).

- `dossier-2.mp4` : vidéo finale, 1080x1920, 30 i/s, voix comprise. `miniature.jpg` : miniature.
- `sources/voix.mp3` : la prise de voix (ElevenLabs, voix Hugo, eleven_v4).
- `sources/s1.py` à `s4.py`, `lib.py`, `go.py` : pièces 3D (Blender, module Python `bpy`).
- `sources/plan.py` : découpe de la voix, minutage, sous-titres. `film.py` : montage. `son.py` : musique, bruitages, mixage.

## Refaire la vidéo
Python 3.13, ffmpeg, police Inter Display.
```
cd dossier-2/sources
pip install bpy numpy pillow opencv-python-headless
mkdir r out && python go.py a        # rendu des images, environ 45 min sur 4 coeurs
python son.py && python film.py v 0 2256 video.mp4
ffmpeg -i video.mp4 -i mix.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart dossier-2.mp4
```

## dossier-8
La papeterie, « Dans ta tête » (74,5 s, publié sous le numéro « DOSSIER 7 ») : papier plié et coupé (C), cube à replier (A), objet tourné (D), dé qui roule (B).
Refaire : `cd dossier-8/sources && npm i && node shots.js` (1 min), `python3 montage.py` (1 min), `python3 miniature.py`. Au rendu, la console vérifie que chaque niveau n'a qu'une bonne réponse.

## dossier-008-le-coffre
Le coffre, « Craque le coffre » (78,6 s, affiché « DOSSIER 009 » à la demande de Nico) : clé et goupilles (B), balances (8 billes, C), code à trois chiffres (375, D), laser et miroirs qui pivotent (A).
Refaire : `cd dossier-008-le-coffre/sources && npm i && node shots.js` (1 min), `python3 montage.py` (1 min), `python3 miniature.py`. Au rendu, la console vérifie que le code est unique et où sort le laser.

## dossier-009-le-musee
Le musée, « Tes yeux te mentent » (77 s, « DOSSIER 009 ») : quatre illusions d'optique prouvées à l'image. Barre derrière la colonne (C), barres à flèches (D), damier et ombre (A), boules rayées (2 couleurs, B).
Refaire : `cd dossier-009-le-musee/sources && npm i && node shots.js` (1 min), `python3 montage.py` (1 min), `python3 miniature.py`. Au rendu, la console vérifie la barre la plus longue et l'égalité des gris.
