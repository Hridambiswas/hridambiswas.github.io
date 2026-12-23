# The rooftop: a small shrine gate that lost its bell, and everything a roof collects.
import bpy,math,random
import numpy as np
src=open('tools/utsuro.py').read();exec(src[:src.index("# ---- the bell")]);i=src.index("def tube(");exec(src[i:src.index("# hanger on the crown")]);i=src.index("def piston(");rn=random.Random(4)
for n in('verm','stone','roofmetal','lamp','tank'): MAT[n]=bpy.data.materials.new(n)
Z=-3.37;V3=Vector
def g(p): return V3((p[0],p[1],p[2]+Z))
def beam(P,w,h,m,bev=.02):                                     # rectangular bar along points
    v=[];f=[]
    for i,p in enumerate(P):
        p=V3(p);t=(V3(P[min(i+1,len(P)-1)])-V3(P[max(i-1,0)])).normalized();s_=t.cross(V3((0,0,1))).normalized();u=s_.cross(t)
        v+=[p+s_*a*w/2+u*b*h/2 for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]
    for i in range(len(P)-1): f+=[(i*4+k,i*4+(k+1)%4,i*4+4+(k+1)%4,i*4+4+k) for k in range(4)]
    f+=[(3,2,1,0),tuple(len(v)-4+k for k in range(4))];o=obj('beam',v,f,m,False);e=o.modifiers.new('b','BEVEL');e.width=bev;e.segments=3;o.modifiers.new('w','WEIGHTED_NORMAL');return o
# gate, behind him. y is depth, so +y is away from the camera
GY=3.3;W=2.75
for k in(1,-1):
    lathe([(.40,0),(.42,.05),(.42,.26),(.38,.32),(.31,.34),(.0,.34)],'stone',Matrix.Translation(g((k*W*1.03,GY,0))),48);n=26;v=[]
    lathe([(.262,.30),(.262,.62),(.255,.64),(.240,.64)],'dark',Matrix.Translation(g((k*W*1.03,GY,0)))@Matrix.Rotation(-k*.018,4,'Y'),48);lathe([(.246-.010*u/n,.3+4.05*u/n) for u in range(n+1)],'verm',Matrix.Translation(g((k*W*1.03,GY,0)))@Matrix.Rotation(-k*.018,4,'Y'),48)
    box(g((k*W*.99,GY,3.52)),(.10,.62,.24),'verm',(0,0,0),.012)
beam([g((x,GY,3.52)) for x in(-3.5,-1.2,1.2,3.5)],.20,.34,'verm')
cur=lambda x:4.42+.028*abs(x)**2.1*.45
beam([g((x,GY,cur(x))) for x in np.linspace(-3.95,3.95,25)],.42,.30,'verm');beam([g((x,GY,cur(x)+.235)) for x in np.linspace(-4.18,4.18,25)],.56,.17,'dark');beam([g((x,GY,cur(x)+.345)) for x in np.linspace(-4.26,4.26,25)],.70,.06,'roofmetal')
box(g((0,GY,3.97)),(.42,.14,.56),'dark',(0,0,0),.02);box(g((0,GY-.08,3.97)),(.31,.03,.45),'trim',(0,0,0),.01)
# the hook where the bell hung, and what is left of its chain
tube([g((.0,GY,3.36)),g((0,GY,3.26)),g((.05,GY,3.17)),g((.0,GY,3.10)),g((-.055,GY,3.16))],.026,'steel',14,40)
for i in range(9):
    p=g((.0+.004*i,GY,3.075-i*.083));tube([p+V3((math.cos(t)*.030*(i%2==0),math.cos(t)*.030*(i%2==1),math.sin(t)*.054)) for t in [q*pi/8 for q in range(16)]],.0115,'steel',10,44,True)
# rope across the gate with paper streamers
P_=[g((x,GY-.30,3.30-.42*(1-(x/2.6)**2))) for x in np.linspace(-2.6,2.6,60)]
for q0 in range(3): tube([p+V3((0,math.cos(i*.62+q0*2.094)*.045,math.sin(i*.62+q0*2.094)*.045)) for i,p in enumerate(P_)],.050,'rope',12,420)
for x in(-1.7,-.62,.62,1.7):
    c=g((x,GY-.33,3.22-.42*(1-(x/2.6)**2)));v=[];f=[]
    for i in range(5):
        x0=-.05 if i%2 else 0
        for u,w_ in((0,0),(1,0),(1,1),(0,1)): v.append(c+V3((x0+u*.10-.03,-.012*(u if i%2 else 1-u)-.004*i,-.105*i-w_*.13-u*.03)))
        f.append(tuple(range(i*4,i*4+4)))
    o=obj('shide',v,f,'paper',False);o.modifiers.new('s','SOLIDIFY').thickness=.002
# stone lanterns
def toro(x,y,s,a):
    M=Matrix.Translation(g((x,y,0)))@Matrix.Rotation(a,4,'Z')@Matrix.Scale(s,4)
    for pr,sg in(([(0,0),(.36,0),(.36,.12),(.30,.17),(.20,.20),(.13,.24),(.12,.62),(.135,.66),(.12,.70),(.12,1.02),(.17,1.07),(.30,1.14),(.31,1.22),(0,1.22)],6),([(.0,1.56),(.20,1.56),(.44,1.58),(.46,1.62),(.30,1.72),(.14,1.82),(.10,1.84),(.0,1.84)],6),([(0,1.83),(.08,1.84),(.10,1.90),(.08,1.96),(.03,2.03),(0,2.05)],24)): lathe(pr,'stone',M,sg)
    for i in range(6): t=i*pi/3;box(M@V3((.185*math.cos(t),.185*math.sin(t),1.39)),(.05*s,.05*s,.36*s),'stone',(0,0,a+t),.006)
    lathe([(0,1.23),(.115,1.23),(.115,1.55),(0,1.55)],'lamp',M,6)
toro(-3.9,1.9,.98,.2);toro(3.95,2.1,.98,.5);toro(-7.4,3.6,.8,.9)
# parapet, rail, drains
BK=5.4
for a,b in(((-11,BK),(11,BK)),((-11,-15),(-11,BK)),((11,-15),(11,BK))): beam([g((a[0],a[1],.20)),g((b[0],b[1],.20))],.34,.44,'stone',.03);beam([g((a[0],a[1],.44)),g((b[0],b[1],.44))],.46,.07,'roofmetal',.012)
for x in np.arange(-10.8,10.9,1.2):
    if abs(x)<3.0: continue
    tube([g((x,BK,.4)),g((x,BK,1.18))],.020,'steel',10,4)
for z in(.80,1.18):
    for k in(1,-1): tube([g((k*3.0,BK,z)),g((k*7,BK,z)),g((k*10.8,BK,z))],.020,'steel',10,8)
# plant: ducts, tanks, pipes, cabinets
def duct(P,w,h):
    beam([g(p) for p in P],w,h,'tank',.015)
    for i in range(len(P)-1):
        a,b=V3(P[i]),V3(P[i+1])
        for t in np.arange(.08,1,.9/max(1,(b-a).length)): beam([g(a.lerp(b,t)),g(a.lerp(b,min(1,t+.03/(b-a).length)))],w+.05,h+.05,'tank',.004)
duct([(5.6,4.4,.62),(10.6,4.4,.62)],.62,.5);duct([(6.2,3.2,.4),(6.2,4.4,.4)],.5,.42)
lathe([(0,.55),(1.02,.55),(1.05,.62),(1.05,.9),(1.07,.92),(1.05,.94),(1.05,1.5),(1.07,1.52),(1.05,1.54),(1.05,2.15),(1.08,2.2),(.55,2.55),(.18,2.62),(.18,2.7),(0,2.7)],'tank',Matrix.Translation(g((8.6,1.9,0))),64)
for a in range(4): t=a*pi/2+.78;tube([g((8.6+.8*math.cos(t),1.9+.8*math.sin(t),0)),g((8.6+.8*math.cos(t),1.9+.8*math.sin(t),.6))],.05,'steel',10,3)
for j in range(12): tube([g((7.42,1.68,.4+j*.18)),g((7.42,2.12,.4+j*.18))],.014,'steel',8,3)
for y in(1.68,2.12): tube([g((7.42,y,0)),g((7.42,y,2.65))],.018,'steel',8,4)
for i in range(6): y0=2.6+i*.13;tube([g((-10.6,y0,.10+.0*i)),g((-8.6,y0,.10)),g((-8.45+.02*i,y0+.1,.12)),g((-8.4+.02*i,4.9-i*.07,.12)),g((-8.4,5.1,.35)),g((-8.4+.1*i,5.12,1.6+.12*i))],.035+.012*(i%3),'dark' if i%2 else 'steel',12,60)
for x,y,sx,sz in((-9.6,1.2,.9,1.5),(-10.2,-.4,.7,1.1),(9.9,-.8,.8,1.6)): box(g((x,y,sz/2+.08)),(sx,.55,sz),'tank',(0,0,rn.uniform(-.05,.05)),.02);box(g((x,y,.04)),(sx+.1,.65,.08),'stone');[box(g((x,y-.285,.35+.07*j)),(sx*.7,.012,.03),'dark',(.5,0,0),.003) for j in range(int((sz-.5)/.07*.45))]
# antennas and sagging cables
for x,y,h in((9.2,4.9,6.2),(-9.8,4.7,5.0),(4.9,4.95,3.8)):
    tube([g((x,y,0)),g((x,y,h))],.032,'steel',10,6)
    for j in range(7): z=h-.15-j*.17;tube([g((x-.42+.03*j,y,z)),g((x+.42-.03*j,y,z))],.008,'steel',6,3)
for i in range(7):
    a=V3((-9.8,4.7,4.6-.25*i));b=V3((-W*1.03,GY,4.1-.2*i)) if i<3 else V3((9.2,4.9,5.4-.3*i));sg=rn.uniform(.3,1.0);tube([g(a.lerp(b,t)-V3((0,0,sg*4*t*(1-t)))) for t in np.linspace(0,1,9)],.009+.004*(i%2),'rubber',6,60)
# clutter
for i in range(26): x=rn.uniform(-10,10);y=rn.uniform(2.6,5.0);
exec(src[src.index("dg=bpy.context.evaluated_depsgraph_get()\nfor o in [o for o in S.collection.objects if o.type=='MESH']:"):src.index("    n=bpy.data.objects.new(o.name,me);bpy.data.objects.remove(o)")].split("    hd=")[0]) if False else None
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();new=[]
for o in [o for o in S.collection.objects if o.type=='MESH']:
    me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));me.transform(o.matrix_world)
    if not me.uv_layers: me.uv_layers.new(name='UVMap')
    me.uv_layers[0].name='UVMap';co=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3);li=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',li);nr=np.empty(len(me.polygons)*3,np.float32);me.polygons.foreach_get('normal',nr);nr=np.abs(nr.reshape(-1,3));lt=np.empty(len(me.polygons),np.int32);me.polygons.foreach_get('loop_total',lt);ax=np.repeat(nr.argmax(1),lt);C=co[li]
    uv=np.where((ax==0)[:,None],C[:,1:3],np.where((ax==1)[:,None],C[:,[0,2]],C[:,:2]));me.uv_layers[0].data.foreach_set('uv',(uv*.37).ravel().astype(np.float32));n=bpy.data.objects.new(o.name,me);bpy.data.objects.remove(o);S.collection.objects.link(n);new.append(n)
bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,Z));gr=bpy.context.object                    # only here to catch occlusion
for x in bpy.context.selected_objects: x.select_set(False)
for o in new: o.select_set(True)
bpy.context.view_layer.objects.active=new[0];bpy.ops.object.join();j=bpy.context.object;j.name='roof';j.data.color_attributes.new('Col','BYTE_COLOR','CORNER') if not j.data.color_attributes else 0;j.data.color_attributes.active_color=j.data.color_attributes[0]
S.render.engine='CYCLES';S.cycles.samples=32;w=bpy.data.worlds.new('w');S.world=w;w.light_settings.distance=1.2;S.render.bake.target='VERTEX_COLORS';bpy.ops.object.bake(type='AO');bpy.data.objects.remove(gr);print('roof',len(j.data.polygons))
for x in bpy.context.selected_objects: x.select_set(False)
j.select_set(True);bpy.ops.export_scene.gltf(filepath='/tmp/roof.glb',export_format='GLB',use_selection=True,export_vertex_color='ACTIVE',export_yup=True)
