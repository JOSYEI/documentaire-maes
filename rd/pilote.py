"""Pilote Rap Déclassifié — produit le documentaire 16:9 et le short, sans YouTube."""
import os, sys, shutil, tempfile
from pathlib import Path
import automatique as A
import studio as st, habillage

def main():
    out = st.ROOT.parent / 'livrables'
    out.mkdir(exist_ok=True)
    for candidate in A.pick():
        A.ARTIST = candidate['nom']
        A.seen_text = []
        with tempfile.TemporaryDirectory() as work:
            os.chdir(work)
            Path('stock').mkdir(); Path('cache').mkdir()
            try:
                assets = A.collect() + list(habillage.illustrations(A.ARTIST))
                proofs = A.research(candidate)
                st.prepare()
                plan = st.read('episode.json')
                A.verify(plan, proofs)
                A.assemble(plan, assets)
            except Exception as e:
                print('Dossier écarté', A.ARTIST, type(e).__name__, str(e)[:200], flush=True)
                os.chdir(st.ROOT); continue
            for name in ('montage.mp4','short.mp4','miniature.jpg','youtube.json','credits.txt','episode.json','decoupage.txt'):
                p = Path(name)
                if p.is_file(): shutil.copy(p, out / name)
            os.chdir(st.ROOT)
            print('LIVRÉ', A.ARTIST, flush=True)
            return
    sys.exit('Aucun sujet suffisamment étayé ou illustré')

if __name__ == '__main__':
    main()
