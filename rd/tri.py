from veille import *
from concurrent.futures import ThreadPoolExecutor
QUERIES={
'Justice et procédures':MUSIQUE+' (tribunal OR parquet OR condamnation OR enquête) (site:leparisien.fr OR site:lemonde.fr OR site:ouest-france.fr OR site:afp.com OR site:justice.fr) when:7d',
'Enquêtes et archives':MUSIQUE+' (site:revue21.fr OR site:xxi.fr OR site:rts.ch OR site:radiofrance.fr) when:365d',
'Classements officiels':'site:snepmusique.com (certification OR albums OR singles) when:30d',
'Chiffres à vérifier':'site:rap2france.com certifications when:30d',
'Signal et entretiens':MUSIQUE+' (entretien OR interview OR label) when:7d'}
QUERIES['Justice internationale']='(singer OR musician OR band OR songwriter) (trial OR lawsuit OR verdict OR court) when:7d'
def fetch(item):
    try:return item[0],news(item[1])
    except Exception:return item[0],None
def classify(title):
    a=title.lower()
    if any(x in a for x in ('rumeur','clash','capture anonyme','buzz','aurait','?')):return 3
    if any(x in a for x in ('mandat','mise en examen','mis en examen','condamné','relaxe','certification','acquitt','communiqué')):return 1
    return 2
def report():
    now=datetime.now(ZoneInfo('Europe/Paris'))
    out=['# Rap Déclassifié • '+now.strftime('%d/%m/%Y'),'N1 = pièce à obtenir avant traitement · N2 = à recouper · N3 = écarté. Aucun titre ne vaut preuve.']
    if now.weekday()==0 or os.getenv('GITHUB_EVENT_NAME')!='schedule':out.append(build(now)[0])
    out+=['[SNEP](https://snepmusique.com/) · [Rap2France](https://rap2france.com/certifications) · [Entretien de référence](https://www.youtube.com/watch?v=l7NmZgFvI0A)',
          'Vérifier la source primaire, le lieu, les dates de publication et des faits, les suites, recours et démentis. Regrouper les reprises AFP, ne jamais compter les relais comme confirmations. Archives à consulter séparément : L’Empire, XXI, podcasts, journalistes, labels et comptes musicaux sur X.']
    seen=set();rejected=0;ok=0
    with ThreadPoolExecutor(5) as pool:
        for section,rows in pool.map(fetch,QUERIES.items()):
            out+=['','## '+section]
            if rows is None:out.append('Flux indisponible.');continue
            ok+=1
            if not rows:out.append('Aucun résultat indexé.')
            for source,t,url in sorted(rows,key=lambda a:classify(a[1])):
                if section=='Justice et procédures' and not re.search(r'\brap\b|rappeu|hip.hop|artiste|chanteu|musici|musique|label|festival|concert|groupe|producteur|compositeur|dj\b',t,re.I):continue
                key=re.sub(r'\W','',t.split(' - ')[0].lower())
                if key in seen:continue
                seen.add(key)
                n=classify(t)
                if n==3:rejected+=1;continue
                if section in ('Chiffres à vérifier','Signal et entretiens'):n=2
                clean=html.escape(re.sub(r'[^\w .,?!’–éàè-]',' ',t))[:180]
                out.append(f'- N{n} · [{clean}]('+quote_plus(url,safe=':/?=&%-_')+')')
    out.append(f'\nN3 écartés : {rejected}. Relecture éditoriale nécessaire avant rédaction.')
    with open(os.environ.get('GITHUB_STEP_SUMMARY','veille.md'),'a',encoding='utf8') as f:f.write('\n'.join(out))
    if not ok:raise SystemExit('Tous les flux sont indisponibles')
if __name__=='__main__':report()
