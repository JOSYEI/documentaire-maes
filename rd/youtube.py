from studio import identity,read,check,ff,duration
import os,json,datetime
def api():
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    yt=build('youtube','v3',credentials=Credentials.from_authorized_user_info(json.loads(os.environ['YT_OAUTH'])))
    identity(yt)
    return yt
def short():
    # Coupe à la fin de la première scène complète
    import studio as st
    t=duration('cache/s1_1.mkv')
    check(8<=t<=22,'Prévoir une accroche autonome de 8 à 22 secondes')
    ff('-i','montage.mp4','-t',t,'-vf','scale=-2:1920,crop=1080:1920,setsar=1','-af',f'afade=t=out:st={t-.25}:d=0.25','-c:v','libx264','-preset','veryfast','-c:a','aac','short.mp4')
def drafts():
    from googleapiclient.http import MediaFileUpload
    yt=api()
    check(1200<=duration('montage.mp4')<=1560,'Durée hors cible')
    meta=read('youtube.json')
    title='Rap Déclassifié | '+meta['title'].removeprefix('Rap Déclassifié | ')
    check(len(title)<=92 and len(meta['description'].encode())<=5000,'Métadonnées trop longues')
    for video in ('montage.mp4','short.mp4'):
        snippet=dict(title=title+(' #Shorts' if video=='short.mp4' else ''),description=meta['description'] if video=='montage.mp4' else 'Rap Déclassifié • Extrait du documentaire. Narration de synthèse.',categoryId='24')
        req=yt.videos().insert(part='snippet,status',notifySubscribers=False,body=dict(snippet=snippet,status=dict(privacyStatus='private',containsSyntheticMedia=True)),media_body=MediaFileUpload(video,chunksize=8388608,resumable=True))
        result=None
        while result is None:_,result=req.next_chunk(num_retries=3)
        if video=='montage.mp4':yt.thumbnails().set(videoId=result['id'],media_body=MediaFileUpload('miniature.jpg')).execute()
def publish():
    yt=api()
    cfg=json.loads(os.environ['RD_APPROVED'])
    check(1<=len(cfg)<=2,'Nombre de vidéos incorrect')
    target=yt.channels().list(part='id',mine=True).execute()['items'][0]['id']
    pending=[]
    for item in cfg:
        v=yt.videos().list(part='snippet,status',id=item['id']).execute()['items'][0]
        check(v['snippet']['channelId']==target and v['snippet']['title']==item['title'] and item['title'].startswith('Rap Déclassifié | '),'Mauvais épisode')
        status=v['status']
        check(status['privacyStatus']=='private' and 'publishAt' not in status,'Déjà programmé ou publié')
        t=datetime.datetime.fromisoformat(item['publishAt'])
        check(t>datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(minutes=15),'Date invalide')
        pending.append(dict(id=v['id'],status=dict(privacyStatus='private',publishAt=t.astimezone(datetime.timezone.utc).isoformat(),containsSyntheticMedia=True)))
    for body in pending:yt.videos().update(part='status',body=body).execute()
