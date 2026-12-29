"""Sélection éditoriale et mixage des enregistrements fournis."""
from pathlib import Path
import re,json,os
import studio as st

LIB=st.ROOT.parent/'mediatheque'
def catalogue():
    manifest=LIB/'catalogue.json'
    if not manifest.is_file():return []
    items=[]
    for row in json.loads(manifest.read_text('utf8')):
        path=(LIB/row['fichier']).resolve()
        if not path.is_relative_to(LIB.resolve()) or not path.is_file():continue
        if row.get('autorise_youtube') is not True or not row.get('credit'):continue
        items.append(dict(row,path=str(path)))
    return items

def mots(s):return set(re.findall(r'\w{4,}',s.casefold()))
def visuel(assets,scene,index):
    keywords=mots(scene['visuel']+' '+scene['texte'])
    def score(m):return len(keywords&mots(m['title']+' '+m['caption']))
    photos=[m for m in assets if not m.get('synthetic')]
    extras=[m for m in assets if m.get('synthetic') and score(m)>0]
    pool=extras if extras and index%6==5 else photos
    pool=sorted(pool,key=lambda m:(-score(m),m.get('usage',0)))
    chosen=min(pool,key=lambda m:2*m.get('usage',0)-score(m))
    chosen['usage']=chosen.get('usage',0)+1
    return chosen

def illustrations(artist):
    for i,m in enumerate(catalogue()):
        if m.get('type')!='illustration' or m.get('artiste','').casefold()!=artist.casefold():continue
        p=Path(m['path'])
        if p.suffix.lower() not in ('.jpg','.jpeg','.mp4'):continue
        if p.suffix.lower()=='.mp4' and st.duration(p)<6:continue
        yield dict(id='IA-'+str(i),title=m['contexte'],caption=m['contexte'],path=str(p),synthetic=True,author=m['credit'],licence='Illustration IA',source='',kind='image/jpeg' if p.suffix.lower()!='.mp4' else 'video/mp4')

def mix(artist,plan,total):
    items=[x for x in catalogue() if Path(x['path']).suffix.lower() in ('.mp3','.wav','.flac','.m4a')]
    tracks=[x for x in items if x.get('type')=='extrait' and x.get('artiste','').casefold()==artist.casefold()]
    beds=[x for x in items if x.get('type')=='fond']
    if not tracks and not beds:return ''
    inputs=['-i','montage.mp4']
    filters=[];labels=['[0:a]'];credits=[]
    def add(m,start,length,bed=False):
        idx=len(labels)
        if bed:inputs.extend(['-stream_loop','-1'])
        inputs.extend(['-ss',str(max(0,float(m.get('debut',0)))),'-i',m['path']])
        filters.append(f'[{idx}:a]atrim=duration={length},asetpts=PTS-STARTPTS,loudnorm=I={-32 if bed else -24}:TP=-3:LRA=9,aresample=48000,afade=t=in:d=0.15,afade=t=out:st={max(0,length-.25)}:d=0.25,adelay={round(start*1000)}:all=1[a{idx}]')
        labels.append(f'[a{idx}]');credits.append(m['credit'])
    if beds:add(beds[0],0,total,True)
    cursor=0
    for i,chapter in enumerate(plan['chapitres'],1):
        if tracks and total-cursor>=3:
            m=tracks.pop(0)
            length=max(2,min(3,float(m.get('duree',2.5))))
            if st.duration(m['path'])>=float(m.get('debut',0))+length:add(m,cursor,length)
        for j in range(1,len(chapter['scenes'])+1):cursor+=st.duration(f'cache/s{i}_{j}.mkv')
    if not credits:return ''
    filters.append(''.join(labels)+f'amix=inputs={len(labels)}:duration=first:normalize=0,alimiter=limit=0.95[a]')
    st.ff(*inputs,'-filter_complex',';'.join(filters),'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart','mix.mp4')
    os.replace('mix.mp4','montage.mp4')
    return '\nMusique\n'+'\n'.join(dict.fromkeys(credits))
