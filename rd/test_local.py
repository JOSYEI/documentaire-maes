import studio as st,tempfile,os
from pathlib import Path
from PIL import Image
def tone(t,p):st.ff('-f','lavfi','-i','sine=frequency=375:duration=1.5',p)
with tempfile.TemporaryDirectory() as d:
    os.chdir(d)
    episode=dict(miniature='TEST LOCAL',titre='Test',description='Test',faits=[],chapitres=[dict(titre='Test',scenes=[dict(texte='A',sources=[],visuel='A'),dict(texte='B',sources=[],visuel='B')])])
    st.folders(episode)
    Image.new('RGB',(1280,720),'navy').save('portrait.jpg')
    Image.new('RGB',(640,480),'red').save('medias/01/01/a.jpg')
    st.ff('-f','lavfi','-i','testsrc2=s=320x240:d=2','medias/01/02/b.mp4')
    st.render(episode,tone)
    assert abs(st.duration('montage.mp4')-3)<.15
    os.chdir(st.ROOT)
class Mock:
    def __init__(self,id):self.id=id
    def channels(self):return self
    def list(self,**kwargs):self.mine='mine' in kwargs;return self
    def execute(self):return {'items':[{'id':self.id if self.mine else 'rd'}]}
st.identity(Mock('rd'))
try:st.identity(Mock('sports'))
except ValueError:print('Autre chaîne bloquée')
else:raise AssertionError
