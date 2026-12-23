# Neon sign sheet. Original signs, set in open fonts. R = glass tube, G = glow, B = panel
import numpy as np,cv2,glob,io
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
def load(n):
    f=TTFont(sorted(glob.glob(f'node_modules/@fontsource/{n}/files/*japanese-400-normal.woff2'))[0]);f.flavor=None;p=f'/tmp/{n}.ttf';f.save(p);return p
F=[load(n) for n in('dela-gothic-one','yuji-boku','rocknroll-one')]
V=['虚の鐘','証拠','確信','推測','夜の市','雨宿り','電脳街','質屋','湯','深夜食堂','薬局','研究所','麺処','時計店','占い','未知数']      # evidence, certainty, guess, unknown...
Hz=['夜明け前','カラオケ','ネオン街','ホテル月影','鐘楼','わからない','雨ノ街','古書店']
S=2048;A=np.zeros((S,S,3),np.float32)
def sign(x,y,w,h,txt,fi,vert):
    k=3;im=Image.new('L',(w*k,h*k));d=ImageDraw.Draw(im);n=len(txt);pad=.13
    size=int(min(w*(1-2*pad),h*(1-2*pad*w/h)/n)*k) if vert else int(min(h*(1-2*pad),w*(1-2*pad*h/w)/n)*k);ft=ImageFont.truetype(F[fi],size)
    for i,c in enumerate(txt):
        if vert and c=='ー': c='｜'
        cx,cy=(w*k/2,h*k/2+(i-(n-1)/2)*size*1.04) if vert else (w*k/2+(i-(n-1)/2)*size*1.02,h*k/2);d.text((cx,cy),c,font=ft,fill=255,anchor='mm')
    g=np.array(im);dt=cv2.distanceTransform((g>127).astype(np.uint8),cv2.DIST_L2,5);st=fi!=1
    tube=np.exp(-((dt-size*.030)/(size*.016))**2)*(dt>0) if st else (g/255.)
    e=np.minimum(np.minimum(*np.meshgrid(np.arange(w*k),np.arange(h*k))),np.minimum(*np.meshgrid(np.arange(w*k)[::-1],np.arange(h*k)[::-1])));bd=np.exp(-((e-.045*min(w,h)*k)/(.011*min(w,h)*k))**2)*(txt!='湯')
    tube=np.maximum(tube,bd);fillg=g/255.*.55;glow=cv2.GaussianBlur(np.maximum(tube,fillg).astype(np.float32),(0,0),.045*min(w,h)*k)*1.5+.5*cv2.GaussianBlur(tube.astype(np.float32),(0,0),.13*min(w,h)*k)
    r=lambda q:cv2.resize(q.astype(np.float32),(w,h),interpolation=cv2.INTER_AREA);A[y:y+h,x:x+w]=np.dstack([r(tube),r(glow),r(np.maximum(fillg,(e>.02*min(w,h)*k)*.22))])
for i,t in enumerate(V): sign((i%16)*128,0,128,512,t,i%3,True)
for i,t in enumerate(V): sign((i%16)*128,512,128,512,V[(i*5+3)%16],(i+1)%3,True)
for i,t in enumerate(Hz): sign((i%4)*512,1024+(i//4)*192,512,192,t,(i+1)%3,False)
cv2.imwrite('public/city/signs.png',(np.clip(A[:1408,:, ::-1],0,1)*255).astype(np.uint8));cv2.imwrite('/tmp/signs.jpg',cv2.resize(np.clip(A[:1408,:,::-1],0,1)*255,(1024,704)))
