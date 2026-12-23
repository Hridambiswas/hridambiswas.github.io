# Utsuro: a temple bell that learned to think. Every shape here is modelled from scratch.
import bpy,bmesh,math,random,sys
from mathutils import Vector,Matrix,noise
import numpy as np
random.seed(5);bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;pi=math.pi
MAT={n:bpy.data.materials.new(n) for n in('bell','bellin','steel','dark','lacquer','trim','cord','cloth','rubber','glass','ember','wood','rope','paper','thread')}
def obj(n,v,f,m,smooth=True):
    me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.materials.append(MAT[m]);o=bpy.data.objects.new(n,me);S.collection.objects.link(o)
    if smooth: me.shade_smooth()
    return o
def fb(x,y,z,o=4): return noise.fractal(Vector((x,y,z)),1.0,2.0,o)
def ss(a,b,x): t=min(1,max(0,(x-a)/(b-a)));return t*t*(3-2*t)
def ridge(x,c,w,h): d=abs(x-c)/w;return h*(1-d**4) if d<1 else 0
# ---- the bell
PR=[(0,.222),(.03,.219),(.10,.206),(.22,.193),(.36,.182),(.44,.172),(.495,.150),(.53,.112),(.552,.062),(.558,.004)]
def prof(z):
    for (a,r),(b,q) in zip(PR,PR[1:]):
        if z<=b: t=(z-a)/(b-a);return r+(q-r)*t
    return .004
P=[]                                                          # even steps along the outline
for (a,r),(b,q) in zip(PR,PR[1:]): P+=[(a+(b-a)*i/60,r+(q-r)*i/60) for i in range(60)]
P.append(PR[-1])
for _ in range(60): P=[P[0]]+[((P[i-1][0]+2*P[i][0]+P[i+1][0])/4,(P[i-1][1]+2*P[i][1]+P[i+1][1])/4) for i in range(1,len(P)-1)]+[P[-1]]
A=np.array(P);L=np.r_[0,np.cumsum(np.hypot(*np.diff(A,axis=0).T))];NZ,NT=300,460;q=np.linspace(0,L[-1],NZ);Zs=np.interp(q,L,A[:,0]);Rs=np.interp(q,L,A[:,1])
def gap(z,side):                                              # half width of the split, jagged
    w=.064*ss(-.05,.06,z)*(1-ss(.20,.435,z)) if z<.435 else 0
    j=.011*noise.noise(Vector((z*26,side*9,1)))+.006*noise.noise(Vector((z*71,side*5,2)))+.003*noise.noise(Vector((z*160,side,3)));return max(.0007,w+j*ss(0,.02,w))
CR=[]                                                         # smaller hairline cracks, as wandering lines (angle, height)
for a0,z0,da,dz,n in((.30,.23,.030,.006,26),(-.34,.13,-.032,.004,30),(.36,.05,.026,.010,18),(-.22,.33,-.03,.007,22),(2.3,.0,.012,.012,24)):
    p=[(a0,z0)]
    for i in range(n): p.append((p[-1][0]+da*random.uniform(.2,1.5),p[-1][1]+dz*random.uniform(-1.6,2.4)))
    CR.append(p)
def crack(a,z):
    d=9
    for p in CR:
        for i,(b,c) in enumerate(p):
            e=math.hypot((a-b)*.19,z-c)/(1-.7*i/len(p));d=min(d,e)
    return -.0035*math.exp(-(d/.0032)**2)
v=[];f=[]
for i in range(NZ):
    z,r=Zs[i],Rs[i];k=1-ss(.47,.52,z)
    for j in range(NT):
        cl,cr=gap(z,1)/max(r,.02),gap(z,-1)/max(r,.02);cl,cr=min(cl,.5),min(cr,.5);t=cl+(2*pi-cl-cr)*j/(NT-1);a=t if t<pi else t-2*pi;h=0
        for c,w,hh in((.018,.016,.007),(.052,.007,.0035),(.150,.008,.004),(.170,.004,.003),(.282,.008,.004),(.300,.004,.003),(.452,.009,.005)): h=max(h,ridge(z,c,w,hh))
        if .052<z<.452:
            for q0 in range(4):
                e=((a-(pi/4+q0*pi/2)+pi)%(2*pi)-pi)*r
                for c,w,hh in((-.022,.0035,.0035),(0,.0055,.004),(.022,.0035,.0035)): h=max(h,ridge(e,c,w,hh))
        if .31<z<.445:
            for q0 in range(4):
                e=((a-q0*pi/2+pi)%(2*pi)-pi)
                for kx in range(-2,3):
                    for kz in range(3):
                        d=math.hypot((e-kx*.215)*r,(z-(.328+kz*.043)))/.0145
                        if d<1: h=max(h,.013*(1-d**2.4)**.6+.004*(d<.45))
        for q0 in(pi/2,-pi/2):                                # striking seat, a lotus
            e=((a-q0+pi)%(2*pi)-pi)*r;d=math.hypot(e,z-.105);th=math.atan2(z-.105,e)
            if d<.036: h=max(h,.006*(1-(d/.036)**6)*(.72+.28*abs(math.cos(4*th)) if d>.014 else 1))
        dent=.006*fb(math.cos(a)*r*9,math.sin(a)*r*9,z*9,2)-.0022*max(0,fb(math.cos(a)*r*60,math.sin(a)*r*60,z*60,3)-.12)
        R=r+h*k+dent*k+(crack(a,z) if z<.46 else 0)+.010*ss(.1,0,abs(a))*ss(.02,.06,gap(z,1))
        v.append((R*math.sin(a),-R*math.cos(a),z))
for i in range(NZ-1):
    for j in range(NT-1): a=i*NT+j;f.append((a,a+1,a+NT+1,a+NT))
bell=obj('bell',v,f,'bell');bell.data.materials.append(MAT['bellin']);mo=bell.modifiers.new('s','SOLIDIFY');mo.thickness=.017;mo.offset=-1;mo.material_offset=1;mo.material_offset_rim=1
HEAD=[bell]
def tube(pts,r,m,seg=14,n=None,closed=False,rf=None,name='t'):
    pts=[Vector(p) for p in pts];c=[]
    n=n or max(12,len(pts)*7);N=len(pts)
    def cr(t):
        t*=(N if closed else N-1);i=int(t) if closed else min(int(t),N-2);u=t-i;g=lambda k:pts[k%N] if closed else pts[min(max(k,0),N-1)];a,b,c_,d=g(i-1),g(i),g(i+1),g(i+2)
        return .5*((2*b)+(c_-a)*u+(2*a-5*b+4*c_-d)*u*u+(3*b-a-3*c_+d)*u**3)
    C=[cr(i/n) for i in range(n if closed else n+1)];v=[];f=[];T=(C[1]-C[0]).normalized();U=T.orthogonal().normalized();M=len(C)
    for i,p in enumerate(C):
        T=((C[(i+1)%M] if closed or i<M-1 else p)-(C[i-1] if closed or i else p)).normalized();U=(U-T*U.dot(T)).normalized();W=T.cross(U);R=r*(rf(i/n) if rf else 1)
        v+=[p+(U*math.cos(k*2*pi/seg)+W*math.sin(k*2*pi/seg))*R for k in range(seg)]
    for i in range(M if closed else M-1):
        for k in range(seg): a,b=i*seg+k,i*seg+(k+1)%seg;c_=(i+1)%M*seg;f.append((a,b,c_+(k+1)%seg,c_+k))
    if not closed: f+=[tuple(range(seg))[::-1],tuple(range((M-1)*seg,M*seg))]
    return obj(name,v,f,m)
def lathe(pr,m,mat,seg=64,name='l'):                           # pr: (radius, along)
    v=[];f=[]
    for r,h in pr: v+=[mat@Vector((r*math.cos(k*2*pi/seg),r*math.sin(k*2*pi/seg),h)) for k in range(seg)]
    for i in range(len(pr)-1):
        for k in range(seg): a,b=i*seg+k,i*seg+(k+1)%seg;f.append((a,b,b+seg,a+seg))
    o=obj(name,v,f,m);e=o.modifiers.new('b','BEVEL');e.width=.0011;e.segments=2;e.limit_method='ANGLE';e.angle_limit=.6;w=o.modifiers.new('w','WEIGHTED_NORMAL');return o
def frame(p,d): z=Vector(d).normalized();return Matrix.Translation(p)@z.to_track_quat('Z','Y').to_matrix().to_4x4()
def box(c,s,m,rot=(0,0,0),bev=.004):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c,rotation=rot);o=bpy.context.object;o.scale=s;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(MAT[m]);e=o.modifiers.new('b','BEVEL');e.width=min(bev,min(s)*.4);e.segments=3;o.data.shade_smooth();o.modifiers.new('w','WEIGHTED_NORMAL');return o
# hanger on the crown, one arm broken
HEAD.append(tube([(-.055,0,.535),(-.062,0,.585),(-.034,0,.628),(0,0,.640),(.034,0,.628),(.062,0,.585),(.055,0,.535)],.0135,'bell',18,70,rf=lambda t:1.15-.35*math.sin(pi*t)+.10*math.sin(t*44)))
HEAD.append(tube([(0,-.050,.535),(0,-.058,.575),(0,-.040,.606)],.012,'bell',16,30,rf=lambda t:1.1-.45*t+.12*math.sin(t*20)))
cp=[Vector(p) for p in((.010,-.004,.652),(.055,-.020,.640),(.105,-.040,.585),(.160,-.062,.500),(.196,-.078,.400),(.212,-.086,.290),(.224,-.092,.190))];pc=[]   # the broken chain, lying against the bell
for i in range(len(cp)-1):
    for k in range(40): pc.append(cp[i].lerp(cp[i+1],k/40))
for _ in range(400): pc=[pc[0]]+[(pc[i-1]+pc[i]*2+pc[i+1])/4 for i in range(1,len(pc)-1)]+[pc[-1]]
need=0;l=0;n_=0
for i in range(1,len(pc)):
    l+=(pc[i]-pc[i-1]).length
    if l>=need:
        d=(pc[i]-pc[i-1]).normalized();out=Vector((pc[i].x,pc[i].y,.15)).normalized();w=d.cross(out).normalized() if n_%2 else d.cross(d.cross(out)).normalized();HEAD.append(tube([pc[i]+d*math.cos(t)*.0215+w*math.sin(t)*.0125 for t in [k*pi/8 for k in range(16)]],.0044,'steel',10,44,True));need+=.0315;n_+=1
# lenses behind the split
F=Vector((0,-1,0));O=Vector((0,-.045,.205))
HEAD.append(lathe([(.0,-.05),(.150,-.05),(.158,-.03),(.158,.0),(.146,.004),(.144,.012),(.118,.012),(.116,.004),(.062,.004)],'dark',frame(O,F),96))
for i in range(48): a=i*2*pi/48;HEAD.append(box(O+Vector((.151*math.cos(a),-.010,.151*math.sin(a))),(.005,.014,.010),'steel',(0,-a,0),.001))
def lens(p,r,deep):
    M=frame(p,F);HEAD.append(lathe([(r*1.34,-deep),(r*1.34,-.002),(r*1.27,.004),(r*1.24,.004),(r*1.22,-.001),(r*1.16,-.001),(r*1.14,.006),(r*1.06,.007),(r*1.02,.002),(r*.98,-.012),(r*.80,-.013),(r*.78,-.024),(r*.56,-.025),(r*.54,-.036)],'steel',M,72))
    HEAD.append(lathe([(r*.545,-.036),(r*.30,-.040),(.0001,-.041)],'ember',M,48));HEAD.append(lathe([(r*1.0*math.cos(t),-.006+r*.42*math.sin(t)) for t in [k*pi/2/14 for k in range(15)]],'glass',M,64))
lens(O+F*.030,.044,.05)
for i in range(9):
    a=pi/2+i*2*pi/9;lens(O+Vector((.099*math.cos(a),-.014-.004*(i%2),.099*math.sin(a))),.0185+.0035*(i%3==0),.03)
    tube_=tube([O+Vector((.066*math.cos(a+.3),-.006,.066*math.sin(a+.3))),O+Vector((.074*math.cos(a+.36),-.030,.074*math.sin(a+.36))),O+Vector((.086*math.cos(a+.36),-.028,.086*math.sin(a+.36))),O+Vector((.116*math.cos(a+.34),.004,.116*math.sin(a+.34)))],.0026,'rubber',8,24);HEAD.append(tube_)
HEAD.append(lathe([(.0,.0),(.075,.0),(.085,-.03),(.185,-.03),(.193,-.018),(.193,-.004),(.182,.0),(.182,.006),(.120,.010)],'dark',Matrix.Translation((0,0,.062)),96))
# ---- pose. Hands and feet are placed first, elbows and knees follow
def bend(a,b,l1,l2,hint):
    a,b,h=Vector(a),Vector(b),Vector(hint);d=b-a;D=min(d.length,(l1+l2)*.9995);u=d.normalized();x=(l1*l1-l2*l2+D*D)/(2*D);h=(h-u*h.dot(u)).normalized();return a+u*x+h*math.sqrt(max(l1*l1-x*x,0))
SG=1.235                                                       # sword size, before the body is scaled up
MOUTH=Vector((.238,-.165,-.795));AX=Vector((.366,.710,-.603)).normalized()          # mouth of the sheath, and the way it points
E1=(Vector((1,0,0))-AX*AX.x).normalized();UP=(Vector((0,0,1))-AX*AX.z).normalized();UP=(UP-E1*UP.dot(E1)).normalized()
SH={1:Vector((.292,.012,-.325)),-1:Vector((-.292,.012,-.325))}
WR={1:MOUTH+AX*.098+E1*.064+UP*.080,-1:Vector((-.372,-.128,-.835))}
EL={1:bend(SH[1],WR[1],.297,.303,(.55,1,.1)),-1:bend(SH[-1],WR[-1],.297,.303,(-.75,1,0))}
HP={1:Vector((.118,.02,-.930)),-1:Vector((-.118,.02,-.930))}
AN={1:Vector((.232,.165,-1.930)),-1:Vector((-.200,-.215,-1.930))}
KN={k:bend(HP[k],AN[k],.535,.520,(k*.38,-1,0)) for k in(1,-1)};YAW={1:math.radians(38),-1:math.radians(-9)}
# ---- neck, spine and cables
before=set(bpy.data.objects)
for i in range(11):
    z=.030-.047*i;y=.030+.055*math.sin(i/10*pi*.9);s=1+.035*i;M=Matrix.Translation((0,y,z))@Matrix.Rotation(.10*math.cos(i*.5),4,'X')
    lathe([(.0,-.016),(.036*s,-.016),(.044*s,-.012),(.046*s,-.006),(.039*s,-.002),(.039*s,.004),(.046*s,.008),(.044*s,.013),(.030*s,.016),(.0,.016)],'steel',M,48);lathe([(.031*s,.016),(.034*s,.022),(.031*s,.030)],'rubber',M,40)
    box((0,y+.060*s,z-.008),(.013,.062*s,.022),'steel',(-.5,0,0),.004)
    for k in(1,-1): box((k*.052*s,y+.012,z-.002),(.050*s,.017,.013),'steel',(0,k*.38,k*-.35),.003)
rn=random.Random(8)
for i in range(26):
    a=(i/26)*2*pi+rn.uniform(-.1,.1);r0=rn.uniform(.070,.150);r1=.125+.06*abs(math.cos(a))+rn.uniform(-.02,.03);fr=-math.cos(a);x0,y0=r0*math.sin(a),-r0*math.cos(a)
    e=(r1*math.sin(a)*1.35,-r1*math.cos(a)*.62+.03,-.27+rn.uniform(-.07,.03));sag=rn.uniform(.0,.05);R=rn.choice([.0045,.006,.008,.0115,.015]);rib=R>.008
    tube([(x0,y0,.07),(x0*1.02,y0*1.02,-.01),((x0*.45+e[0]*.45)+rn.uniform(-.02,.02),(y0*.5+e[1]*.45)-sag*(1 if y0<0 else -1),-.10+rn.uniform(-.02,.03)),(e[0]*1.02,e[1]*1.05,-.19),e],R,'rubber',14,150 if rib else 50,rf=(lambda t:1+.17*(math.sin(t*150*pi*.5)>0)) if rib else None)
    lathe([(R*.9,-.012),(R*1.55,-.012),(R*1.65,-.008),(R*1.65,.006),(R*1.35,.010),(R*1.0,.012)],'trim' if i%3==0 else 'steel',frame(e,Vector((x0-e[0],y0-e[1],.12))),24)
def piston(a,b,r,k=.55):
    a,b=Vector(a),Vector(b);d=b-a;l=d.length;M=frame(a,d)
    lathe([(0,0),(r*1.1,0),(r*1.2,.004),(r*1.2,.02),(r,.024),(r,l*k-.016),(r*1.18,l*k-.012),(r*1.18,l*k),(r*.75,l*k+.004),(r*.55,l*k+.004)],'dark',M,40);lathe([(r*.52,l*k-.01),(r*.52,l-.012)],'steel',M,32);lathe([(0,l-.02),(r*.9,l-.018),(r*1.05,l-.012),(r*1.05,l+.004),(0,l+.008)],'steel',M,32)
for k in(1,-1): piston((k*.115,-.045,-.255),(k*.125,-.035,.045),.0125);piston((k*.075,.085,-.255),(k*.095,.10,.045),.0115)
NECK=set(bpy.data.objects)-before
# ---- chest
lathe([(.150,-.012),(.172,-.008),(.176,.004),(.170,.014),(.150,.017),(.128,.012),(.120,.0),(.128,-.01),(.150,-.012)],'dark',Matrix.Translation((0,.02,-.268))@Matrix.Diagonal((1.28,.82,1,1)),96)
for i in range(7):
    z=-.330-.062*i;w=.200-.0045*(i-2)**2;d=.128-.003*(i-2)**2
    for k in(1,-1):
        P_=[(k*.020,.085,z+.035),(k*w*.62,.120,z+.030),(k*w*1.02,.050,z+.012),(k*w*.98,-.045,z-.018),(k*w*.62,-d*.95,z-.040),(k*.032,-d*1.02,z-.034)]
        tube(P_,.0112,'dark',14,60,rf=lambda t:.85+.35*math.sin(pi*t));tube([Vector(p)*1.0+Vector((k*.004,-.004,.013)) for p in P_[1:]],.0030,'trim',8,50)
        for q0 in(.35,.62,.86): pass
for i in range(8): z=-.315-.056*i;box((0,-.132+.0009*(i-2)**2,z),(.052-.002*i,.026,.046),'dark',(.03,0,0),.007);lathe([(0,0),(.0085,0),(.0095,.003),(.007,.006),(0,.0065)],'trim',frame((0,-.145+.0009*(i-2)**2,z),F),20)
core=lathe([(0,-.62),(.075,-.60),(.085,-.50),(.100,-.40),(.095,-.32),(.06,-.28),(0,-.27)],'rubber',Matrix.Translation((0,.01,0)),48)
for i in range(16):
    a=rn.uniform(-1.2,1.2)+(pi if i%4==0 else 0);x,y=.105*math.sin(a),-.085*math.cos(a);tube([(x*.8,y*.8,-.28),(x*1.15+rn.uniform(-.02,.02),y*1.1,-.37),(x+rn.uniform(-.04,.04),y*1.12,-.47),(x*.9,y,-.62)],rn.choice([.004,.006,.009]),'rubber',10,40)
# ---- shoulders and arms
def shoulder(k):
    c=Vector((k*.292,.012,-.325))
    piston((k*.10,-.045,-.285),(k*.262,-.030,-.300),.017);piston((k*.10,.060,-.300),(k*.262,.055,-.310),.015);tube([(k*.13,-.085,-.300),(k*.20,-.105,-.283),(k*.285,-.075,-.296)],.016,'dark',18,30)
    lathe([(0,-.075),(.050,-.075),(.060,-.068),(.062,-.050),(.054,-.046),(.054,-.030),(.068,-.026),(.070,.026),(.054,.030),(.054,.046),(.062,.050),(.060,.068),(.050,.075),(.036,.076),(.034,.066),(0,.066)],'dark',frame(c,F),72)
    for j in range(8): a=j*pi/4;lathe([(0,0),(.0055,0),(.0055,.004),(0,.0045)],'trim',frame(c+Vector((.043*math.cos(a),-.074,.043*math.sin(a))),F),6)
    e=EL[k].copy();lathe([(.030,0),(.038,.01),(.040,.06),(.034,.10),(.030,.20),(.036,.24),(.036,.29),(.022,.30)],'dark',frame(e,c-e),48);piston(e+Vector((k*.045,-.03,.03)),c+Vector((k*.052,-.035,-.02)),.011);piston(e+Vector((k*-.03,-.045,.04)),c+Vector((k*-.03,-.05,-.03)),.010)
    tube([c+Vector((k*.02,-.055,.05)),c+Vector((k*.075,-.078,-.03)),c+Vector((k*.07,-.055,-.16)),e+Vector((k*.02,-.045,.02))],.0085,'rubber',12,90,rf=lambda t:1+.15*(math.sin(t*140)>0))
for k in(1,-1): shoulder(k)
# lacquered shoulder guard on his left, six overlapping lames laced with cord
def lame(i,k=1):
    n,mz=60,12;v=[];f=[];r0=.118+.010*i;z0=-.232-.050*i;th0=-1.85;th1=1.35;cx=k*(.262+.010*i)
    for a in range(n+1):
        t=th0+(th1-th0)*a/n
        for b in range(mz+1):
            u=b/mz;chip=.0035*max(0,noise.noise(Vector((t*9,i*3.1,0))))*(b==mz);R=r0+.016*u+.0035*math.sin(u*pi);x=cx+k*R*math.cos(t)*(.78+.05*i*.4);y=.012+R*1.04*math.sin(t);z=z0-.066*u+chip+.022*math.cos(t)*(1-u)*(i==0)-.010*abs(math.sin(t))**3;v.append((x,y,z))
    for a in range(n):
        for b in range(mz): p=a*(mz+1)+b;f.append((p,p+mz+1,p+mz+2,p+1) if k<0 else (p,p+1,p+mz+2,p+mz+1))
    o=obj('lame',v,f,'lacquer');s=o.modifiers.new('s','SOLIDIFY');s.thickness=.0045;e=o.modifiers.new('b','BEVEL');e.width=.0012;e.segments=2
    tube([v[a*(mz+1)+mz] for a in range(0,n+1,3)],.0036,'trim',10,90)
    if i<5:
        for a in range(3,n,3):
            for off in(-.004,.004):
                p=Vector(v[a*(mz+1)+7]);q_=Vector(v[a*(mz+1)+11]);d=Vector((k*math.cos(th0+(th1-th0)*a/n),math.sin(th0+(th1-th0)*a/n),0));s_=Vector((0,0,1)).cross(d)*off;tube([p+s_+d*.001,p+s_*1.4+d*.0055,q_+s_*1.4+d*.006,q_+s_+d*.001],.0024,'cord',8,12)
    for a in range(3,n,6):
        p=Vector(v[a*(mz+1)+mz-2]);t=th0+(th1-th0)*a/n;d=Vector((k*math.cos(t),math.sin(t),.05));lathe([(0,0),(.0042,0),(.0046,.0016),(.0026,.0036),(0,.004)],'trim',frame(p+d.normalized()*.0005,d),14)
    P2=[Vector(v[a*(mz+1)+1]) for a in range(0,n+1,2)];tube([p+Vector((0,0,-.001)) for p in P2],.0022,'trim',8,90)
for i in range(6): lame(i)
v=[];f=[]                                                      # cap over the joint
for a in range(41):
    for b in range(25):
        t=-1.95+3.4*a/40;u=b/24*1.35;R=.128;v.append((.215+R*math.sin(u)*math.cos(t)*1.12+.05*math.sin(u),.012+R*1.02*math.sin(u)*math.sin(t),-.262+R*.62*math.cos(u)))
for a in range(40):
    for b in range(24): p=a*25+b;f.append((p,p+1,p+26,p+25))
o=obj('cap',v,f,'lacquer');s=o.modifiers.new('s','SOLIDIFY');s.thickness=.006;tube([v[a*25+24] for a in range(0,41,2)],.0046,'trim',12,80)
# ---- robe: real cloth, dropped over the right shoulder and chest
def collider(o): m=o.modifiers.new('c','COLLISION');o.collision.thickness_outer=.012;o.collision.cloth_friction=28
prox=[]
def ell(c,s,rot=(0,0,0)): bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24,location=c,rotation=rot);o=bpy.context.object;o.scale=s;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);collider(o);prox.append(o)
ell((0,.01,-.50),(.215,.150,.30));ell((-.30,.012,-.33),(.088,.095,.085));ell((SH[-1]+EL[-1])/2,(.072,.075,.20),(EL[-1]-SH[-1]).to_track_quat('Z','Y').to_euler());ell((EL[-1]+WR[-1])/2,(.058,.060,.17),(WR[-1]-EL[-1]).to_track_quat('Z','Y').to_euler());ell((.27,.012,-.33),(.175,.155,.115));ell((.35,.012,-.52),(.15,.16,.24));ell((0,.03,-.17),(.112,.110,.20))
n=132;W=1.46;v=[];f=[];ix={}
ang=.42
for a in range(n+1):
    for b in range(n+1):
        x,y=(a/n-.5)*W,(b/n-.5)*W;X=x*math.cos(ang)-y*math.sin(ang)-.115;Y=x*math.sin(ang)+y*math.cos(ang)+.02
        hole=math.hypot((X-.02)/.155,(Y-.02)/.150)<1 or (X>.13 and Y<.12);edge=min(a,b,n-a,n-b)/n;torn=edge<.045+.055*noise.noise(Vector((a*.13,b*.13,4)))+.06*max(0,noise.noise(Vector((a*.34,b*.34,9))))
        rip=noise.noise(Vector((a*.09,b*.09,17)))>.62
        if not(hole or torn or rip): ix[a,b]=len(v);v.append((X,Y,.085-.05*math.hypot(X,Y)+.006*noise.noise(Vector((X*9,Y*9,0)))))
for a in range(n):
    for b in range(n):
        q0=[(a,b),(a+1,b),(a+1,b+1),(a,b+1)]
        if all(k in ix for k in q0): f.append([ix[k] for k in q0])
bm=bmesh.new();me=bpy.data.meshes.new('robe');me.from_pydata(v,[],f);bm.from_mesh(me)
seen=set();best=[]
for x in bm.verts:
    if x in seen: continue
    st=[x];comp=[];seen.add(x)
    while st:
        u=st.pop();comp.append(u)
        for e in u.link_edges:
            w=e.other_vert(u)
            if w not in seen: seen.add(w);st.append(w)
    if len(comp)>len(best): best=comp
B=set(best);bmesh.ops.delete(bm,geom=[x for x in bm.verts if x not in B],context='VERTS');bm.to_mesh(me);me.materials.append(MAT['cloth']);robe=bpy.data.objects.new('robe',me);S.collection.objects.link(robe);me.shade_smooth()
uvl=me.uv_layers.new(name='UVMap')
for lp in me.loops: c=me.vertices[lp.vertex_index].co;uvl.data[lp.index].uv=(c.x*3.2,c.y*3.2)
cl=robe.modifiers.new('cl','CLOTH');s=cl.settings;s.quality=7;s.mass=.32;s.tension_stiffness=s.compression_stiffness=16;s.shear_stiffness=6;s.bending_stiffness=.10;s.air_damping=1.4;cl.collision_settings.collision_quality=4;cl.collision_settings.distance_min=.006;cl.collision_settings.use_self_collision=True;cl.collision_settings.self_distance_min=.005
S.frame_end=80;cl.point_cache.frame_end=80
for fr in range(1,81): S.frame_set(fr)
dg=bpy.context.evaluated_depsgraph_get();me2=bpy.data.meshes.new_from_object(robe.evaluated_get(dg));robe.modifiers.clear();robe.data=me2
z=[x.co.z for x in me2.vertices];print('robe z',min(z),max(z),len(z))
m=robe.modifiers.new('ss','SUBSURF');m.levels=m.render_levels=1;m=robe.modifiers.new('so','SOLIDIFY');m.thickness=.0022

# ---- waist, legs, arms, hands
for i in range(9):
    z=-.505-.043*i;M=Matrix.Translation((0,.045,z));s_=1.32
    lathe([(0,-.016),(.036*s_,-.016),(.046*s_,-.006),(.039*s_,.0),(.046*s_,.008),(.030*s_,.016),(0,.016)],'steel',M,40);box((0,.045+.06*s_,z-.006),(.013,.07,.022),'steel',(-.4,0,0),.004)
for i in range(14):
    a=i/14*2*pi+.2;r1=.125;r2=.110;tube([(r1*math.sin(a)*1.2,-r1*math.cos(a)*.75+.02,-.69),(r1*.78*math.sin(a+.12),-r1*.62*math.cos(a+.12)+.03,-.77),(r2*math.sin(a+.2)*1.2,-r2*math.cos(a+.2)*.8+.02,-.87)],rn.choice([.006,.009,.012]),'rubber',12,40)
lathe([(.02,-.06),(.100,-.055),(.135,-.02),(.140,.01),(.128,.035),(.105,.045),(.02,.05)],'dark',Matrix.Translation((0,.02,-.90))@Matrix.Diagonal((1.05,.80,1,1)),72)
def joint(c,r,h,ax=(1,0,0)): lathe([(0,-h),(r*.72,-h),(r*.86,-h*.92),(r*.88,-h*.68),(r*.76,-h*.62),(r*.76,-h*.42),(r,-h*.36),(r,h*.36),(r*.76,h*.42),(r*.76,h*.62),(r*.88,h*.68),(r*.86,h*.92),(r*.72,h),(r*.5,h),(r*.46,h*.82),(0,h*.82)],'dark',frame(c,ax),56);lathe([(0,0),(r*.30,0),(r*.33,.004),(r*.2,.007),(0,.007)],'trim',frame(Vector(c)+Vector(ax)*h*.82,ax),24);lathe([(0,0),(r*.30,0),(r*.33,.004),(r*.2,.007),(0,.007)],'trim',frame(Vector(c)-Vector(ax)*h,-Vector(ax)),24)
def limb(a,b,r,plate_=None):
    a,b=Vector(a),Vector(b);d=(b-a);l=d.length;M=frame(a,d)
    lathe([(r*.5,.02),(r*.8,.03),(r,.07),(r*1.02,l*.35),(r*.72,l*.62),(r*.62,l*.8),(r*.80,l*.9),(r*.78,l-.03),(r*.5,l-.02)],'dark',M,48)
    s1=d.normalized().cross(Vector((0,1,0))).normalized()
    for q0 in(1,-1): piston(a+s1*q0*r*1.25+d*.06+Vector((0,.01,0)),b+s1*q0*r*1.0-d*.06+Vector((0,.01,0)),r*.26)
    tube([a+Vector((0,-r*1.0,-.02)),a+d*.3+Vector((r*.5,-r*1.25,0)),a+d*.7+Vector((-r*.3,-r*1.1,0)),b+Vector((0,-r*.9,.03))],r*.20,'rubber',12,110,rf=lambda t:1+.15*(math.sin(t*160)>0))
LEG={}
for k,ky,ay in((1,-.015,.045),(-1,-.095,-.035)):
    h=tuple(HP[k]);kn=tuple(KN[k]);an=tuple(AN[k]);LEG[k]=(h,kn,an)
    joint(h,.058,.050);limb(h,kn,.046);joint(kn,.052,.050);limb(kn,an,.038);joint(an,.034,.040)
    v=[];f=[]                                                  # knee and shin plate, lacquer
    for a in range(25):
        for b in range(41):
            t=-1.15+2.3*a/24;u=b/40;z=kn[2]+.075-.40*u;y0=kn[1]+(an[1]-kn[1])*max(0,(u-.19)/.81*.75);R=.066-.018*u+.014*math.exp(-((u-.17)/.13)**2)+.006*math.exp(-(t/.12)**2);w=1-.35*abs(u-.45)**2;v.append((kn[0]+(an[0]-kn[0])*u*.7+R*math.sin(t*w),y0-R*math.cos(t*w)*1.12,z))
    for a in range(24):
        for b in range(40): p=a*41+b;f.append((p,p+1,p+42,p+41))
    o=obj('shin',v,f,'lacquer');m_=o.modifiers.new('s','SOLIDIFY');m_.thickness=.005
    for e_ in([v[b] for b in range(0,41,3)],[v[24*41+b] for b in range(0,41,3)],[v[a*41] for a in range(0,25,3)],[v[a*41+40] for a in range(0,25,3)]): tube(e_,.0034,'trim',10,60)
    for b in(9,20,31): tube([v[a*41+b] for a in range(0,25,2)],.0030,'cord',8,50)
    b4=set(bpy.data.objects);fx,fy=an[0],an[1]                                         # foot on a tall wooden sandal
    box((fx,fy-.055,-1.990),(.070,.150,.030),'dark',(0,0,0),.010);box((fx,fy+.045,-1.985),(.050,.060,.040),'dark',(0,0,0),.010)
    for j in range(4): x=fx+(-.030+.020*j);tube([(x,fy-.115,-1.984),(x*1.0,fy-.150,-1.980),(x,fy-.180,-1.996)],.0095,'steel',12,16);lathe([(0,-.010),(.0105,-.010),(.0115,0),(.0105,.010),(0,.010)],'dark',frame((x,fy-.150,-1.981),(1,0,0)),20)
    box((fx,fy-.055,-2.022),(.104,.300,.022),'wood',(0,0,0),.006);box((fx,fy-.135,-2.060),(.100,.024,.060),'wood',(0,0,0),.003);box((fx,fy+.030,-2.060),(.100,.024,.060),'wood',(0,0,0),.003)
    for q0 in(1,-1): tube([(fx,fy-.150,-2.008),(fx+q0*.020,fy-.120,-1.966),(fx+q0*.046,fy-.060,-1.958),(fx+q0*.050,fy+.010,-2.008)],.0058,'cord',12,30)
    bpy.context.view_layer.update();TR=Matrix.Translation((fx,fy,0))@Matrix.Rotation(YAW[k],4,'Z')@Matrix.Translation((-fx,-fy,0))
    for o in set(bpy.data.objects)-b4: o.matrix_world=TR@o.matrix_world
def hand(w,d,k,curl):
    w=Vector(w);d=Vector(d).normalized();side=d.cross(Vector((0,1,0))).normalized()*k;fr_=Vector((0,-1,0))
    M=Matrix((( *side,0),(*d,0),(*side.cross(d),0),(0,0,0,1))).transposed();M.translation=w+d*.052
    for x in range(4):
        c=w+d*.050+side*(-.030+.020*x);tube([w+side*(-.016+.011*x)+d*.004,c,c+d*.040],.0085,'dark',12,16);lathe([(0,-.0085),(.0075,-.0085),(.0085,-.005),(.0085,.005),(.0075,.0085),(0,.0085)],'trim',frame(c+d*.042,side),20)
    box(w+d*.045+side.cross(d)*.006*k,(.060,.012,.060),'dark',(0,0,0),.005)
    def finger(base,dr,ls,r,cu):
        p=base;q0=dr.normalized();axis=side
        for i,l in enumerate(ls):
            q0=(Matrix.Rotation(cu*(.7+.35*i)*1.0,4,axis)@q0).normalized();e=p+q0*l;r_=r*(1-.13*i);lathe([(r_*.55,.004),(r_*.95,.008),(r_,l*.35),(r_*.78,l*.8),(r_*.7,l-.004)] if i<len(ls)-1 else [(r_*.6,.004),(r_*.95,.008),(r_*.8,l*.55),(r_*.35,l*.9),(.0003,l*1.12)],'dark' if i<len(ls)-1 else 'steel',frame(p,q0),24);lathe([(0,-r_*.95),(r_*.9,-r_*.95),(r_*1.05,-r_*.4),(r_*1.05,r_*.4),(r_*.9,r_*.95),(0,r_*.95)],'steel',frame(e,axis),20) if i<len(ls)-1 else None;p=e
    for x,(ls) in enumerate(((.052,.036,.034),(.058,.040,.038),(.054,.037,.035),(.042,.030,.030))): finger(w+d*.094+side*(-.030+.020*x),d+side*(-.12+.08*x),ls,.0088,curl*(.62,.95,1.30,1.62)[x])
    finger(w+d*.030-side*.036,d*.75-side*.75+fr_*.35,(.040,.036,.034),.0098,curl*.5)
for k in(1,-1):
    el,wr=EL[k],WR[k];joint(el,.044,.046);limb(el,wr,.036);joint(wr,.026,.030);d=(wr-el).normalized();lathe([(.028,-.02),(.040,-.018),(.043,-.010),(.043,.006),(.036,.012),(.028,.012)],'trim',frame(wr-d*.055,d),48)
hand(WR[-1]+(WR[-1]-EL[-1]).normalized()*.022,(WR[-1]-EL[-1]).normalized()+Vector((.05,.10,-.35)),-1,.30)
# left hand, closed around the sheath
def rad(ph,ex): return math.hypot(.0232*SG*math.cos(ph),.0148*SG*math.sin(ph))+ex
def grip(t,ph,ex): ph=math.radians(ph);return MOUTH+AX*t+(E1*math.cos(ph)-UP*math.sin(ph))*rad(ph,ex)
def knuckle(p,r_,ax,m='steel'): lathe([(0,-r_*.95),(r_*.9,-r_*.95),(r_*1.05,-r_*.4),(r_*1.05,r_*.4),(r_*.9,r_*.95),(0,r_*.95)],m,frame(p,ax),20)
def bone(a,b,r_,m='dark',tip=False):
    l=(b-a).length;lathe([(r_*.6,.004),(r_*.95,.008),(r_*.8,l*.55),(r_*.35,l*.9),(.0003,l*1.05)] if tip else [(r_*.55,.004),(r_*.95,.008),(r_,l*.35),(r_*.78,l*.8),(r_*.7,l-.004)],m,frame(a,b-a),24)
W0=WR[1];Kn=[]
for j in range(4):
    t=.040+.0215*j;f_=(1,1.06,1.0,.86)[j];P_=[grip(t+.002*(j-1.5),-6,.0150),grip(t,52,.0112),grip(t+.001,118,.0108),grip(t+.002,118+66*f_,.0104)];Kn.append(P_[0])
    for i in range(3): bone(P_[i],P_[i+1],.0094*(1-.10*i),'dark' if i<2 else 'steel',i==2)
    for i in(1,2): knuckle(P_[i],.0092*(1-.09*i),AX)
    knuckle(P_[0],.0105,AX,'trim');tube([W0+AX*(.018-.012*j)*-1+E1*.004,(W0+P_[0])/2+E1*.012+UP*.004,P_[0]],.0088,'dark',12,18)
c=(W0+Kn[1]+Kn[2])/3+E1*.004;zq=(Kn[1]-W0).normalized();yq=AX.cross(zq).normalized();box(c,(.066,.013,.056),'dark',Matrix((AX,yq,zq)).transposed().to_euler(),.005)
TH=[W0-AX*.026-E1*.010-UP*.012,grip(.028,-52,.0190),grip(.022,-92,.0125),grip(.026,-138,.0112)]
for i in range(3): bone(TH[i],TH[i+1],.0105*(1-.08*i),'dark' if i<2 else 'steel',i==2)
for i in(0,1,2): knuckle(TH[i],.0102*(1-.06*i),AX)
# forearm guard, wrapped round the bent arm
v=[];f=[];el,wr=EL[1],WR[1];MF=frame(el,wr-el);lf=(wr-el).length;oq=MF.to_3x3().transposed()@Vector((.9,-.45,.2));t0=math.atan2(oq.y,oq.x)
for a in range(25):
    for b in range(31):
        t=-1.3+2.6*a/24;u=b/30;R=.056-.012*u+.004*math.cos(t*2);v.append(MF@Vector((R*math.cos(t+t0),R*math.sin(t+t0),lf*(.17+.62*u))))
for a in range(24):
    for b in range(30): p=a*31+b;f.append((p,p+1,p+32,p+31))
o=obj('bracer',v,f,'lacquer');m_=o.modifiers.new('s','SOLIDIFY');m_.thickness=.005
for e_ in([v[b] for b in range(0,31,3)],[v[24*31+b] for b in range(0,31,3)],[v[a*31] for a in range(0,25,3)],[v[a*31+30] for a in range(0,25,3)]): tube(e_,.0032,'trim',10,50)
for b in(8,15,22): tube([v[a*31+b] for a in range(0,25,2)],.0028,'cord',8,50)
# rope of a shrine around the waist, with folded paper
def wst(a,r=1,z=-.800): return Vector((.172*r*math.sin(a),.022-.142*r*math.cos(a),z+.012*math.cos(a)))
for q0 in range(3):
    pts=[]
    for i in range(150): a=i*2*pi/150;ph=a*13+q0*2*pi/3;c=wst(a);o_=Vector((math.sin(a),-math.cos(a),0));pts.append(c+o_*math.cos(ph)*.0155+Vector((0,0,1))*math.sin(ph)*.0155)
    tube(pts,.0172,'rope',14,900,True,rf=lambda t:1+.05*math.sin(t*1700))
for a,l in((-.62,5),(-.22,6),(.40,5),(1.05,4)):
    p=wst(a,1.10,-.822);o_=Vector((math.sin(a),-math.cos(a),0));s1=Vector((math.cos(a),math.sin(a),0));v=[];f=[]
    for i in range(l):
        x0=(-.5 if i%2 else 0)*.030+(.004*i if i%2 else -.004*i);z0=-.036*i
        for u,w_ in((0,0),(1,0),(1,1),(0,1)): v.append(p+s1*(x0+u*.034-.010)+Vector((0,0,z0-w_*.044-u*.012))+o_*(.010*i+.012*(u if i%2 else 1-u)))
        f.append(tuple(range(i*4,i*4+4)))
    o=obj('shide',v,f,'paper',False);m_=o.modifiers.new('s','SOLIDIFY');m_.thickness=.0008
for x in(-.016,.016): tube([wst(.08,1.1,-.80)+Vector((x*.4,-.012,0)),wst(.08,1.16,-.86)+Vector((x,-.018,0)),wst(.08,1.12,-.95)+Vector((x*1.6,-.022,0)),wst(.08,1.1,-1.04)+Vector((x*2.1,-.02,0))],.0085,'rope',12,120,rf=lambda t:1+.12*math.sin(t*230))
# skirt: pinned at the waist, falls over the legs
for h_,kn_,an_ in LEG.values():
    for a,b,r in((h_,kn_,.078),(kn_,an_,.074)): a,b=Vector(a),Vector(b);ell((a+b)/2,(r,r*1.1,(b-a).length*.60),((b-a).to_track_quat('Z','Y')).to_euler())
ell((0,.02,-.92),(.158,.128,.10))
NA,NB=170,86;v=[];f=[];ix={};tear=lambda a:.045*noise.noise(Vector((math.cos(a)*3,math.sin(a)*3,2)))+.05*max(0,noise.noise(Vector((math.cos(a)*11,math.sin(a)*11,5))))
for i in range(NA):
    a=i*2*pi/NA
    for j in range(NB+1):
        u=j/NB;R=1.03+1.05*u+.10*math.sin(a*17+1.3*math.sin(a*3))*min(1,u*5)*(1-.3*u);c=wst(a,R,-.815-1.02*u);c.z=-.815-1.02*u
        sl=abs((a-.52+pi)%(2*pi)-pi);cut=sl<.05+.46*u and u>.03;hem=u>1-.10-2.2*tear(a)-.13*(math.cos(a*2+.5)>.3)
        hole=noise.noise(Vector((math.cos(a)*5,math.sin(a)*5,u*9+30)))>.60 and u>.35
        if not(cut or hem or hole): ix[i,j]=len(v);v.append(c)
for i in range(NA):
    for j in range(NB):
        q0=[(i,j),((i+1)%NA,j),((i+1)%NA,j+1),(i,j+1)]
        if all(x in ix for x in q0): f.append([ix[x] for x in q0])
inv={b:a for a,b in ix.items()};used=sorted({x for q0 in f for x in q0});rm={x:i for i,x in enumerate(used)};sk=obj('skirt',[v[x] for x in used],[[rm[x] for x in q0] for q0 in f],'cloth');uvl=sk.data.uv_layers.new(name='UVMap');ip=[inv[x] for x in used]
for pl in sk.data.polygons:
    ii=[ip[sk.data.loops[l].vertex_index][0] for l in pl.loop_indices];wr_=max(ii)-min(ii)>NA/2
    for l in pl.loop_indices: i,j=ip[sk.data.loops[l].vertex_index];uvl.data[l].uv=(((i+NA) if wr_ and i<NA/2 else i)/NA*4.2,j/NB*3.3)
vg=sk.vertex_groups.new(name='pin');vg.add([x for x,(i,j) in enumerate(ip) if j<3],1,'REPLACE')
bpy.ops.object.effector_add(type='WIND',location=(-2,-1.2,-1.4),rotation=(0,math.radians(82),math.radians(28)));wd=bpy.context.object;wd.field.strength=55;wd.field.noise=2.2;wd.field.flow=.2
cl=sk.modifiers.new('cl','CLOTH');s=cl.settings;s.vertex_group_mass='pin';s.quality=6;s.mass=.30;s.tension_stiffness=s.compression_stiffness=16;s.shear_stiffness=6;s.bending_stiffness=.12;s.air_damping=1.6;cl.collision_settings.collision_quality=3;cl.collision_settings.distance_min=.006;cl.collision_settings.use_self_collision=True;cl.collision_settings.self_distance_min=.005;cl.point_cache.frame_end=62;S.frame_end=62
for fr in range(1,63): S.frame_set(fr)
dg=bpy.context.evaluated_depsgraph_get();me3=bpy.data.meshes.new_from_object(sk.evaluated_get(dg));sk.modifiers.clear();sk.data=me3;bpy.data.objects.remove(wd);print('skirt',len(me3.vertices),min(x.co.z for x in me3.vertices))
m=sk.modifiers.new('ss','SUBSURF');m.levels=m.render_levels=1;m=sk.modifiers.new('so','SOLIDIFY');m.thickness=.0022
# frayed threads along every torn edge
v=[];f=[]
for ob in(robe,sk):
    bm=bmesh.new();bm.from_mesh(ob.data)
    for e in bm.edges:
        if not e.is_boundary or e.verts[0].co.z>-.12 or (ob is sk and e.verts[0].co.z>-.84): continue
        fc=e.link_faces[0].calc_center_median();mid=(e.verts[0].co+e.verts[1].co)/2;out=(mid-fc).normalized()
        for _ in range(5):
            p=e.verts[0].co.lerp(e.verts[1].co,rn.random());L_=rn.choice([.008,.014,.02,.03,.055])*rn.uniform(.6,1.3);d=(out+Vector((rn.uniform(-.5,.5),rn.uniform(-.5,.5),rn.uniform(-.5,.2)))).normalized();r_=rn.uniform(.0004,.0009);pr=[]
            for i in range(5):
                t=i/4;c=p+d*L_*t+Vector((0,0,-1))*L_*.75*t*t+Vector((math.sin(t*5+p.x*90),math.cos(t*4+p.z*80),0))*L_*.10*t;ri=r_*(1-.6*t);n_=len(v);v+=[c+Vector((ri,0,0)),c+Vector((-ri*.5,ri*.87,0)),c+Vector((-ri*.5,-ri*.87,0))]
                if i:
                    for q0 in range(3): f.append((n_-3+q0,n_-3+(q0+1)%3,n_+(q0+1)%3,n_+q0))
    bm.free()
obj('fray',v,f,'thread');print('threads',len(f)//12)
for p in prox: bpy.data.objects.remove(p)
# ---- finish: tilt the head, apply, bake occlusion, export
piv=Matrix.Translation((0,0,.05))@Matrix.Rotation(math.radians(9),4,'X')@Matrix.Rotation(math.radians(-7),4,'Y')@Matrix.Rotation(math.radians(6),4,'Z')@Matrix.Translation((0,0,-.05))
for o in HEAD: o.matrix_world=piv@o.matrix_world
for x in bpy.context.selected_objects: x.select_set(False)
BODY=1.70;C0=Vector((0,.02,-.268))
def grow(p): return Vector(((p.x-C0.x)*BODY+C0.x,(p.y-C0.y)*BODY+C0.y,(p.z-C0.z)*BODY+C0.z))
bpy.context.view_layer.update();groups={}
dg=bpy.context.evaluated_depsgraph_get()
for o in [o for o in S.collection.objects if o.type=='MESH']:
    hd=o in HEAD;me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));me.transform(o.matrix_world)
    if not hd:
        co=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3)
        if o in NECK: t=np.clip((-.07-co[:,2])/.185,0,1);kk=1+(BODY-1)*t*t*(3-2*t);co[:,0]*=kk;co[:,1]=(co[:,1]-C0.y)*kk+C0.y      # cables only spread out to meet the wider collar
        else: co=(co-np.array(C0))*BODY+np.array(C0)
        me.vertices.foreach_set('co',co.astype(np.float32).ravel());me.update()
    if 'UVMap' not in me.uv_layers: me.uv_layers.new(name='UVMap')
    if me.uv_layers[0].name!='UVMap': me.uv_layers[0].name='UVMap'
    if o is not robe and o is not sk:                                          # box projected, 1 unit = 1 metre
        co=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3);li=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',li);nr=np.empty(len(me.polygons)*3,np.float32);me.polygons.foreach_get('normal',nr);nr=np.abs(nr.reshape(-1,3));lt=np.empty(len(me.polygons),np.int32);me.polygons.foreach_get('loop_total',lt);ax=np.repeat(nr.argmax(1),lt);C=co[li];uv=np.where((ax==0)[:,None],C[:,1:3],np.where((ax==1)[:,None],C[:,[0,2]],C[:,:2]));me.uv_layers[0].data.foreach_set('uv',(uv*(2.6 if hd else 2.6/BODY)).ravel())
    n=bpy.data.objects.new(o.name,me);bpy.data.objects.remove(o);S.collection.objects.link(n);groups.setdefault('head' if hd else 'body',[]).append(n)
for g,os in groups.items():
    for x in bpy.context.selected_objects: x.select_set(False)
    for o in os: o.select_set(True)
    bpy.context.view_layer.objects.active=os[0];bpy.ops.object.join();j=bpy.context.object;j.name=g;j.data.color_attributes.new('Col','BYTE_COLOR','CORNER') if not j.data.color_attributes else 0
    groups[g]=j;print(g,len(j.data.vertices),len(j.data.polygons))
S.render.engine='CYCLES';S.cycles.samples=26;w=bpy.data.worlds.new('w');S.world=w;w.light_settings.distance=.42
S.render.bake.target='VERTEX_COLORS'
for g,j in groups.items():
    for x in bpy.context.selected_objects: x.select_set(False)
    j.select_set(True);bpy.context.view_layer.objects.active=j;j.data.color_attributes.active_color=j.data.color_attributes[0];bpy.ops.object.bake(type='AO')
import json
three=lambda p:[round(p.x,5),round(p.z,5),round(-p.y,5)]
json.dump(dict(body=BODY,mouth=three(grow(MOUTH)),axis=three(AX),face=three((UP*.9+E1*.45).normalized()),scale=SG*BODY,floor=round(grow(Vector((0,0,-2.0925))).z,4)),open('/home/claude/site/app/pose.json','w'))
bpy.ops.wm.save_as_mainfile(filepath='/tmp/utsuro.blend')
bpy.ops.export_scene.gltf(filepath='/tmp/utsuro.glb',export_format='GLB',export_vertex_color='ACTIVE',export_apply=False,export_yup=True,export_materials='EXPORT')
