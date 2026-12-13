# Herkese açık Drive klasörünü okuyup links.json ve videos.json üretir.
import json,re,html,urllib.request
ROOT='1ZRws114kGag9geaWEPG65yL0mTwUaO5S'
VIDEO=('.mp4','.mov','.m4v','.webm','.mkv','.avi')
def ls(fid):
    req=urllib.request.Request('https://drive.google.com/embeddedfolderview?id='+fid,headers={'User-Agent':'Mozilla/5.0'})
    page=urllib.request.urlopen(req,timeout=60).read().decode('utf-8','replace')
    for block in page.split('<div class="flip-entry" id="entry-')[1:]:
        i=block.split('"',1)[0]
        name=html.unescape(re.search(r'flip-entry-title">([^<]*)<',block).group(1))
        yield i,name,'/drive/folders/' in block
def walk(fid,depth=0):
    for i,name,isdir in ls(fid):
        if isdir and depth<3: yield from walk(i,depth+1)
        elif not isdir: yield i,name
try:
    files=list(walk(ROOT))
except Exception as e:
    print('Drive okunamadı (klasör herkese açık mı?):',e); raise SystemExit(0)
links={re.sub(r'(_00001_)?\.png$','',n):i for i,n in files if n.lower().endswith('.png')}
videos=sorted([{'id':i,'name':n} for i,n in files if n.lower().endswith(VIDEO)],key=lambda v:v['name'])
if links: json.dump(links,open('links.json','w'),separators=(',',':'))
json.dump(videos,open('videos.json','w'),ensure_ascii=False)
print(len(links),'görsel',len(videos),'video')
