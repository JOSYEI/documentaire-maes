"""Catalogue des fonds musicaux générés par ACE-Step (instrumentales originales)."""
import json
from pathlib import Path
LIB = Path(__file__).resolve().parent.parent / 'mediatheque'
AMBIANCES = {'fond_portrait':'portrait','fond_ascension':'ascension','fond_enquete':'enquete',
             'fond_justice':'justice','fond_recueillement':'recueillement','fond_conclusion':'conclusion'}
rows = []
for p in sorted(LIB.iterdir()):
    if p.suffix.lower() not in ('.mp3','.wav','.flac','.m4a'): continue
    mood = AMBIANCES.get(p.stem)
    if not mood: continue
    rows.append(dict(fichier=p.name, type='fond', ambiance=[mood], style=['neutre'],
                     credit='ACE-Step 1.5 • instrumental original généré pour Rap Déclassifié',
                     autorise_youtube=True))
(LIB / 'catalogue.json').write_text(json.dumps(rows, ensure_ascii=False, indent=1), 'utf8')
print(f'{len(rows)} fonds catalogués')
