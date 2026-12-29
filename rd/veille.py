"""Rap Déclassifié — veille publique, sans connexion YouTube."""
from datetime import datetime,timedelta
from zoneinfo import ZoneInfo
from urllib.request import urlopen
from urllib.parse import quote_plus
from xml.etree import ElementTree as ET
import os,json,html,re
from pathlib import Path
SERIE=[
('Courants','La drill, de Chicago aux quartiers français','drill rap France Chicago'),
('Duos','PNL et la force du silence','PNL rap Ademo NOS'),
('Collectifs','13 Organisé, comment Marseille a réuni ses générations','13 Organisé Marseille rap'),
('Portraits','Jul et la naissance d’un son marseillais','Jul Marseille rap'),
('Scènes','Bruxelles, une capitale du rap francophone','rap belge Bruxelles'),
('Production','Les beatmakers derrière les tubes du rap français','beatmaker rap français'),
('Carrières','Booba, de Lunatic à l’indépendance','Booba Lunatic rap'),
('Industrie','Du CD au streaming, comment le rap a changé de public','streaming rap français SNEP')]
def news(q):
    url='https://news.google.com/rss/search?q='+quote_plus(q)+'&hl=fr&gl=FR&ceid=FR:fr'
    with urlopen(url,timeout=20) as r:root=ET.fromstring(r.read(3000000))
    return [(e.findtext('source',''),e.findtext('title',''),e.findtext('link','')) for e in root.findall('./channel/item') if e.findtext('link','').startswith('https://news.google.com/')][:30]
def build(now,fetch=news):
    sunday=now.date()+timedelta(days=6-now.weekday())
    pos=((sunday-datetime(2027,1,3).date()).days//7)%len(SERIE)
    cat,title,q=SERIE[pos]
    lines=['# Rap Déclassifié','',f'**Rap Déclassifié | {title}**','',f'{cat} · {sunday:%d/%m/%Y} à 18 h 30 (Paris) · créneau de test, aucune publication programmée.',
           '','Préparer un récit original de 20 à 26 minutes. Ouvrir sur une scène documentée, remonter aux origines, confronter les témoignages et revenir à la scène initiale. Vérifier les dates, les droits et les sources primaires. Après huit semaines, renouveler la grille avant de reprendre un sujet.']
    count=0
    for label,query in [('Dossier de la semaine',q),('Actualité à examiner','rap francophone OR rappeur OR rappeuse when:7d')]:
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
