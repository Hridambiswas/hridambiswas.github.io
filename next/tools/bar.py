# Original aged-bronze frame for the loading bar. Rendered with Cycles.
import bpy,math
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
def mat():
    m=bpy.data.materials.new('b');m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;p=n['Principled BSDF'];p.inputs['Metallic'].default_value=1
    t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=9;t.inputs['Detail'].default_value=9;r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.36;r.color_ramp.elements[1].position=.66
    r.color_ramp.elements[0].color=(.055,.034,.018,1);r.color_ramp.elements[1].color=(.17,.105,.05,1);g=n.new('ShaderNodeNewGeometry');e=n.new('ShaderNodeValToRGB');e.color_ramp.elements[0].position=.49;e.color_ramp.elements[1].position=.56
    mx=n.new('ShaderNodeMixRGB');mx.inputs[2].default_value=(.62,.43,.22,1);l.new(g.outputs['Pointiness'],e.inputs[0]);l.new(e.outputs[0],mx.inputs[0]);l.new(t.outputs[0],r.inputs[0]);l.new(r.outputs[0],mx.inputs[1]);l.new(mx.outputs[0],p.inputs['Base Color'])
    q=n.new('ShaderNodeMapRange');q.inputs[3].default_value=.24;q.inputs[4].default_value=.62;l.new(t.outputs[0],q.inputs[0]);l.new(q.outputs[0],p.inputs['Roughness'])
    b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.22;b.inputs['Distance'].default_value=.02;l.new(t.outputs[0],b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal']);return m
M=mat()
def curve(P,rad,closed=False,taper=None):
    c=bpy.data.curves.new('c','CURVE');c.dimensions='3D';c.bevel_depth=1;c.bevel_resolution=5;c.resolution_u=14;sp=c.splines.new('BEZIER');sp.bezier_points.add(len(P)-1)
    for i,(b,p) in enumerate(zip(sp.bezier_points,P)): b.co=(p[0],p[1],p[2] if len(p)>2 else 0);b.handle_left_type=b.handle_right_type='AUTO';b.radius=rad*(1 if taper is None else taper[0]+(taper[1]-taper[0])*i/(len(P)-1))
    sp.use_cyclic_u=closed;o=bpy.data.objects.new('c',c);o.data.materials.append(M);s.collection.objects.link(o)
def plate(P,z0,z1,bev=.03):
    c=bpy.data.curves.new('p','CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=(z1-z0)/2;c.bevel_depth=bev;c.bevel_resolution=4
    for Q in P:
        sp=c.splines.new('POLY');sp.points.add(len(Q)-1);sp.use_cyclic_u=True
        for a,q in zip(sp.points,Q): a.co=(q[0],q[1],0,1)
    o=bpy.data.objects.new('p',c);o.location.z=(z0+z1)/2;o.data.materials.append(M);s.collection.objects.link(o)
X=9.0;h=.40
for k in(1,-1):
    curve([(-X,k*h),(X,k*h)],.075);curve([(-X-.1,k*(h+.17)),(X+.1,k*(h+.17))],.045)
    for i in range(61): bpy.ops.mesh.primitive_uv_sphere_add(radius=.034,location=(-X+.15+i*(2*X-.3)/60,k*(h+.095),.05),segments=16,ring_count=10);bpy.context.object.data.materials.append(M);bpy.ops.object.shade_smooth()
def leafp(L,w,n=26): return [(L*t,w*math.sin(math.pi*t**.7)) for t in [i/n for i in range(n+1)]]+[(L*t,-w*math.sin(math.pi*t**.7)) for t in [i/n for i in range(n-1,0,-1)]]
def tf(P,a,x,y,m=1): return [((p[0]*math.cos(a)-p[1]*math.sin(a))*m+x,p[0]*math.sin(a)+p[1]*math.cos(a)+y) for p in P]
for m in(1,-1):
    x=m*X
    plate([tf(leafp(1.75,.30),0,x+m*.05,0,m)],-.02,.16,.05)          # centre spear
    for k in(1,-1):
        for a,L,w,z in((.62,1.12,.17,.06),(1.12,.80,.14,-.04),(1.65,.56,.11,-.1)): plate([tf(leafp(L,w),k*a,x-m*.02,k*.12,m)],z-.06,z+.06,.035)
        curve([(x-m*.55,k*.62,0),(x-m*.95,k*.86,0),(x-m*1.35,k*.80,0),(x-m*1.42,k*.66,0),(x-m*1.25,k*.62,.02)],.05,taper=(1.2,.5))
    curve([(x+m*.2,0,.2),(x+m*1.45,0,.18)],.03,taper=(1.4,.3))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.17,location=(x+m*.16,0,.16),segments=40,ring_count=20);bpy.context.object.data.materials.append(M);bpy.ops.object.shade_smooth()
# below the middle: half chrysanthemum between curling waves
for i in range(13):
    a=-math.pi*(i+.5)/13;plate([tf(leafp(.86 if i%2==0 else .70,.115),a,0,-.60)],-.05+.06*(i%2==0),.07+.06*(i%2==0),.03)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.23,location=(0,-.60,.1),segments=48,ring_count=24);bpy.context.object.data.materials.append(M);bpy.ops.object.shade_smooth()
for m in(1,-1):
    for j,(x0,sz) in enumerate(((.75,1.),(1.75,.8),(2.6,.6),(3.3,.42))):
        P=[(m*(x0+1.05*sz),-.60,0),(m*(x0+.62*sz),-.72,0),(m*(x0+.22*sz),-.60-.55*sz,.02),(m*(x0+.02),-.60-.42*sz,.04),(m*(x0+.10*sz),-.60-.20*sz,.05),(m*(x0+.30*sz),-.60-.24*sz,.05),(m*(x0+.26*sz),-.60-.36*sz,.05)];curve(P,.062*(.55+.45*sz),taper=(1.25,.45))
        curve([(m*(x0+1.0*sz),-.62,-.03),(m*(x0+.7*sz),-.60-.34*sz,-.03),(m*(x0+.42*sz),-.60-.70*sz,-.03)],.04*sz+.012,taper=(1.2,.2))
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));s.collection.objects.link(cam);s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=22.4;cam.location=(0,-.28,12)
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.02,.025,.035,1)
def area(loc,size,e,col):
    l=bpy.data.objects.new('l',bpy.data.lights.new('l','AREA'));l.data.shape='RECTANGLE';l.data.size,l.data.size_y=size;l.data.energy=e;l.data.color=col;l.location=loc;l.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler();s.collection.objects.link(l)
area((-5,7,6),(14,1.5),900,(1,.8,.58));area((7,5,5),(8,1),700,(1,.7,.45));area((0,-7,4),(18,.8),420,(.55,.7,1));area((0,1,11),(5,1.2),110,(1,.95,.9))
s.render.engine='CYCLES';s.cycles.samples=110;s.cycles.use_denoising=True;s.render.film_transparent=True;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.render.resolution_x=2240;s.render.resolution_y=300;s.render.filepath='/home/claude/site/public/ui/bar.png';bpy.ops.render.render(write_still=True)
