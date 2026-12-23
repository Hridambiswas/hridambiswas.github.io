# The same body as utsuro.py, part for part, with a skeleton inside it. The head is left alone.
import re,sys,json
src=open('tools/utsuro.py').read();pre,fin=src.split('# ---- finish: tilt')
def sub(a,b,n=1):
    global pre
    assert pre.count(a)>=1,a[:70]
    pre=pre.replace(a,b,n)
sub("def obj(n,v,f,m,smooth=True):","TAG=['head'];FJ={}\ndef tg(s): TAG[0]=s\ndef obj(n,v,f,m,smooth=True):")
sub("S.collection.objects.link(o)\n    if smooth: me.shade_smooth()","S.collection.objects.link(o);o['t']=TAG[0]\n    if smooth: me.shade_smooth()")
sub("o=bpy.context.object;o.scale=s;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(MAT[m])","o=bpy.context.object;o['t']=TAG[0];o.scale=s;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(MAT[m])")
sub("# ---- neck, spine and cables\n","tg('neck')\n");sub("# ---- chest\n","tg('chest')\n")
sub("    c=Vector((k*.292,.012,-.325))\n","    tg('chest');c=Vector((k*.292,.012,-.325));sd='L' if k>0 else 'R'\n")
sub("    e=EL[k].copy();lathe(","    tg('uarm'+sd);e=EL[k].copy();lathe(");sub("    tube([c+Vector((k*.02,-.055,.05))","    tg('acab'+sd);tube([c+Vector((k*.02,-.055,.05))")
sub("# lacquered shoulder guard","tg('sode')\n#");sub("# ---- robe: real cloth","tg('robe')\n#");sub("# ---- waist, legs, arms, hands\n","tg('waist')\n")
sub("lathe([(.02,-.06),(.100,-.055)","tg('hips');lathe([(.02,-.06),(.100,-.055)")
sub("joint(h,.058,.050);limb(h,kn,.046);joint(kn,.052,.050);limb(kn,an,.038);joint(an,.034,.040)","sd='L' if k>0 else 'R';tg('thigh'+sd);joint(h,.058,.050);limb(h,kn,.046);joint(kn,.052,.050);tg('shin'+sd);limb(kn,an,.038);joint(an,.034,.040)")
sub("    b4=set(bpy.data.objects);fx,fy=","    tg('foot'+sd);b4=set(bpy.data.objects);fx,fy=")
sub("    def finger(base,dr,ls,r,cu):\n        p=base;","    cnt=[0]\n    def finger(base,dr,ls,r,cu):\n        fi=cnt[0];cnt[0]+=1;p=base;")
sub("            q0=(Matrix.Rotation(cu*","            tg(f'fR{fi}{i}');FJ[f'fR{fi}{i}']=(p.copy(),axis.copy());q0=(Matrix.Rotation(cu*")
sub("el,wr=EL[k],WR[k];joint(el,.044,.046);limb(el,wr,.036);joint(wr,.026,.030);d=(wr-el).normalized();lathe(","sd='L' if k>0 else 'R';el,wr=EL[k],WR[k];tg('uarm'+sd);joint(el,.044,.046);tg('farm'+sd);limb(el,wr,.036);joint(wr,.026,.030);d=(wr-el).normalized();lathe(")
sub("hand(WR[-1]+(WR[-1]","tg('handR');hand(WR[-1]+(WR[-1]");sub("# left hand, closed","tg('handL')\n#")
sub("    for i in range(3): bone(P_[i],P_[i+1]","    for i in range(3): tg(f'fL{j}{i}');FJ[f'fL{j}{i}']=(P_[i].copy(),AX.copy());bone(P_[i],P_[i+1]")
sub("    for i in(1,2): knuckle(P_[i],.0092","    for i in(1,2): tg(f'fL{j}{i}');knuckle(P_[i],.0092");sub("    knuckle(P_[0],.0105,AX,'trim')","    tg('handL');knuckle(P_[0],.0105,AX,'trim')")
sub("for i in range(3): bone(TH[i]","for i in range(3): tg(f'fL4{i}');FJ[f'fL4{i}']=(TH[i].copy(),AX.copy());bone(TH[i]");sub("for i in(0,1,2): knuckle(TH[i]","for i in(0,1,2): tg(f'fL4{i}');knuckle(TH[i]")
sub("# forearm guard","tg('farmL')\n#");sub("# rope of a shrine","tg('hips')\n#");sub("for a,l in((-.62,5)","tg('drape')\nfor a,l in((-.62,5)")
sub("# skirt: pinned","tg('skirt')\n#");sub("# frayed threads","tg('fray')\n#")
# weights painted on the plain cloth, so the smoothing below carries them along
sub("robe.data=me2","robe.data=me2;paint_robe(robe)");sub("sk.data=me3","sk.data=me3;paint_skirt(sk,[(i*2*pi/NA,j/NB) for i,j in ip])")
NC,NS=10,3
helpers='''
NC,NS=%d,%d
W_={}
def put(o,W):
    o.vertex_groups.clear();gs={}
    for i,w in enumerate(W):
        s=sum(w.values())
        for b,x in w.items():
            if x/s>.004: gs.setdefault(b,[]).append((i,x/s))
    for b in BN: o.vertex_groups.new(name=b)
    for b,l in gs.items():
        g=o.vertex_groups[b]
        for i,x in l: g.add((i,),x,'REPLACE')
def dseg(p,a,b): d=b-a;t=min(1,max(0,(p-a).dot(d)/d.dot(d)));return (p-a-d*t).length,t
CJ={}
def paint_robe(o):
    a,b,c=SH[-1],EL[-1],WR[-1];W=[];low=[]
    for x in o.data.vertices:
        p=x.co;d1,t1=dseg(p,a,b);d2,t2=dseg(p,b,c);arm=(1-ss(.08,.19,min(d1,d2)))*ss(-.17,-.31,p.x) if p.x<-.17 else 0
        s=(p-b).dot((c-a).normalized());fa=ss(-.06,.07,s);u=max(0,min(1,(-.50-p.z)/.55));hang=(1-arm)*ss(0,.35,u);w={'chest':(1-arm)-hang}
        if arm: w['uarmR']=arm*(1-fa)*(.35+.65*ss(.05,.5,t1));w['chest']+=arm*(1-fa)*(1-(.35+.65*ss(.05,.5,t1)));w['farmR']=arm*fa
        if hang: k=min(1.999,u*2);i=int(k);f=k-i;w[f'cape{i}']=hang*(1-f);w[f'cape{i+1}']=w.get(f'cape{i+1}',0)+hang*f;low.append((u,p.copy()))
        W.append({k:v for k,v in w.items() if v>0})
    for i in range(3):
        q=[p for u,p in low if abs(u-i/2)<.2] or [Vector((-.2,.05,-.5-.27*i))];CJ[f'cape{i}']=sum(q,Vector())/len(q)
    CJ['cape0'].z=-.52;put(o,W)
def skw(a,u):
    k=(a/(2*pi)*NC)%%NC;i=int(k);f=k-i;f=f*f*(3-2*f);v=u*NS-.35;w={}
    if v<=0: r=[('hips',1)]
    else:
        v=min(v,NS-.001);j=int(v);g=v-j;r=[(j-1,1-g),(j,g)]
    for c,x in((i%%NC,1-f),((i+1)%%NC,f)):
        for b,y in r:
            n='hips' if b=='hips' or b<0 else f'sk{c}_{min(b,NS-1)}';w[n]=w.get(n,0)+x*y
    return w
def paint_skirt(o,au):
    vs=o.data.vertices;put(o,[skw(a,u) for a,u in au])
    for c in range(NC):
        for j in range(NS+1):
            a0=c*2*pi/NC;u0=(j+.35)/NS if j else .05;q=[vs[i].co.copy() for i,(a,u) in enumerate(au) if abs((a-a0+pi)%%(2*pi)-pi)<.22 and abs(u-min(u0,.92))<.06]
            CJ[f'sk{c}_{j}']=sum(q,Vector())/len(q) if len(q)>3 else None
BN=['hips','spine','chest','neck','head','sode']+[b+s for s in 'LR' for b in('uarm','farm','hand','thigh','shin','foot')]+[f'f{s}{i}{j}' for s in 'LR' for i in range(5) for j in range(3)]+['cape0','cape1','cape2']+[f'sk{c}_{j}' for c in range(NC) for j in range(NS)]
'''%(NC,NS)
i=pre.index("# ---- neck") if "# ---- neck" in pre else pre.index("tg('neck')");pre=pre[:i]+helpers+pre[i:]
import os
if os.environ.get('FAST'): pre=pre.replace('range(1,81)','range(1,3)').replace('range(1,63)','range(1,3)')
exec(pre)
from mathutils import kdtree
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
BODY=1.70;C0=Vector((0,.02,-.268));C=np.array(C0)
def grow(p): return Vector(((p.x-C0.x)*BODY+C0.x,(p.y-C0.y)*BODY+C0.y,(p.z-C0.z)*BODY+C0.z))
sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
kd=None;cw=[]
piv=Matrix.Translation((0,0,.05))@Matrix.Rotation(math.radians(9),4,'X')@Matrix.Rotation(math.radians(-7),4,'Y')@Matrix.Rotation(math.radians(6),4,'Z')@Matrix.Translation((0,0,-.05))
for o in HEAD: o.matrix_world=piv@o.matrix_world
bpy.context.view_layer.update()
pts=[]
for o in(robe,sk):
    for x in o.data.vertices: pts.append(x.co.copy());cw.append({o.vertex_groups[g.group].name:g.weight for g in x.groups})
kd=kdtree.KDTree(len(pts));[kd.insert(p,i) for i,p in enumerate(pts)];kd.balance()
def setw(n,names,W):                                           # W: (verts, len(names))
    for b in BN: n.vertex_groups.new(name=b)
    for k,b in enumerate(names):
        w=W[:,k];g=n.vertex_groups[b];r=np.round(w,2)
        for lv in np.unique(r):
            if lv>0: g.add(np.nonzero(r==lv)[0].tolist(),float(lv),'REPLACE')
new=[];heads=[]
for o in [o for o in S.collection.objects if o.type=='MESH']:
    hd=o in HEAD;t=o.get('t','chest');cl=o is robe or o is sk;me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg);me.transform(o.matrix_world);N=len(me.vertices);co=np.empty(N*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3);r=co.copy()
    if not hd:
        if o in NECK: q=np.clip((-.07-co[:,2])/.185,0,1);kk=1+(BODY-1)*q*q*(3-2*q);co[:,0]*=kk;co[:,1]=(co[:,1]-C0.y)*kk+C0.y
        else: co=(co-C)*BODY+C
        me.vertices.foreach_set('co',co.astype(np.float32).ravel());me.update()
    if 'UVMap' not in me.uv_layers: me.uv_layers.new(name='UVMap')
    if me.uv_layers[0].name!='UVMap': me.uv_layers[0].name='UVMap'
    if not cl:
        li=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',li);nr=np.empty(len(me.polygons)*3,np.float32);me.polygons.foreach_get('normal',nr);nr=np.abs(nr.reshape(-1,3));lt=np.empty(len(me.polygons),np.int32);me.polygons.foreach_get('loop_total',lt);ax=np.repeat(nr.argmax(1),lt);Q=co[li];uv=np.where((ax==0)[:,None],Q[:,1:3],np.where((ax==1)[:,None],Q[:,[0,2]],Q[:,:2]));me.uv_layers[0].data.foreach_set('uv',(uv*(2.6 if hd else 2.6/BODY)).astype(np.float32).ravel())
    n=bpy.data.objects.new(o.name,me);S.collection.objects.link(n)
    if hd: heads.append(n)
    else:
        new.append(n);z=r[:,2]
        if cl:
            for b in BN: n.vertex_groups.new(name=b)
        elif t=='neck': cab=N>1000;zz=z if cab else np.full(N,z.mean());h=sst(-.17,.03,zz);setw(n,['chest','head'],np.c_[1-h,h])
        elif t=='waist': h=sst(-.86,-.62,z if N>300 and np.ptp(z)>.08 else np.full(N,z.mean()));m=1-np.abs(2*h-1);setw(n,['hips','spine','chest'],np.c_[(1-h)*(h<.5)*(1-m)+0,m,h*(h>=.5)*(1-m)] if 0 else np.c_[np.clip(1-2*h,0,1),m,np.clip(2*h-1,0,1)])
        elif t.startswith('acab'): h=sst(-.29,-.42,z);setw(n,['chest','uarm'+t[-1]],np.c_[1-h,h])
        elif t in('drape','fray'):
            idx=[kd.find(Vector(p))[1] for p in r] if t=='fray' else None
            if t=='drape':
                W=[skw(math.atan2(p[0]/.172,-(p[1]-.022)/.142)%(2*pi),max(0,min(1,(-.815-p[2])/1.02))) for p in r]
            else: W=[cw[i] for i in idx]
            put(n,W)
        else: setw(n,[t],np.ones((N,1)))
    bpy.data.objects.remove(o)
def join(os,nm):
    for x in bpy.context.selected_objects: x.select_set(False)
    for o in os: o.select_set(True)
    bpy.context.view_layer.objects.active=os[0];bpy.ops.object.join();j=bpy.context.object;j.name=nm;return j
for p in list(prox):
    try: bpy.data.objects.remove(p)
    except Exception: pass
j=join(new,'body');h=join(heads,'headocc');print('body',len(j.data.vertices))
if not j.data.color_attributes: j.data.color_attributes.new('Col','BYTE_COLOR','CORNER')
S.render.engine='CYCLES';S.cycles.samples=1 if os.environ.get('FAST') else 26;w=bpy.data.worlds.new('w');S.world=w;w.light_settings.distance=.42;S.render.bake.target='VERTEX_COLORS'
for x in bpy.context.selected_objects: x.select_set(False)
j.select_set(True);bpy.context.view_layer.objects.active=j;j.data.color_attributes.active_color=j.data.color_attributes[0];bpy.ops.object.bake(type='AO')
J={'hips':Vector((0,.02,-.90)),'spine':Vector((0,.045,-.74)),'chest':Vector((0,.04,-.60)),'neck':Vector((0,.03,-.25)),'head':Vector((0,.03,0)),'sode':SH[1]}
for k,s in((1,'L'),(-1,'R')): J.update({'uarm'+s:SH[k],'farm'+s:EL[k],'hand'+s:WR[k],'thigh'+s:HP[k],'shin'+s:KN[k],'foot'+s:AN[k]})
for k,(p,a) in FJ.items(): J[k]=p
for i in range(3): J[f'cape{i}']=CJ[f'cape{i}']
tips={}
for c in range(NC):
    a=c*2*pi/NC
    for q in range(NS+1):
        p=CJ.get(f'sk{c}_{q}')
        if p is None: u=(q+.35)/NS if q else .05;R=1.03+1.0*u;p=wst(a,R,-.815-1.02*min(u,.92));p.z=-.815-1.02*min(u,.92)
        (J if q<NS else tips)[f'sk{c}_{q}']=p
three=lambda p:[round(p.x,5),round(p.z,5),round(-p.y,5)]
d=lambda v:three(Vector(v).normalized())
json.dump(dict(bones=BN,joints={k:three(grow(J[k])) if k!='head' else three(J[k]) for k in BN},tips={k:three(grow(p)) for k,p in tips.items()},axes={k:d(a) for k,(p,a) in FJ.items()},toe={s:three(grow(AN[k]+Matrix.Rotation(YAW[k],3,'Z')@Vector((0,-.15,-.15)))) for k,s in((1,'L'),(-1,'R'))},yaw={'L':YAW[1],'R':YAW[-1]},grip=three(grow(MOUTH+AX*.075)),gripAxis=d(AX),palmR=three(grow(WR[-1]+(WR[-1]-EL[-1]).normalized()*.10)),chain=[NC,NS]),open('app/rig.json','w'))
arm=bpy.data.armatures.new('rig');ao=bpy.data.objects.new('rig',arm);S.collection.objects.link(ao);bpy.context.view_layer.objects.active=ao;bpy.ops.object.mode_set(mode='EDIT')
for b in BN: e=arm.edit_bones.new(b);p=grow(J[b]);e.head=p;e.tail=p+Vector((0,0,.05))
bpy.ops.object.mode_set(mode='OBJECT');m=j.modifiers.new('a','ARMATURE');m.object=ao;j.parent=ao
bpy.data.objects.remove(h);bpy.ops.wm.save_as_mainfile(filepath='/tmp/rig.blend')
bpy.ops.export_scene.gltf(filepath='/tmp/body.glb',export_format='GLB',export_vertex_color='ACTIVE',export_apply=False,export_yup=True,export_materials='EXPORT',export_animations=False,export_skins=True);print('RIGDONE')
