# Original relief for the sheath: chrysanthemums, curling vines and leaves on a punched ground. Tiles in both directions.
import numpy as np,cv2
W,H=3072,1008;M=W/.36;r=np.random.default_rng(12)          # M = pixels per metre
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def wrap(cx,cy): return (xx-cx+W/2)%W-W/2,(yy-cy+H/2)%H-H/2
z=np.zeros((H,W),np.float32);occ=np.zeros((H,W),np.float32)
# flowers, spaced on the torus
F=[]
for rad in [205]*5+[150]*7+[96]*16:
    for _ in range(4000):
        x,y=r.uniform(0,W),r.uniform(0,H)
        if all(np.hypot((x-a+W/2)%W-W/2,(y-b+H/2)%H-H/2)>(rad+c)*(1.08 if rad>100 else 1.2) for a,b,c in F): F.append((x,y,rad));break
def smooth(a,b,v): t=np.clip((v-a)/(b-a),0,1);return t*t*(3-2*t)
# vines first, under the flowers
def stroke(pts,w0,w1,h):
    global z
    p=np.array(pts);n=len(p)
    for i in range(n):
        w=w0+(w1-w0)*i/n;x,y=p[i];R=int(w*1.5)+2;xs=(np.arange(int(x)-R,int(x)+R+1))%W;ys=(np.arange(int(y)-R,int(y)+R+1))%H
        dx=np.arange(int(x)-R,int(x)+R+1)-x;dy=np.arange(int(y)-R,int(y)+R+1)-y;d=np.hypot(dx[None],dy[:,None])/w
        v=h*np.sqrt(np.clip(1-d*d,0,1));sub=np.ix_(ys,xs);z[sub]=np.maximum(z[sub],v)
def leaf(x,y,a,L,h):
    global z
    R=int(L)+3;ix=np.arange(int(x)-R,int(x)+R+1);iy=np.arange(int(y)-R,int(y)+R+1);dx,dy=np.meshgrid(ix-x,iy-y)
    u=(dx*np.cos(a)+dy*np.sin(a))/L;v=(-dx*np.sin(a)+dy*np.cos(a))/L;v=v-.16*np.sin(u*3.1)
    wid=.30*np.sin(np.pi*np.clip(u,0,1)**.75)+1e-3;q=np.abs(v)/wid;m=(u>0)&(u<1)&(q<1)
    hh=h*np.where(m,np.sqrt(np.clip(1-q**2,0,1))*.9-.34*np.exp(-(v/.022)**2)-.10*(np.sin(u*46-np.abs(v)*70)>.55),0);s=np.ix_(iy%H,ix%W);z[s]=np.maximum(z[s],hh)
for x,y,rad in F:
    for k in range(5 if rad>100 else 3):
        a=r.uniform(0,6.28);px,py=x+np.cos(a)*rad*.8,y+np.sin(a)*rad*.8;c=r.choice([-1,1])*r.uniform(.004,.0075);pts=[];n=int(r.uniform(170,330));t=a
        for i in range(n):
            t+=c*(1+3.2*(i/n)**2.2);px+=np.cos(t)*2.3;py+=np.sin(t)*2.3;pts.append((px,py))
            if i in(int(n*.32),int(n*.52),int(n*.7)): leaf(px,py,t+r.choice([-1,1])*r.uniform(.6,1.1),r.uniform(70,118),.62)
        stroke(pts,13,6,.55)
filled=(z>.02).astype(np.uint8)
free=cv2.distanceTransform(1-filled,cv2.DIST_L2,5)
for _ in range(900):                                         # fill gaps with small leaves
    x,y=r.integers(0,W),r.integers(0,H)
    if free[y,x]>34: leaf(x,y,r.uniform(0,6.28),r.uniform(48,84),.5);filled=(z>.02).astype(np.uint8);free=cv2.distanceTransform(1-filled,cv2.DIST_L2,5)
for x,y,rad in F:
    dx,dy=wrap(x,y);R=np.hypot(dx,dy)/rad;th=np.arctan2(dy,dx)+r.uniform(0,6);m=R<1.06;h=np.zeros_like(z)
    for ring,(ro,ri,N,top) in enumerate(((1.0,.42,22,.74),(.80,.34,18,.86),(.60,.26,13,.97))):
        t=(th*N/6.28318+ring*.5)%1-.5;edge=ro-.17*(np.abs(t)*2)**2.6;prof=np.sqrt(np.clip(1-(np.abs(t)*2.04)**2,0,1))
        p=top*(.55+.45*prof)-.12*np.exp(-(t/.05)**2)-.16*smooth(ri,ro,R);h=np.where((R<edge)&(R>ri*.7),np.maximum(h*(R>edge),p),h)
    c=R<.30;g=.0;a=np.floor(th*0);dome=1.02*np.sqrt(np.clip(1-(R/.36)**2,0,1))
    k=np.floor(R*rad/11);na=np.maximum(1,np.round(6.28*k));tt=(th*na/6.28318+k*.5)%1-.5;rr=(R*rad/11)%1-.5;bead=np.sqrt(np.clip(1-((tt*2)**2+(rr*2)**2),0,1));h=np.where(c,dome*.9+.14*bead,h);z=np.where(m&(h>0),np.maximum(h,z*(h<=0)),z)
g=(np.hypot((xx%15)-7.5,((yy+7*((xx//15)%2))%14)-7)<4.6)*.07;ground=z<.03;z=np.where(ground,g,z+.09)
z=cv2.GaussianBlur(np.pad(z,16,mode='wrap'),(0,0),1.5)
z+=.012*cv2.GaussianBlur(r.normal(size=z.shape).astype(np.float32),(0,0),2.2)*4
s=7.5;nx=-(np.roll(z,-1,1)-np.roll(z,1,1))*s*2;ny=(np.roll(z,-1,0)-np.roll(z,1,0))*s*2;n=np.dstack([nx,ny,np.ones_like(z)]);n/=np.linalg.norm(n,axis=2,keepdims=True)
cav=np.clip(.5+1.6*(z-cv2.GaussianBlur(z,(0,0),13)),0,1);low=np.clip(z/.35,0,1);ao=np.clip(.28+.5*low+.45*(cav-.3),0,1)
scr=cv2.GaussianBlur(r.normal(size=z.shape).astype(np.float32),(0,0),40);scr/=np.abs(scr).max()
rough=np.clip(.50-.24*cav-.08*low+.10*scr,.14,.7)
c=lambda a:a[16:-16,16:-16];cv2.imwrite('public/katana/saya_n.jpg',c((n[...,::-1]*.5+.5)*255),[1,93]);cv2.imwrite('public/katana/saya_arm.jpg',c(np.dstack([np.full_like(z,255),rough*255,ao*255])),[1,92])
cv2.imwrite('/tmp/z.png',c(np.clip(z/1.2,0,1)*255))
