"""Larghezze dei caratteri usati sulle carte, in millesimi di em: servono a sapere quante righe occupa un testo prima di disegnarlo.

Uso: python3 metriche.py > ../src/dati/metriche.json   (servono fonttools e brotli)
"""
import json
import pathlib

from fontTools.ttLib import TTFont

BASE = pathlib.Path(__file__).resolve().parent.parent / 'node_modules/@fontsource'
FONT = {'nome': 'alegreya/files/alegreya-latin-800-normal', 'testo': 'alegreya-sans/files/alegreya-sans-latin-500-normal', 'forte': 'alegreya-sans/files/alegreya-sans-latin-800-normal',
        'stretto': 'noto-serif-stretto', 'corsivo': 'noto-serif-stretto-corsivo', 'jost': 'jost-600', 'jostforte': 'jost-800'}       # le vesti del Caveau
CARATTERI = [chr(i) for i in range(32, 127)] + list('àèéìòùÀÈÉÌÒÙ«»·×’“”…')

fuori = {}
for chiave, file in FONT.items():
    f = TTFont((BASE if '/' in file else BASE.parent.parent / 'src/caratteri') / (file + '.woff2'))
    nomi, larghe, em = f.getBestCmap(), f['hmtx'], f['head'].unitsPerEm
    fuori[chiave] = {c: round(larghe[nomi[ord(c)]][0] * 1000 / em) for c in CARATTERI if ord(c) in nomi}
print(json.dumps(fuori, ensure_ascii=False, separators=(',', ':')))
