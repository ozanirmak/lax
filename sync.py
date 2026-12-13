# Herkese açık Drive klasörünü okuyup links.json ve videos.json üretir.
import json,re,html,os,urllib.request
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
# Arka planı başka bir videoyla aynı olanlar sitede gösterilmez (Drive'da durur).
SKIP=('s_v2_craneup','s_v2_orbit','s_v4_orbit','v10_01_iskandinav_salon.mp4','v7_01_','v9_02_')
videos=sorted([{'id':i,'name':n} for i,n in files if n.lower().endswith(VIDEO) and not n.startswith(SKIP)],key=lambda v:v['name'])
# Videolar siteyle birlikte yayınlanır ki Drive oynatıcısının düğmeleri görüntüyü kapatmasın.
os.makedirs('v',exist_ok=True)
for v in videos:
    out='v/d_'+v['id']+'.mp4'
    try:
        req=urllib.request.Request('https://drive.usercontent.google.com/download?export=download&confirm=t&id='+v['id'],headers={'User-Agent':'Mozilla/5.0'})
        data=urllib.request.urlopen(req,timeout=300).read()
        if data[4:8]!=b'ftyp' or len(data)>90_000_000: raise ValueError('video değil ya da çok büyük')
        open(out,'wb').write(data); v['file']=out
    except Exception as e: print('indirilemedi',v['name'],e)
print(sum('file' in v for v in videos),'video dosyası')
if links: json.dump(links,open('links.json','w'),separators=(',',':'))
json.dump(videos,open('videos.json','w'),ensure_ascii=False)
print(len(links),'görsel',len(videos),'video')
