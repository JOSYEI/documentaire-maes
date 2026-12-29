"""Rap Déclassifié — veille publique, sans connexion YouTube."""
from datetime import datetime,timedelta
from zoneinfo import ZoneInfo
from urllib.request import urlopen
from urllib.parse import quote_plus
from xml.etree import ElementTree as ET
import os,json,html,re
from pathlib import Path
MUSIQUE='(musique OR chanteur OR chanteuse OR musicien OR artiste OR rappeur OR DJ OR producteur OR label OR festival)'
JUSTICE='(procès OR tribunal OR parquet OR condamnation OR acquittement OR plainte OR enquête OR appel OR jugement)'
def alertes(fetch):
    out=[]
    for q in [MUSIQUE+' '+JUSTICE+' when:7d','(singer OR musician OR band OR "record label") (trial OR lawsuit OR verdict OR court) when:7d']:
        try:out.extend(fetch(q))
        except Exception:continue
    return list(dict.fromkeys(out))
def news(q):
    url='https://news.google.com/rss/search?q='+quote_plus(q)+'&hl=fr&gl=FR&ceid=FR:fr'
    with urlopen(url,timeout=20) as r:root=ET.fromstring(r.read(3000000))
    return [(e.findtext('source',''),e.findtext('title',''),e.findtext('link','')) for e in root.findall('./channel/item') if e.findtext('link','').startswith('https://news.google.com/')][:30]
def build(now,fetch=news):
    sunday=now.date()+timedelta(days=6-now.weekday())
    cat,title,q='Justice et musique','Enquêtes de la semaine',MUSIQUE+' '+JUSTICE+' when:7d'
    lines=['# Rap Déclassifié','',f'**Rap Déclassifié | {title}**','',f'{cat} · {sunday:%d/%m/%Y} à 18 h 30 (Paris) · créneau de test, aucune publication programmée.',
           '','Préparer un récit accessible à tous. Ouvrir sur une scène documentée, remonter aux origines, confronter les témoignages et revenir à la scène initiale. Vérifier les dates, les droits et les sources primaires.']
    count=0
    for label,query in [('Dossier de la semaine',q),('Actualité à examiner',MUSIQUE+' '+JUSTICE+' when:30d')]:
        lines+=['','## '+label,'']
        try:items=fetch(query)
        except Exception:items=[]
        seen=set()
        for source,t,url in items:
            if source in seen or not source:continue
            seen.add(source)
            clean=html.escape(re.sub(r'[^\w .,?!’–éàè-]',' ',t))[:180]
            lines.append('- ['+clean+']('+quote_plus(url,safe=':/?=&%-_')+')')
            count+=1
            if len(seen)>=7:break
        if not seen:lines.append('Aucun résultat disponible. Recherche complémentaire nécessaire.')
    return '\n'.join(lines),count
if __name__=='__main__':
    report,count=build(datetime.now(ZoneInfo('Europe/Paris')))
    with open(os.environ.get('GITHUB_STEP_SUMMARY','veille.md'),'a',encoding='utf8') as f:f.write(report+'\n')
    if not count:raise SystemExit('Flux indisponibles, grille seule produite.')
