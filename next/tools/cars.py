# Three cars for a wet city: a wedge coupe, a boxy cab and a delivery van. Modelled here, no outside files.
import bpy,math,bmesh
from mathutils import Vector,Matrix
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;pi=math.pi
MAT={n:bpy.data.materials.new(n) for n in('paint','glass','black','rim','head','tail','neon','sign')}
def mesh(n,v,f,mats,mi=None,bev=0,seg=2,ang=.35):
    me=bpy.data.meshes.new(n);me.from_pydata(v,[],f)
    for m in mats: me.materials.append(MAT[m])
    if mi: me.polygons.foreach_set('material_index',mi)
    o=bpy.data.objects.new(n,me);S.collection.objects.link(o);me.shade_smooth()
    if bev: e=o.modifiers.new('b','BEVEL');e.width=bev;e.segments=seg;e.limit_method='ANGLE';e.angle_limit=ang;o.modifiers.new('w','WEIGHTED_NORMAL').keep_sharp=True
    return o
def box(c,s,m,rot=(0,0,0),bev=.012):                              # x across, y along (front is -y), z up
    v=[(Matrix.Translation(c)@Matrix.Rotation(rot[2],4,'Z')@Matrix.Rotation(rot[1],4,'Y')@Matrix.Rotation(rot[0],4,'X'))@Vector((a*s[0]/2,b*s[1]/2,d*s[2]/2)) for a in(-1,1) for b in(-1,1) for d in(-1,1)]
    return mesh('box',v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],[m],bev=bev)
def lathe(pr,M,m,seg=40):
    v=[];f=[]
    for r,h in pr: v+=[M@Vector((h,r*math.cos(k*2*pi/seg),r*math.sin(k*2*pi/seg))) for k in range(seg)]
    for i in range(len(pr)-1):
        for k in range(seg): a,b=i*seg+k,i*seg+(k+1)%seg;f.append((a,b,b+seg,a+seg))
    o=mesh('l',v,f,[m],bev=.006,ang=.6);return o
# a shell from cross sections: each row is (y, half widths and heights of: floor, sill, crease, belt, roof edge, roof middle)
def shell(rows,arches,r,glass):
    v=[];n=6
    for y,p in rows:
        for x,z in p: v.append((x,y,z))
        for x,z in p[::-1][1:] if p[-1][0]<1e-4 else p[::-1]: v.append((-x,y,z))
    k=len(v)//len(rows);f=[];mi=[]
    for i in range(len(rows)-1):
        for j in range(k): f.append((i*k+j,i*k+(j+1)%k,i*k+k+(j+1)%k,i*k+k+j));s=min(j,k-2-j) if j<k-1 else -1;mi.append(1 if glass(i,s) else 2 if s==0 or s==-1 else 0)
    f+=[tuple(range(k))[::-1],tuple(range((len(rows)-1)*k,len(rows)*k))];mi+=[0,0]
    o=mesh('shell',v,f,['paint','glass','black'],mi);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    # inset the glass so it sits in a frame
    g=[x for x in bm.faces if x.material_index==1];r_=bmesh.ops.inset_individual(bm,faces=g,thickness=.035,depth=-.022,use_even_offset=True)
    for x in r_['faces']: x.material_index=2
    bm.to_mesh(o.data);bm.free();o.data.shade_smooth()
    for y,sx in[(y,k) for y in arches for k in(1,-1)]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=r*1.13,depth=1.0,location=(sx*1.28,y,r),rotation=(0,pi/2,0));c=bpy.context.object;c.data.materials.append(MAT['black']);b=o.modifiers.new('c','BOOLEAN');b.object=c;b.operation='DIFFERENCE';b.solver='EXACT';b.material_mode='TRANSFER';CUT.append(c)
    e=o.modifiers.new('b','BEVEL');e.width=.030;e.segments=3;e.limit_method='ANGLE';e.angle_limit=.20;w=o.modifiers.new('w','WEIGHTED_NORMAL');return o
CUT=[]
def wheels(ys,x,r,w=.27,cover=False):
    for y in ys:
        for k in(1,-1):
            M=Matrix.Translation((k*(x-w/2),y,r))@Matrix.Rotation(0 if k>0 else pi,4,'Z')
            lathe([(r*.60,-w/2),(r*.93,-w/2),(r,-w/2+.04),(r,w/2-.04),(r*.95,w/2),(r*.72,w/2+.004),(r*.70,w/2-.03)],M,'black',48)
            if cover: lathe([(r*.70,w/2-.02),(r*.62,w/2+.012),(r*.15,w/2+.022),(0,w/2+.022)],M,'rim',48)
            else:
                lathe([(r*.71,w/2-.02),(r*.66,w/2),(r*.60,w/2),(r*.58,w/2-.07),(r*.0,w/2-.09)],M,'rim',48);lathe([(r*.17,w/2-.09),(r*.17,w/2-.01),(r*.10,w/2),(0,w/2)],M,'rim',20)
                for j in range(7):
                    a=j*2*pi/7;c=M@Vector((w/2-.025,r*.37*math.cos(a),r*.37*math.sin(a)));o=box((0,0,0),(.035,r*.46,.055),'rim',bev=.008);o.data.transform(M@Matrix.Rotation(a,4,'X')@Matrix.Translation((w/2-.028,r*.36,0)))
            lathe([(r*.655,w/2-.006),(r*.655,w/2+.002),(r*.625,w/2+.002),(r*.625,w/2-.006)],M,'neon',48)
def sect(f,sill,cr,belt,re,rm): return [f,sill,cr,belt,re,rm]
def coupe():
    R=[]
    for y,w,zf,zc,zb,wb,zr,wr in((-2.72,.86,.34,.42,.50,.80,.52,.60),(-2.50,1.05,.20,.50,.66,.96,.68,.74),(-1.75,1.15,.17,.60,.88,1.04,.86,.80),(-1.02,1.15,.17,.61,.92,1.03,.93,.82),(-.05,1.15,.17,.62,.90,1.03,1.38,.72),(.62,1.15,.17,.63,.93,1.03,1.42,.71),(1.62,1.18,.18,.66,.99,1.06,1.10,.82),(2.35,1.17,.24,.66,1.00,1.04,1.04,.86),(2.62,1.08,.40,.64,.94,.98,.97,.84)):
        R.append((y,[(w*.90,zf),(w*.99,zf+.10),(w,zc),(wb,zb),(wr,zr),(0,zr+.02)]))
    shell(R,(-1.66,1.66),.40,lambda i,s: (s==3 and i in(3,4,5)) or (s==4 and i==3) or (s==4 and i==5));wheels((-1.66,1.66),1.15,.40)
    box((0,-2.66,.485),(1.50,.05,.030),'head',(-.35,0,0),.006);[box((k*.74,-2.52,.545),(.30,.10,.05),'head',(-.3,0,k*.35),.008) for k in(1,-1)];box((0,2.655,.80),(1.80,.03,.045),'tail',(0,0,0),.006);[box((k*.80,2.63,.70),(.30,.05,.04),'tail',(0,0,0),.006) for k in(1,-1)]
    box((0,2.40,1.17),(1.86,.34,.035),'paint',(-.10,0,0),.012);[box((k*.70,2.40,1.09),(.04,.22,.14),'black') for k in(1,-1)];box((0,-2.62,.27),(1.70,.20,.03),'black');box((0,2.60,.34),(1.5,.12,.16),'black')
    for j in range(5): box((0,1.86+j*.11,1.105-j*.008),(1.10,.055,.022),'black',(.35,0,0),.004)
    for k in(1,-1): box((k*1.155,.0,.215),(.05,2.35,.08),'black',(0,0,0),.012);box((k*1.17,.0,.170),(.02,2.25,.018),'neon',(0,0,0),.003);box((k*1.12,-.66,.98),(.20,.13,.08),'black',(0,0,k*.2));box((k*1.150,.40,.60),(.012,.012,.62),'black',(0,0,0),0);box((k*1.150,-.80,.55),(.012,.012,.55),'black',(0,0,0),0);box((k*.62,-1.35,.845),(.26,.55,.02),'black',(-.08,0,0),.004)
def cab():
    R=[]
    for y,w,zf,zc,zb,wb,zr,wr in((-2.70,1.00,.34,.62,.88,.94,.92,.84),(-2.60,1.06,.24,.64,.94,.98,.98,.86),(-1.30,1.10,.22,.68,1.02,1.01,1.07,.86),(-.60,1.10,.22,.68,1.05,1.01,1.72,.80),(.65,1.10,.22,.68,1.06,1.01,1.76,.80),(1.62,1.10,.22,.68,1.06,1.01,1.66,.79),(2.02,1.10,.23,.68,1.05,1.00,1.13,.85),(2.62,1.08,.26,.66,1.02,.98,1.06,.85),(2.72,1.03,.34,.64,.96,.95,.99,.84)):
        R.append((y,[(w*.92,zf),(w*.99,zf+.10),(w,zc),(wb,zb),(wr,zr),(0,zr+.025)]))
    shell(R,(-1.72,1.68),.41,lambda i,s:(s==3 and i in(2,3,4,5)) or (s==4 and i in(2,5)));wheels((-1.72,1.68),1.11,.41,cover=True)
    for k in(1,-1):
        for j in range(2): box((k*(.62+.20*j),-2.68,.76),(.15,.06,.12),'head',(0,0,0),.012)
        box((k*.78,2.72,.78),(.34,.04,.09),'tail',(0,0,0),.01);box((k*1.115,.0,.46),(.03,3.0,.05),'black');box((k*1.12,-.82,1.13),(.22,.12,.12),'black');[box((k*1.108,y,.70),(.012,.012,.80),'black',(0,0,0),0) for y in(-1.02,.52,1.45)];[box((k*1.115,y,.90),(.03,.20,.035),'rim') for y in(.30,1.25)]
    box((0,-2.70,.74),(.80,.05,.20),'black');[box((0,-2.73,.68+.05*j),(.78,.02,.012),'rim',(0,0,0),.002) for j in range(4)];box((0,-2.74,.40),(2.0,.10,.16),'black');box((0,2.76,.42),(2.0,.10,.16),'black');box((0,-.25,1.90),(.74,.26,.20),'sign',(0,0,0),.03);box((0,-.25,1.795),(.86,.34,.03),'black')
def van():
    R=[]
    for y,w,zf,zc,zb,wb,zr,wr in((-3.05,1.08,.36,.72,1.02,1.03,1.06,.95),(-2.95,1.14,.26,.74,1.14,1.09,1.20,.98),(-2.15,1.18,.24,.78,1.30,1.12,2.36,.94),(-1.05,1.18,.24,.78,1.30,1.12,2.46,.95),(-.95,1.18,.24,.78,1.30,1.12,2.46,.95)):
        R.append((y,[(w*.93,zf),(w*.99,zf+.12),(w,zc),(wb,zb),(wr,zr),(0,zr+.02)]))
    shell(R,(-2.05,),.45,lambda i,s:(s==3 and i in(1,2)) or (s==4 and i==1));box((0,1.10,1.78),(2.44,4.10,2.30),'paint',(0,0,0),.05);box((0,1.05,.52),(1.9,4.1,.22),'black');wheels((-2.05,1.95),1.18,.45,cover=True)
    for k in(1,-1):
        box((k*.82,-3.04,.90),(.34,.06,.10),'head',(0,0,0),.012);box((k*1.02,3.16,.95),(.12,.04,.42),'tail',(0,0,0),.01);box((k*1.235,1.1,.68),(.02,3.9,.03),'neon',(0,0,0),.004);[box((k*1.225,-.55+j*.55,1.80),(.012,.03,2.1),'black',(0,0,0),.003) for j in range(7)];box((k*1.30,-2.30,1.55),(.10,.16,.34),'black');box((k*1.0,1.95,.95),(.5,1.2,.05),'black')
    box((0,-3.07,.66),(1.3,.05,.20),'black');box((0,-3.02,2.52),(0,0,0),'black') if 0 else None;box((0,-1.55,2.62),(1.7,.5,.20),'sign',(0,0,0),.03);box((0,3.16,1.8),(.02,.03,2.1),'black',(0,0,0),.003);[box((x,-.92,2.60+.0),(.20,.08,.10),'head') for x in(-.8,.8)]
for fn in(coupe,cab,van):
    b4=set(bpy.data.objects);fn();dg=bpy.context.evaluated_depsgraph_get();new=[]
    for o in[o for o in bpy.data.objects if o not in b4 and o not in CUT]:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));me.transform(o.matrix_world);n=bpy.data.objects.new('p',me);S.collection.objects.link(n);new.append((o,n))
    for o,n in new: bpy.data.objects.remove(o)
    for x in bpy.context.selected_objects: x.select_set(False)
    for o,n in new: n.select_set(True)
    bpy.context.view_layer.objects.active=new[0][1];bpy.ops.object.join();j=bpy.context.object;j.name=fn.__name__
    bm=bmesh.new();bm.from_mesh(j.data);bmesh.ops.triangulate(bm,faces=bm.faces);bm.to_mesh(j.data);bm.free();print(j.name,len(j.data.polygons),j.dimensions)
for c in CUT: bpy.data.objects.remove(c)
for j in S.collection.objects:
    j.data.color_attributes.new('Col','BYTE_COLOR','CORNER');j.data.color_attributes.active_color=j.data.color_attributes[0]
S.render.engine='CYCLES';S.cycles.samples=24;w=bpy.data.worlds.new('w');S.world=w;w.light_settings.distance=.7;S.render.bake.target='VERTEX_COLORS'
objs=list(S.collection.objects)
for i,j in enumerate(objs):
    for x in objs: x.hide_render=x is not j
    bpy.ops.mesh.primitive_plane_add(size=20,location=(0,0,0));g=bpy.context.object
    for x in bpy.context.selected_objects: x.select_set(False)
    j.select_set(True);bpy.context.view_layer.objects.active=j;bpy.ops.object.bake(type='AO');bpy.data.objects.remove(g)
for x in objs: x.hide_render=False;x.select_set(True)
bpy.ops.export_scene.gltf(filepath='/tmp/cars.glb',export_format='GLB',use_selection=True,export_vertex_color='ACTIVE',export_yup=True)
# a quick look
import sys
if len(sys.argv)>1:
    col=dict(paint=(.25,.02,.03,1),glass=(.02,.03,.04,1),black=(.015,.015,.018,1),rim=(.5,.5,.52,1),head=(1,1,1,1),tail=(1,.02,.02,1),neon=(.1,.9,1,1),sign=(1,.7,.2,1))
    for n,m in MAT.items():
        m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=col[n];b.inputs['Roughness'].default_value=.18 if n in('paint','glass') else .4;b.inputs['Metallic'].default_value=.6 if n in('paint','rim') else 0
        if n in('head','tail','neon','sign'): b.inputs['Emission Color'].default_value=col[n];b.inputs['Emission Strength'].default_value=4
    for i,j in enumerate(objs): j.location.x=(i-1)*3.6
    w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.10,.13,.18,1);l=bpy.data.lights.new('a','AREA');l.energy=900;l.size=6;lo=bpy.data.objects.new('a',l);lo.location=(-3,-6,7);S.collection.objects.link(lo);lo.rotation_euler=(.75,0,-.4)
    c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);S.collection.objects.link(co);S.camera=co;S.render.resolution_x=1200;S.render.resolution_y=460;S.cycles.samples=20;S.cycles.use_denoising=False
    for n,(p,t) in enumerate((((-7,-9,3.2),(0,-.3,.7)),((7.5,9,3.6),(0,.3,.7)))): co.location=p;co.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();S.render.filepath=f'/tmp/car{n}.png';bpy.ops.render.render(write_still=True)
