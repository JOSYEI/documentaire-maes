"""Recherche de documents réutilisables. Aucun média découvert sur un réseau social."""
from pathlib import Path
from urllib.parse import urlparse,urljoin,quote
import json,re,time,requests
from bs4 import BeautifulSoup
from PIL import Image,ImageOps
from io import BytesIO
from subprocess import check_output
import hashlib
UA={'User-Agent':'RapDeclassifie/1.0 (https://github.com/JOSYEI/documentaire-maes)'}
def get(url,params=None,size=4000000):
    with requests.get(url,headers=UA,params=params,timeout=18,allow_redirects=False,stream=True) as r:
        if r.status_code!=200:raise ValueError(r.status_code)
        data=bytearray()
        for b in r.iter_content(65536):
            data.extend(b)
            if len(data)>size:raise ValueError('Taille')
        return bytes(data)
def clean(v):
    return BeautifulSoup(v.get('value',''),'html.parser').get_text(' ',strip=True)
def search(q):
    args=dict(action='query',format='json',generator='search',gsrnamespace=6,gsrlimit=40,gsrsearch='"'+q+'" filetype:bitmap|video',prop='imageinfo',iiprop='url|extmetadata|size|mime',iiextmetadatalanguage='fr')
    pages=json.loads(get('https://commons.wikimedia.org/w/api.php',args)).get('query',{}).get('pages',{})
    for p in sorted(pages.values(),key=lambda x:x.get('index',99)):
        info=p['imageinfo'][0]
        meta=info.get('extmetadata',{})
        name=p['title'][5:]
        desc=(clean(meta.get('ImageDescription',{}))+' '+clean(meta.get('Categories',{})))[:1400]
        lic=clean(meta.get('LicenseShortName',{}))
        author=clean(meta.get('Artist',{}))
        url=info['url']
        if urlparse(url).hostname!='upload.wikimedia.org' or not url.startswith('https://'):continue
        if not re.fullmatch(r'CC BY(-SA)? (2.0|2.5|3.0|4.0)|CC0|Public domain',lic):continue
        if not author or len(author)>100 or re.search('unknown|no machine|inconnu',author,re.I):continue
        if not re.search(r'(?<!\w)'+re.escape(q)+r'(?!\w)',name.replace('_',' ')+' '+desc,re.I):continue
        if info['width']<640 or info['height']<480 or info['size']>45000000:continue
        synthetic=bool(re.search(r'ai.generated|generative|midjourney|stable.diffusion|dall.e|artificial.intelligence|generated with AI|généré.e? par IA',name+' '+desc,re.I))
        if re.search(r'logo|fan.art|affiche|poster|screenshot|fake|deepfake',name+' '+desc,re.I):continue
        if info['mime'] not in ['image/jpeg','video/webm']:continue
        if info['mime']=='video/webm' and re.search('music|concert|song|performance|clip|live|musique',name+' '+desc,re.I):continue
        yield dict(synthetic=synthetic,id=p['pageid'],title=name,author=author,licence=lic,source='https://commons.wikimedia.org/?curid='+str(p['pageid']),file=url,kind=info['mime'],caption=desc)
def acquire(item,dest):
    data=get(item['file'],size=45000000)
    if item['kind']=='image/jpeg':
        with Image.open(BytesIO(data)) as img:
            if img.width*img.height>45000000:raise ValueError('Dimensions')
            img=ImageOps.exif_transpose(img).convert('RGB')
            img.thumbnail((3200,3200));img.save(dest,quality=95)
    else:
        import subprocess
        temp=Path('archive.webm')
        temp.write_bytes(data)
        try:
            subprocess.run(['ffmpeg','-loglevel','error','-y','-i',str(temp),'-an','-t','8','-vf','scale=1280:-2','-pix_fmt','yuv420p',str(dest)],check=True,timeout=100)
        finally:temp.unlink(missing_ok=True)
        if float(check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(dest)]))<6:
            Path(dest).unlink();raise ValueError('Clip court')
    return hashlib.sha256(data).hexdigest()

def music(q):
    for item in search(q):
        text=item['title']+' '+item['caption']
        if re.search(r'military|army|soldier|combat|marines|emergency|police|weapon|munitions|smoke grenade|air force|defense|navy|militaire|mugshot',text,re.I):continue
        if not re.search(r'guitarist|composer|compositeur|orchestre|pianist|violinist|soprano|baryton|bassist|drummer|auteur.compositeur|disc jockey|musical group|rock band|groupe de musique|rappeu|rapper|rap artist|artiste musical|chanteur|hip hop music|rappers from|hip.hop|concert|festival|performing|musicien|chanteu|scène|musician|singer|on stage|en scène|live at',text,re.I):continue
        yield item
PRESSE=['justice.fr','justice.gouv.fr','courdecassation.fr','cours-appel.justice.fr','justice.gov','judiciary.uk','bbc.com','theguardian.com','reuters.com','apnews.com','billboard.com','rollingstone.com','france24.com','classical-music.com','lemonde.fr','leparisien.fr','ouest-france.fr','francetvinfo.fr','radiofrance.fr','rts.ch','afp.com','revue21.fr','snepmusique.com','telerama.fr','liberation.fr','france24.com','lalibre.be','bfmtv.com','booska-p.com','lesinrocks.com','lefigaro.fr','rap2france.com','rfi.fr','franceinfo.fr','20minutes.fr','letemps.ch','rtbf.be','lepoint.fr','lequipe.fr','tsugi.fr','konbini.com']
def domain(url):
    host=urlparse(url).hostname or ''
    return next((d for d in PRESSE if host==d or host.endswith('.'+d)),None)
def refs(name,language="fr"):
    page=BeautifulSoup(get('https://'+language+'.wikipedia.org/wiki/'+quote(name.replace(' ','_')),size=8000000),'html.parser')
    links={}
    for a in page.select('a.external[href]'):
        url=a['href'].split('#')[0]
        if url.startswith('https://') and domain(url):links.setdefault(domain(url),[]).append(url)
    return [ls[i] for i in range(3) for ls in links.values() if len(ls)>i][:24]
def article(url,artist):
    if not domain(url):return
    page=BeautifulSoup(get(url,size=6000000),'html.parser')
    body=page.select('article p') or page.select('main p')
    clean=' '.join(' '.join(t.stripped_strings) for t in body)
    if len(clean)<850 or artist.lower() not in clean.lower():return
    return clean[:6000]
