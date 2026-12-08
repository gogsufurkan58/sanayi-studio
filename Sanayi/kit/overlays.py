import sys,json,subprocess; sys.path.insert(0,'.')
from plan import SHOTS,LINES,VOICE
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920
FB='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
def font(sz,wt=800):
    f=ImageFont.truetype(FB,sz)
    try: f.set_variation_by_axes([wt])
    except Exception: pass
    return f
def wrap(d,text,f,maxw):
    words=text.split(); lines=[]; cur=''
    for w in words:
        t=(cur+' '+w).strip()
        if d.textlength(t,font=f)<=maxw: cur=t
        else: lines.append(cur); cur=w
    lines.append(cur); return lines
def subtitle(text,color,name):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); f=font(64,850)
    ls=wrap(d,text,f,900); y=1380
    for l in ls:
        w=d.textlength(l,font=f); d.text(((W-w)/2,y),l,font=f,fill=color,stroke_width=8,stroke_fill=(0,0,0,255)); y+=84
    im.save(name)
def dur(p): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout)
start={}; t=0
for s,c,d in SHOTS: start[s]=t; t+=d
TOTAL=t; cues=[]
for i,(v,s,off,spk,txt) in enumerate(LINES):
    st=start[s]+off; en=st+dur(f'{VOICE}/{v}_t2.ogg')+0.25
    col=(255,214,10,255) if spk=='B' else (255,255,255,255)
    subtitle(txt,col,f'sub{i}.png'); cues.append((f'sub{i}.png',st,en))
im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); f=font(34,800)
txt='SANAYİ · BÖLÜM 1'; w=d.textlength(txt,font=f)
d.rounded_rectangle([40,70,40+w+44,70+64],radius=32,fill=(20,20,20,200)); d.text((62,82),txt,font=f,fill=(255,214,10,255)); im.save('badge.png')
im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
d.rounded_rectangle([70,1150,1010,1630],radius=40,fill=(15,15,18,230),outline=(255,140,0,255),width=8)
f1=font(92,900); f2=font(52,700); f3=font(46,800)
t1='P0300'; d.text(((W-d.textlength(t1,font=f1))/2,1190),t1,font=f1,fill=(255,140,0,255))
l='= Ateşleme hatası'; d.text(((W-d.textlength(l,font=f2))/2,1305),l,font=f2,fill=(255,255,255,255))
for j,l in enumerate(['Lamba YANIP SÖNÜYORSA','arabayı zorlama!']): d.text(((W-d.textlength(l,font=f3))/2,1420+j*64),l,font=f3,fill=(255,214,10,255))
im.save('info.png')
info=(start['S9']+2.0,TOTAL-0.1)
im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); f=font(78,900)
for j,l in enumerate(['ARIZA LAMBASI','YANIP SÖNÜYOR!']):
    w=d.textlength(l,font=f); d.text(((W-w)/2,300+j*96),l,font=f,fill=(255,255,255,255),stroke_width=10,stroke_fill=(200,30,30,255))
im.save('hook.png')
json.dump({'start':start,'total':TOTAL,'cues':cues,'info':info},open('cues.json','w'),indent=1)
print(TOTAL,[(c[1],round(c[2],2)) for c in cues])
