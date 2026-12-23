# Passers-by. Bodies, clothes, hair and skins are MakeHuman's own assets (CC0). The walk is mine, from textbook gait angles.
import json,math,sys,os
import numpy as np
from PIL import Image
D='/tmp/mh/data/package/public/data/';T='/tmp/mh/t/'
base=json.load(open(D+'models/human_full_size.json'));V0=np.array(base['vertices']).reshape(-1,3);SK=json.load(open('/tmp/mh/default.mhskel'))
names=[b['name'].split('____')[0] for b in base['bones']]
BN=['hips','spine','chest','neck','head','uarmL','uarmR','farmL','farmR','handL','handR','thighL','thighR','shinL','shinR','footL','footR']
def cls(n):
    s=n[-1] if n[-2:] in('.L','.R') else '';h=n.split('.')[0].rstrip('0123456789')
    m={'root':'hips','pelvis':'hips','neck':'neck','upperarm':'uarm','lowerarm':'farm','wrist':'hand','metacarpal':'hand','finger':'hand','upperleg':'thigh','lowerleg':'shin','foot':'foot','toe':'foot','breast':'chest','clavicle':'chest','shoulder':'chest'}
    if h=='spine': return 'spine' if n[:7] in('spine03','spine04','spine05') else 'chest'
    r=m.get(h) or next((v for k,v in m.items() if h.startswith(k)),'head');return r+(s if r in('uarm','farm','hand','thigh','shin','foot') else '')
MAP=np.array([BN.index(cls(n)) for n in names])
def target(n):
    d=np.zeros_like(V0)
    for l in open(T+n+'.target'):
        p=l.split()
        if len(p)==4 and p[0].isdigit() and int(p[0])<len(V0): d[int(p[0])]=[float(x) for x in p[1:]]
    return d
def skinw(j,n):
    k=j['influencesPerVertex'];w=np.array(j['skinWeights']).reshape(n,k);i=np.array(j['skinIndices']).reshape(n,k);W=np.zeros((n,len(BN)));np.add.at(W,(np.arange(n)[:,None],MAP[i]),w);return W/np.maximum(W.sum(1,keepdims=True),1e-6)
def faces(j): f=np.array(j['faces']);assert len(f)%10==0;f=f.reshape(-1,10);return f[:,1:5],f[:,5],f[:,6:10],np.array(j['uvs'][0]).reshape(-1,2)
W0=skinw(base,len(V0));F0=faces(base);matn=[m['DbgName'] for m in base['materials']]
def piece(q,ft,uv,pos,W,tile,kind,out):                         # quads, uv ids -> welded triangles
    k=q.astype(np.int64)*100000+ft;u,inv=np.unique(k.ravel(),return_inverse=True);inv=inv.reshape(-1,4);vi=u//100000;ti=u%100000;n=sum(len(x) for x in out['p'])
    tx=np.clip(uv[ti]%1.0001,.002,.998);out['p'].append(pos[vi]);out['uv'].append(np.c_[(tile%2+tx[:,0])*.5,(tile//2+1-tx[:,1])*.5]);out['w'].append(W[vi]);out['k'].append(np.full(len(vi),kind));t=np.r_[inv[:,[0,1,2]],inv[:,[0,2,3]]];t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])];out['f'].append(t+n)
def cloth(kind,name,v,out,tile,k):
    j=json.load(open(f'{D}proxies/{kind}/{name}/{name}.json'));r=np.array(j['ref_vIdxs'],int);w=np.array(j['weights']);o=np.array(j['offsets']);p=(v[r]*w[:,:,None]).sum(1)+o;q,_,ft,uv=faces(j);piece(q,ft,uv,p,skinw(j,len(r)),tile,k,out)
def img(p,a=False): im=Image.open(p).convert('RGBA');return im.resize((512,512),Image.LANCZOS)
rx=lambda d:(lambda c,s:np.array([[1,0,0],[0,c,-s],[0,s,c]]))(math.cos(math.radians(d)),math.sin(math.radians(d)))
ry=lambda d:(lambda c,s:np.array([[c,0,s],[0,1,0],[-s,0,c]]))(math.cos(math.radians(d)),math.sin(math.radians(d)))
rz=lambda d:(lambda c,s:np.array([[c,-s,0],[s,c,0],[0,0,1]]))(math.cos(math.radians(d)),math.sin(math.radians(d)))
def align(a,b):
    a,b=a/np.linalg.norm(a),b/np.linalg.norm(b);v=np.cross(a,b);c=a@b;K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c)
HIP=[30,27,18,8,-2,-10,-6,12,27,33,30];KNEE=[4,17,16,9,6,12,38,61,48,14,4];ANK=[0,-6,3,7,10,6,-17,-9,0,1,0]
def curve(t,ph):                                                # smooth periodic
    a=np.fft.rfft(np.interp(np.arange(40)/40*10,range(11),t));return a[0].real/40+2/40*sum((a[k]*np.exp(2j*math.pi*k*ph)).real for k in range(1,6))
NF=32
def walk(J,umb,fem,k=1.0,slouch=0):
    P={'spine':'hips','chest':'spine','neck':'chest','head':'neck','uarmL':'chest','uarmR':'chest','farmL':'uarmL','farmR':'uarmR','handL':'farmL','handR':'farmR','thighL':'hips','thighR':'hips','shinL':'thighL','shinR':'thighR','footL':'shinL','footR':'shinR'};out=np.zeros((NF,len(BN)+1,3,4));low=[];an=[]
    for f in range(NF):
        ph=f/NF;R={b:np.eye(3) for b in BN};s=math.sin(2*math.pi*ph);c2=math.cos(2*math.pi*ph)
        R['hips']=ry(5*c2*k)@rz(-(4 if fem else 2.2)*math.sin(2*math.pi*ph+.4));R['spine']=ry(-4*c2*k)@rz(3*math.sin(2*math.pi*ph+.4))@rx(3+slouch);R['chest']=ry(-6*c2*k)@rx(1+slouch);R['neck']=rx(-2+slouch*.6);R['head']=ry(4*c2*k)@rx(-1-slouch*.4+math.sin(4*math.pi*ph))
        for S,o in(('L',0),('R',.5)):
            q=(ph+o)%1;sg=1 if S=='L' else -1;R['thigh'+S]=rx(-curve(HIP,q)*k)@rz(-sg*1.5);R['shin'+S]=rx(curve(KNEE,q)*(.5+.5*k));R['foot'+S]=rx(-curve(ANK,q)*k)
            u=J['farm'+S]-J['uarm'+S];w=J['hand'+S]-J['farm'+S];sw=-22*math.cos(2*math.pi*(q-.02))*k
            if umb and S=='R': A=align(u,np.array([sg*.22,-1,.12]));R['uarm'+S]=rx(-14)@A;R['farm'+S]=A.T@align(A@w,np.array([-sg*.30,.80,.72]))@A@np.eye(3);R['hand'+S]=np.eye(3)
            else: A=align(u,np.array([sg*.13,-1,0]));R['uarm'+S]=rx(-sw-2)@A;R['farm'+S]=A.T@rx(-20-max(0,sw)*.8)@align(A@w,np.array([0,-1,.02]))@A;R['hand'+S]=np.eye(3)
        M={}
        for b in BN:
            L=np.eye(4);L[:3,:3]=R[b];L[:3,3]=J[b]-R[b]@J[b];M[b]=(M[P[b]] if b in P else np.eye(4))@L
        ft=[(M['foot'+S]@np.r_[p,1])[:3] for S in'LR' for p in(J['heel'+S],J['toe'+S])];low.append(min(p[1] for p in ft));an.append((M['footL']@np.r_[J['footL'],1])[2])
        for i,b in enumerate(BN): out[f,i]=M[b][:3]
        h=(M['handR']@np.r_[J['handR'],1])[:3];out[f,-1,:,:3]=np.eye(3);out[f,-1,:,3]=h
    low=np.array(low);a=np.fft.rfft(low);a[7:]=0;low=np.fft.irfft(a,NF);out[:,:,1,3]-=low[:,None]
    st=np.array(an);speed=-(np.roll(st,-1)-st)[2:15].mean()*NF       # how far the planted foot travels in one cycle
    return out,speed
TY=[dict(g='male',r='caucasian',c='male_elegantsuit01',s='shoes03',h='short01',sk='young_caucasian_male/textures/young_lightskinned_male_diffuse',umb=1),
 dict(g='female',r='asian',c='female_elegantsuit01',s='shoes01',h='bob01',sk='young_asian_female/textures/young_lightskinned_female_diffuse3',umb=1),
 dict(g='male',r='asian',c='male_casualsuit04',s='shoes02',h='short02',sk='young_asian_male/textures/young_lightskinned_male_diffuse3',umb=0),
 dict(g='female',r='caucasian',c='female_casualsuit01',s='shoes04',h='long01',sk='young_caucasian_female/textures/young_lightskinned_female_diffuse2',umb=1),
 dict(g='male',r='african',c='male_casualsuit06',s='shoes05',h='short04',sk='young_african_male/textures/young_darkskinned_male_diffuse',umb=1),
 dict(g='female',r='asian',c='female_casualsuit02',s='shoes04',h='ponytail01',sk='middleage_asian_female/textures/middleage_lightskinned_female_diffuse2',umb=0),
 dict(g='male',r='asian',c='male_worksuit01',s='shoes06',h='short03',sk='old_asian_male/textures/old_lightskinned_male_diffuse2',umb=1,wt=.5,sl=4),
 dict(g='male',r='caucasian',c='male_casualsuit01',s='shoes02',h='short04',sk='young_caucasian_male/textures/young_lightskinned_male_diffuse2',umb=0,mu=.5)]
atlas=Image.new('RGBA',(4096,2048));mats=[];meta=[]
for n,t in enumerate(TY):
    g=t['g'];v=V0+target(f"{t['r']}-{g}-young")+(target('universal-male-young-averagemuscle-maxweight')*t['wt'] if 'wt' in t else 0)+(target('universal-male-young-maxmuscle-averageweight')*t['mu'] if 'mu' in t else 0)+(target('universal-female-young-averagemuscle-minweight')*.35 if g=='female' else 0)
    jp=lambda b,e='head':v[SK['joints'][f'{b}____{e}']].mean(0);J={'hips':jp('root'),'spine':jp('spine04'),'chest':jp('spine02'),'neck':jp('neck01'),'head':jp('head')}
    for s in'LR': J.update({'uarm'+s:jp('upperarm01.'+s),'farm'+s:jp('lowerarm01.'+s),'hand'+s:jp('wrist.'+s),'thigh'+s:jp('upperleg01.'+s),'shin'+s:jp('lowerleg01.'+s),'foot'+s:jp('foot.'+s)})
    out=dict(p=[],uv=[],w=[],k=[],f=[]);q,m,ft,uv=F0;b=(m==matn.index('body'));W=W0;keep=W[:,[BN.index(x) for x in('neck','head','farmL','farmR','handL','handR')]].sum(1)>.35;ok=b&keep[q].all(1);piece(q[ok],ft[ok],uv,v,W,1,1,out)
    cloth('clothes',t['c'],v,out,0,0);cloth('clothes',t['s'],v,out,3,3);cloth('hair',t['h'],v,out,2,2)
    p=np.concatenate(out['p']);W=np.concatenate(out['w']);fl=p[:,1].min()
    for s in'LR': fw=W[:,BN.index('foot'+s)]>.9;x=p[fw];J['heel'+s]=x[np.argmin(x[:,2]+.6*x[:,1])];J['toe'+s]=x[np.argmax(x[:,2]-.6*x[:,1])]
    M,sp=walk(J,t['umb'],g=='female',.92 if g=='female' else 1.,t.get('sl',0));mats.append(M);meta.append(dict(umb=t['umb'],stride=round(float(sp),3)))
    top=np.argsort(-W,1)[:,:3];tw=np.take_along_axis(W,top,1);tw/=tw.sum(1,keepdims=True);F=np.concatenate(out['f'])
    np.savez(f'/tmp/person{n}.npz',p=p.astype(np.float32),uv=np.concatenate(out['uv']).astype(np.float32),j=top.astype(np.uint8),w=tw.astype(np.float32),k=np.concatenate(out['k']).astype(np.float32),f=F.astype(np.uint32))
    A=Image.new('RGBA',(1024,1024));cd=f"{D}proxies/clothes/{t['c']}/textures/";c=img(cd+t['c']+'_diffuse.png');ao=cd+t['c']+'_ao.png'
    if os.path.exists(ao): a=np.asarray(img(ao).convert('L'),float)/255;x=np.asarray(c,float);x[...,:3]*=(.35+.65*a)[...,None];c=Image.fromarray(x.astype(np.uint8))
    A.paste(c,(0,0));A.paste(img(D+'skins/'+t['sk']+'.png'),(512,0));A.paste(img(f"{D}proxies/hair/{t['h']}/textures/{t['h']}_diffuse.png"),(0,512));A.paste(img(f"{D}proxies/clothes/{t['s']}/textures/{t['s']}_diffuse.png"),(512,512));atlas.paste(A,(n%4*1024,n//4*1024))
    print(n,t['c'],len(p),len(F),'height',np.ptp(p[:,1]).round(1),'stride',round(sp,1))
atlas.save('public/people/skin.webp',quality=86,method=4);np.stack(mats).astype('<f4').tofile('/tmp/walk.bin');import base64;json.dump(base64.b64encode(open('/tmp/walk.bin','rb').read()).decode(),open('public/people/walk.json','w'))
import struct
prim=[];bufs=b'';acc=[];bv=[]
def add(a,ct,ty,tgt=34962,norm=False):
    global bufs
    bufs+=b'\0'*(-len(bufs)%4);bv.append(dict(buffer=0,byteOffset=len(bufs),byteLength=a.nbytes,target=tgt));d=dict(bufferView=len(bv)-1,componentType=ct,count=a.shape[0],type=ty)
    if ty=='VEC3' and ct==5126: d.update(min=a.min(0).tolist(),max=a.max(0).tolist())
    acc.append(d);bufs+=a.tobytes();return len(acc)-1
ms=[]
for n in range(len(TY)):
    z=np.load(f'/tmp/person{n}.npz');j=np.c_[z['j'],np.zeros(len(z['j']),np.uint8)].astype(np.uint8);w=np.c_[z['w'],np.zeros(len(z['w']))].astype(np.float32);p=z['p'];f=z['f'].astype(np.int64)
    fn=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]);key=np.unique(p.round(3),axis=0,return_inverse=True)[1].ravel();nr=np.zeros((key.max()+1,3));[np.add.at(nr,key[f[:,i]],fn) for i in range(3)];nr/=np.maximum(np.linalg.norm(nr,axis=1,keepdims=True),1e-9);nr=nr[key].astype(np.float32)
    ms.append(dict(name=f'p{n}',primitives=[dict(attributes=dict(POSITION=add(p,5126,'VEC3'),NORMAL=add(nr,5126,'VEC3'),TEXCOORD_0=add(np.c_[z['uv']].astype(np.float32),5126,'VEC2'),TEXCOORD_1=add(np.c_[z['k'],z['k']].astype(np.float32),5126,'VEC2'),JOINTS_0=add(j,5121,'VEC4'),WEIGHTS_0=add(w,5126,'VEC4')),indices=add(z['f'].reshape(-1,1),5125,'SCALAR',34963))]))
js=json.dumps(dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=list(range(len(ms))))],nodes=[dict(mesh=i,name=m['name']) for i,m in enumerate(ms)],meshes=ms,accessors=acc,bufferViews=bv,buffers=[dict(byteLength=len(bufs))])).encode();js+=b' '*(-len(js)%4);bufs+=b'\0'*(-len(bufs)%4)
open('/tmp/people.glb','wb').write(struct.pack('<4sII',b'glTF',2,28+len(js)+len(bufs))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(bufs),b'BIN\0')+bufs)
json.dump(dict(types=meta,frames=NF,bones=len(BN)+1),open('app/people.json','w'))
