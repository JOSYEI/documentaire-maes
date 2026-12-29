"""Sélection éditoriale et mixage des enregistrements fournis."""
from pathlib import Path
import re,json,os,unicodedata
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

def normal(value):
    text=unicodedata.normalize('NFKD',str(value).casefold())
    return ' '.join(re.findall(r'[a-z0-9]+',''.join(c for c in text if not unicodedata.combining(c))))

def tags(row,key):
    v=row.get(key,[])
    return {normal(x) for x in (v if isinstance(v,list) else [v]) if x}

GENRES={
    'rap':r'rap|rappeu\w+|hip hop|drill|trap',
    'drill':r'drill','trap':r'trap','pop':r'pop|k pop',
    'rnb':r'rnb|r b|rhythm and blues','soul':r'soul',
    'rock':r'rock|punk|grunge','metal':r'metal|heavy metal',
    'reggae':r'reggae|dub','dancehall':r'dancehall',
    'afrobeat':r'afrobeats?|afropop','latino':r'reggaeton|salsa|bachata|musique latine',
    'electro':r'electro\w*|techno|house|edm','jazz':r'jazz',
    'classique':r'opera|soprano|symphoni\w+|musique classique',
    'country':r'country','chanson':r'chanson francaise|variete francaise',
    'zouk':r'zouk','rai':r'rai'}
def styles(artist,plan):
    text=normal(' '.join([plan.get('titre',''),plan.get('description','')]+
        [f.get('note','') for f in plan.get('faits',[]) if normal(artist) in normal(f.get('note',''))]))
    return {g for g,pattern in GENRES.items() if re.search(r'\b(?:'+pattern+r')\b',text)}

def ambiance(chapter,last):
    text=normal(chapter['titre']+' '+' '.join(s['texte'] for s in chapter['scenes']))
    for mood,terms in [
        ('recueillement',r'deces|deuil|hommage|victimes?|agression|violences?|meurtre|mort'),
        ('justice',r'tribunal|verdict|proces|jugement|acquittement|condamn\w*|audience|relaxe|avocat|parquet'),
        ('enquete',r'enquete\w*|indices?|dossier|preuves?|police|interpell\w*|plainte|perquisition'),
        ('ascension',r'concert|tournee|album|succes|charts|platine|disque d or|scene|festival')]:
        if re.search(r'\b(?:'+terms+r')\b',text):return mood
    return 'conclusion' if last else 'portrait'

def choisir(beds,artist,genres,mood,usage,previous):
    scores=[]
    for m in beds:
        artistes=tags(m,'artiste')
        if artistes and normal(artist) not in artistes:continue
        moods=tags(m,'ambiance')
        if moods and mood not in moods and 'neutre' not in moods:continue
        if mood in ('justice','recueillement') and not moods:continue
        gs=tags(m,'style')
        if gs and not (gs & genres) and 'neutre' not in gs and not artistes:continue
        key=m['path']
        score=12*(mood in moods)+6*bool(artistes)+3*len(gs & genres)
        scores.append((score-4*(key==previous),-usage.get(key,0),key,m))
    return max(scores,key=lambda t:t[:3])[3] if scores else None

def mix(artist,plan,total):
    items=[x for x in catalogue() if Path(x['path']).suffix.lower() in ('.mp3','.wav','.flac','.m4a')]
    tracks=[x for x in items if x.get('type')=='extrait' and x.get('artiste','').casefold()==artist.casefold()]
    beds=[x for x in items if x.get('type')=='fond']
    if not tracks and not beds:return ''
    inputs=['-i','montage.mp4']
    filters=[];labels=['[0:a]'];credits=[]
    def add(m,start,length,bed=False,level=-32):
        idx=len(labels)
        if bed:inputs.extend(['-stream_loop','-1'])
        inputs.extend(['-ss',str(max(0,float(m.get('debut',0)))),'-i',m['path']])
        filters.append(f'[{idx}:a]atrim=duration={length},asetpts=PTS-STARTPTS,loudnorm=I={level if bed else -24}:TP=-3:LRA=9,aresample=48000,afade=t=in:d={min(length/3,1.2 if bed else .15)},afade=t=out:st={max(0,length-min(length/3,1.2 if bed else .25))}:d={min(length/3,1.2 if bed else .25)},adelay={round(start*1000)}:all=1[a{idx}]')
        labels.append(f'[a{idx}]');credits.append(m['credit'])
    genres=styles(artist,plan)
    usage={};previous=None;cursor=0
    for i,chapter in enumerate(plan['chapitres'],1):
        start=cursor
        for j in range(1,len(chapter['scenes'])+1):
            cursor+=st.duration(f'cache/s{i}_{j}.mkv')
        end=min(total,cursor)
        mood=ambiance(chapter,i==len(plan['chapitres']))
        if tracks and mood in ('portrait','ascension') and end-start>=3:
            m=tracks.pop(0)
            length=max(2,min(3,float(m.get('duree',2.5))))
            if st.duration(m['path'])>=float(m.get('debut',0))+length:
                add(m,start,length)
                start+=length
        bed=choisir(beds,artist,genres,mood,usage,previous)
        if bed and end-start>.5:
            add(bed,start,end-start,True,{'justice':-36,'recueillement':-39,'enquete':-34}.get(mood,-32))
            previous=bed['path']
            usage[previous]=usage.get(previous,0)+1
        else:previous=None
    if not credits:return ''
    filters.append(''.join(labels)+f'amix=inputs={len(labels)}:duration=first:normalize=0,alimiter=limit=0.95[a]')
    st.ff(*inputs,'-filter_complex',';'.join(filters),'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart','mix.mp4')
    os.replace('mix.mp4','montage.mp4')
    return '\nMusique\n'+'\n'.join(dict.fromkeys(credits))
