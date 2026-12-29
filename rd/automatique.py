"""Rap Déclassifié • Production autonome, sans dépendance au poste local."""
import os,sys,datetime as dt,hashlib,math,re,json,shutil,tempfile,random
from pathlib import Path
from zoneinfo import ZoneInfo
from concurrent.futures import ThreadPoolExecutor
import habillage
import studio as st,archives as ar,youtube as yt,veille
from PIL import Image,ImageOps,ImageDraw
from textwrap import wrap
PARIS=ZoneInfo('Europe/Paris')
def ok(v):st.check(v,'Dossier insuffisant')
def ai(prompt):return st.ask(prompt)
def pick():
    rows=veille.alertes(veille.news)
    news=[t for _,t,_ in rows]
    ok(news)
    result=ai('À partir de ces titres de presse, identifie jusqu’à cinq artistes ou groupes nommés explicitement, dans tous les genres musicaux et tous les pays. Classe les affaires judiciaires par importance des faits documentés, actualité procédurale, puis notoriété. Écarte les rumeurs sans source. Donne le nom de scène et le titre probable de sa page Wikipédia française sans URL. JSON {"artistes":[{"nom":"...","page":"..."}]} '+str(news))
    for a in result.get('artistes',[])[:5]:
        if not isinstance(a,dict):continue
        n=a.get('nom','')
        if not re.fullmatch(r"[\w .’'-]{2,45}",n) or not re.fullmatch(r"[\w .’'()-]{2,80}",a.get('page','')):continue
        if any(re.search(r'(?<!\w)'+re.escape(n)+r'(?!\w)',t,re.I) for t in news):yield a
def article(url):
    try:return ar.article(url,ARTIST)
    except Exception:return None
def research(a):
    urls=[]
    for lang in ('fr','en'):
        try:urls.extend(ar.refs(a['page'],lang))
        except Exception:continue
    urls=sorted(set(urls),key=lambda u:(not re.search('justice|judicia|court|proc.s|tribunal|plainte|condamn|trial|lawsuit|verdict|judgment|affaire',u,re.I),u))[:32]
    with ThreadPoolExecutor(4) as pool:docs=list(pool.map(article,urls))
    data=[];seen=set()
    for url,doc in zip(urls,docs):
        if not doc or ar.domain(url) in seen:continue
        chunks=[t for t in re.split(r'(?<=[.!?])\s+',doc) if 45<len(t)<425]
        if len(chunks)<2:continue
        if any(len(set(doc.lower().split())&set(old.lower().split()))/max(1,len(set(doc.lower().split())|set(old.lower().split())))>.6 for old in seen_text):continue
        if re.search(r'\bAFP\b',doc) and any(re.search(r'\bAFP\b',x) for x in seen_text):continue
        seen_text.append(doc);seen.add(ar.domain(url))
        data.append(dict(url=url,texte=' '.join(chunks)[:2700]))
        if len(data)==8:break
    ok(len(data)>=3)
    facts=[]
    for d in data:
        info=ai('Extrais jusqu’à huit faits datés et documentés sur '+ARTIST+'. Respecte la vie privée et précise le stade des procédures. Chaque preuve doit être un extrait textuel exact et bref du texte fourni, à usage interne. JSON {"faits":[{"note":"fait précis","preuve":"fragment exact"}]} '+d['texte'])
        for fact in info.get('faits',[])[:8]:
            if isinstance(fact,dict) and 20<=len(fact.get('preuve',''))<=280 and fact['preuve'] in d['texte']:
                facts.append(dict(url=d['url'],note=fact['note'][:190],preuve=fact['preuve']))
    ok(len(facts)>=15 and len(set(f['url'] for f in facts))>=3)
    st.save('sources.json',dict(sujet=ARTIST+' • Enquête judiciaire dans le milieu musical, tous genres. Centrer le récit sur le dossier, la chronologie, les réponses de la défense et les suites connues. Attribuer les allégations et préciser les décisions connues. Un angle précis. Aucun chiffre sans deux sources.',faits=[dict(note=f['note'],url=f['url']) for f in facts]))
    return facts
def verify(plan,facts):
    ok(ARTIST.lower() in plan['titre'].lower())
    review=ai('Le récit doit porter sur une véritable procédure judiciaire liée au monde musical. Vérifie que le même dossier est étayé par au moins deux sources indépendantes, sans compter deux reprises de dépêche. Dates, stade judiciaire, contestations, recours, éléments à décharge et juridiction doivent être cohérents. Refuse les rumeurs, les détails graphiques, les identités de mineurs et les accusations présentées comme établies. Retourne {"valide":true} seulement si les preuves le permettent. '+str([plan['titre'],plan['description'],plan['parties'],facts])[:22000])
    ok(review.get('valide') is True)
    ok(len(set(s['texte'] for c in plan['chapitres'] for s in c['scenes']))==sum(len(c['scenes']) for c in plan['chapitres']))
    for c in plan['chapitres']:
        ids=set(i for s in c['scenes'] for i in s['sources'])
        refs={i:facts[i-1] for i in ids}
        ok(len({x['url'] for x in refs.values()})>=2)
        review=ai('Contrôle indépendant de la rédaction. Vérifie la présomption d’innocence et les attributions. Rejette les citations, paroles, dates et chiffres non recoupés et toute affirmation non étayée par les PREUVES (pas par les notes). La miniature et le titre ne doivent pas tromper. Réponds {"valide":true} seulement si tout est vérifié. '+str([plan['titre'],plan['miniature'],c,refs]))
        ok(review.get('valide') is True)
def collect():
    results=[]
    for item in ar.music(ARTIST):
        if not re.search(r'(?<!\w)'+re.escape(ARTIST)+r'(?!\w)',item['caption'],re.I):continue
        if not re.search('own work|travail personnel|œuvre personnelle|photo|concert|festival|perform',item['caption'],re.I):continue
        dest=Path('stock')/(str(item['id'])+('.jpg' if item['kind']=='image/jpeg' else '.mp4'))
        try:digest=ar.acquire(item,dest)
        except Exception:continue
        if any(i['hash']==digest for i in results):continue
        results.append(dict(item,path=str(dest),hash=digest))
        if len(results)>=30:break
    ok(len(results)>=8)
    return sorted(results,key=lambda m:m.get("synthetic",False))
def assemble(plan,assets):
    pics=[x for x in assets if x['kind']=='image/jpeg' and not x.get('synthetic')]
    ok(pics)
    shutil.copyfile(pics[0]['path'],'portrait.jpg')
    st.thumb(plan['miniature'])
    times=[];parts=[];total=0;idx=0
    for i,c in enumerate(plan['chapitres'],1):
        times.append(st.clock(total)+' '+c['titre'])
        for j,s in enumerate(c['scenes'],1):
            audio=Path(f'cache/v{i}_{j}.wav')
            st.voice(s['texte'],audio)
            secs=st.duration(audio)
            frames=math.ceil(secs*25)
            count=math.ceil(frames/145)
            sub=[]
            for k in range(count):
                n=frames//count+(k<frames%count)
                m=habillage.visuel(assets,s,idx)
                idx+=1
                path=Path(m['path'])
                vf="scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,setsar=1"
                if path.suffix=='.jpg':
                    z='1+0.07*on/'+str(n) if idx%2 else '1.07-0.07*on/'+str(n)
                    vf+=f",zoompan=z='{z}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={n}:s=1920x1080:fps=25"
                else:vf+=',fps=25'
                label='Illustration IA' if m.get('synthetic') else 'Archives'
                credit=f"{label} • {m['author']} • {m['licence']} • {m['id']}"
                Path('credit.txt').write_text(credit[:138],encoding='utf8')
                vf+=",drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:textfile=credit.txt:expansion=none:x=45:y=h-62:fontsize=21:fontcolor=white:box=1:boxcolor=black@0.65:boxborderw=9"
                p=Path(f'cache/t{k}.mp4')
                st.ff('-i',path,'-an','-vf',vf,'-frames:v',n,'-c:v','libx264','-preset','veryfast','-pix_fmt','yuv420p',p)
                sub.append(p)
            out=Path(f'cache/s{i}_{j}.mkv')
            st.concat(sub,audio,out,frames/25)
            total+=frames/25;parts.append(out)
    ok(total>0)
    st.listing(parts)
    st.ff('-f','concat','-safe',0,'-i','cache/list.txt','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart','montage.mp4')
    musique=habillage.mix(ARTIST,plan,total)
    yt.short()
    desc=plan['description']+'\n\n'+'\n'.join(times)+'\n\nSources\n'+'\n'.join(dict.fromkeys(f['url'] for f in plan['faits']))
    credits='\nNarration de synthèse. Archives recadrées et illustrations signalées à l’écran. Licences des adaptations indiquées ci-dessous.\n'+'\n'.join(m['author']+' '+m['licence']+' '+m['source'] for m in assets)
    for lic in sorted(set(m['licence'] for m in assets)):
        if lic.startswith('CC BY'):credits+='\nhttps://creativecommons.org/licenses/'+lic.split()[1].lower()+'/'+lic.split()[2]+'/'
    credits+=musique
    st.save('youtube.json',dict(title=plan['titre'],description=desc+credits))
    Path('credits.txt').write_text(credits,encoding='utf8')
    ok(len((desc+credits).encode())<=4800)
    for name in ['montage.mp4','short.mp4']:
        st.run('ffmpeg','-v','error','-xerror','-i',name,'-f','null','-')
def history(api):
    pl=api.channels().list(part='contentDetails',mine=True).execute()['items'][0]['contentDetails']['relatedPlaylists']['uploads']
    return [v['snippet']['title'].lower() for v in api.playlistItems().list(part='snippet',playlistId=pl,maxResults=50).execute().get('items',[])]
if __name__=='__main__':
    api=yt.api()
    previous=history(api)
    if os.getenv('RD_MODE')!='AUTO' and any(t.startswith('rap déclassifié |') for t in previous):sys.exit('Pilote déjà présent')
    for candidate in pick():
        ARTIST=candidate['nom']
        if any(ARTIST.lower() in t for t in previous):continue
        seen_text=[]
        with tempfile.TemporaryDirectory() as work:
            os.chdir(work)
            Path('stock').mkdir();Path('cache').mkdir()
            try:
                assets=collect()+list(habillage.illustrations(ARTIST))
                proofs=research(candidate)
                st.prepare()
                plan=st.read('episode.json')
                verify(plan,proofs)
                assemble(plan,assets)
            except Exception as error:
                print('Dossier écarté',type(error).__name__,flush=True)
                os.chdir(st.ROOT);continue
            yt.drafts()
            os.chdir(st.ROOT)
            break
    else:sys.exit('Aucun sujet suffisamment étayé ou illustré')
