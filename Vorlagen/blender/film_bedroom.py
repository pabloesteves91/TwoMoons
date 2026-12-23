"""Probeszene Kinderzimmer für den Zwischenfilm.

    python film_bedroom.py <quelle der Figuren> <ausgabe-präfix> <erstes bild> <letztes bild> <breite> <samples>
"""
import sys,math,random,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode=True
import house,kit,bpy,characters,tempfile
from mathutils import Vector,Matrix
SRC,out,f0,f1,W,SPP=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:7])
kit.reset(); 
img=kit.write_palette(os.path.join(tempfile.mkdtemp(),'palette.png'))
for n,m in kit.materials().items():
    nt=m.node_tree; b=nt.nodes['Principled BSDF']; t=nt.nodes.new('ShaderNodeTexImage'); t.image=img; t.interpolation='Closest'
    nt.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.75
    if n=='Glow': nt.links.new(t.outputs[0],b.inputs['Emission Color'])
    if n=='Glass': b.inputs['Alpha'].default_value=.18
s=bpy.context.scene; col=s.collection
kit.materials()['Glow'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=3
def empty(n,at=(0,0,0)):
    e=bpy.data.objects.new(n,None); col.objects.link(e); e.location=at; return e
def clips(before): return {a.name.split('|')[-1].split('.')[0]:a for a in bpy.data.actions if a not in before}
papa,_=characters.character(SRC,'papa'); pa=clips([]); 
known=list(bpy.data.actions); kid,kb=characters.character(SRC,'player2'); ka=clips(known)
ph=empty('ph'); papa.parent=ph; kh=empty('kh'); kid.parent=kh
characters.use(kid,ka['Idle_Neutral'])
kh.matrix_world=Matrix.Translation((-.72,.95,.50))@Matrix(((0,0,-1),(1,0,0),(0,-1,0))).to_4x4()@Matrix.Rotation(math.radians(-50),4,'Z')@Matrix.Scale(.8,4)
M=kit.Model('room')
# Boden
for i in range(24):
    y=-3.2+i*.24; off=(i*7%5)*.35
    for j in range(-1,5): M.box((-3+j*1.6+off,y,-.03),(1.585,.228,.06),('wood','woodDark','wood','woodRed')[(i*3+j*5)%4],bevel=.006)
B=1.7
def wall(x0,x1,z0,z1): M.box(((x0+x1)/2,B+.06,(z0+z1)/2),(x1-x0,.12,z1-z0),'blueDark',bevel=0)
wall(-3.1,-.15,0,3); wall(-.15,1.35,0,1.05); wall(-.15,1.35,2.35,3); wall(1.35,1.95,0,3); wall(1.95,2.85,2.15,3); wall(2.85,3.6,0,3)
M.box((-3.1,-.5,1.5),(.12,5,3),'blueDark',bevel=0)
for a,b in((-3.1,1.95),(2.85,3.6)): M.box(((a+b)/2,B-.02,.07),(b-a,.04,.14),'cream',bevel=.01)
M.box((0,B-.01,2.86),(7,.05,.08),'cream',bevel=.01)
# Möbel aus dem Paket
house.load('Window_Large1',(.6,B+.03,1.04),scale=.8,drop=('Glass','Black'))
for x in(-.46,1.62): house.load('Curtains_Single',(x,B-.2,.42),scale=.56,colors={'Couch_Blue':'red'}).scale[0]=.36
house.load('Door_3',(2.84,B-.02,0),yaw=82,scale=.5,colors={'Wood':'woodRed'})
house.load('Bed_Single',(-1.42,.95,0),yaw=90,scale=.54,colors={'Red':'blue','DarkRed':'gold'})
house.load('NightStand_3',(.12,1.35,0),scale=.52)
house.load('Light_Floor3',(.02,1.38,.43),scale=.55,colors={'White':'lamp','Light':'lamp'})
house.load('Carpet_Round',(.6,-.2,.004),scale=.95,colors={'Red':'purple','DarkRed':'purpleDark'})
house.load('Houseplant_6',(3.25,1.2,0),scale=.72)
house.load('Drawer_1',(-2.72,-1.0,0),yaw=90,scale=.5)
# Tür
for x in(1.95,2.85): M.box((x,B,1.08),(.09,.2,2.16),'cream',bevel=.015)
M.box((2.4,B,2.17),(1.0,.2,.09),'cream',bevel=.015)
M.box((2.95,B+1.7,1.5),(2.1,.1,3),'cream',bevel=0); M.box((2.4,B+.95,-.025),(2.4,1.76,.06),'woodLight',bevel=0)
M.cyl((.26,1.24,.49),.055,.04,'teal',rot=(90,0,0)); M.cyl((.26,1.217,.49),.044,.01,'white',rot=(90,0,0))
# Regal mit Büchern und Figuren
M.box((-1.4,B-.14,1.75),(1.3,.26,.04),'woodLight',bevel=.012)
random.seed(4); x=-1.98
for i in range(9):
    w=random.uniform(.035,.06); h=random.uniform(.2,.3); M.box((x+w/2,B-.13,1.77+h/2),(w,.18,h),('red','gold','teal','purple','orange','blue','green')[i%7],bevel=.006); x+=w+.004
for i,c in enumerate(('red','blue','gold','purple')): M.box((-1.32,B-.15,1.80+i*.045),(.2-.01*i,.15,.04),c,bevel=.006,rot=(0,0,i*7-9))
M.ball((-.98,B-.14,1.86),.09,'orange'); M.box((-.98,B-.14,1.785),(.14,.12,.03),'woodDark',bevel=.008)
# Poster
M.box((-1.4,B-.015,2.44),(.74,.02,.5),'woodDark',bevel=.006); M.box((-1.4,B-.028,2.44),(.68,.01,.44),'navy',bevel=0)
M.cyl((-1.51,B-.036,2.47),.11,.01,'orange',rot=(90,0,0)); M.cyl((-1.27,B-.04,2.41),.085,.01,'yellow',rot=(90,0,0))
# Teppich, Kiste, Karten
0 and M.cyl((.55,-.25,.012),1.15,.024,'purple',sides=40)
M.box((-1.75,-.6,.16),(.5,.36,.32),'carton',bevel=.012); M.box((-1.75,-.6,.323),(.5,.07,.006),'tape',bevel=0)
for i in range(7): M.box((-.95+.17*(i%4)+random.uniform(-.03,.03),-.85+.24*(i//4),.005+i*.001),(.1,.14,.004),('red','gold','teal','purple')[i%4],bevel=0,rot=(0,0,random.uniform(-40,40)))
# Landschaft vor dem Fenster
for i in range(26):
    x=-3+i*.33; h=random.uniform(.7,1.5); y=random.uniform(6,7.5)
    for k in range(3): M.cyl((x,y,.35+h*.35*k+h*.2),.34-.09*k,h*.5,'navy',top=.02,sides=7)
M.box((1,7,0),(14,3,1),'navy',bevel=0)
M.build()
# Decke
nx,ny=60,44; v=[];f=[]
for i in range(nx+1):
    for j in range(ny+1):
        x=-1.72+1.36*i/nx; t=(j/ny-.5)*1.52; d=abs(t); side=max(0,d-.56)
        y=.95+math.copysign(min(d,.56+side*.12),t); z=.575-side*1.35
        tp=1-.35*i/nx; z+=.21*tp*math.exp(-((y-.95)/(.27*tp))**2)*(1 if side==0 else 0)
        z+=.014*math.sin(x*13+t*9)+.010*math.sin(x*23-t*17); y+=(.014*math.sin(x*26) if side else 0)
        if i<4: z+=.03*math.sin(math.pi*i/4)
        v.append((x,y,z))
for i in range(nx):
    for j in range(ny): a=i*(ny+1)+j; f.append((a,a+ny+1,a+ny+2,a+1))
me=bpy.data.meshes.new('decke'); me.from_pydata(v,[],f); uv=me.uv_layers.new(name='UVMap')
for p in me.polygons:
    i,j=divmod(p.index,ny); c='gold' if i in(5,6) else ('blue' if (i//9+j//9)%2 else 'blueLight'); c='white' if i<4 else c; p.use_smooth=True
    for l in p.loop_indices: uv.data[l].uv=kit.uv_of(c)
me.materials.append(kit.materials()['Palette']); o=bpy.data.objects.new('decke',me); col.objects.link(o); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.035; m.offset=1
# Leuchtendes
def emis(n,build):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); e=nt.nodes.new('ShaderNodeEmission'); nt.links.new(e.outputs[0],nt.nodes.new('ShaderNodeOutputMaterial').inputs[0]); build(nt,e); return m
def moon(c1,c2,st):
    def b(nt,e):
        t=nt.nodes.new('ShaderNodeTexVoronoi'); t.inputs['Scale'].default_value=2.6; r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=c1; r.color_ramp.elements[0].position=.32; r.color_ramp.elements[1].color=c2; r.color_ramp.elements[1].position=.36
        g=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(g.outputs['Object'],t.inputs['Vector']); nt.links.new(t.outputs['Distance'],r.inputs[0]); nt.links.new(r.outputs[0],e.inputs[0]); e.inputs[1].default_value=st
    return b
def ball(at,r,mat,sub=5):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1,location=at); q=bpy.context.object; q.scale=(r,)*3; q.data.materials.append(mat); bpy.ops.object.shade_smooth(); return q
ball((-.15,12,2.75),.62,emis('m1',moon((.42,.05,.015,1),(.95,.12,.02,1),.6))); ball((1.05,12.4,2.35),.5,emis('m2',moon((.6,.32,.06,1),(1,.6,.1,1),.75)))
def sky(nt,e):
    g=nt.nodes.new('ShaderNodeTexCoord'); p=nt.nodes.new('ShaderNodeSeparateXYZ'); r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(.10,.07,.30,1); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].color=(.012,.018,.10,1); r.color_ramp.elements[1].position=.75
    nt.links.new(g.outputs['Generated'],p.inputs[0]); nt.links.new(p.outputs[1],r.inputs[0]); nt.links.new(r.outputs[0],e.inputs[0]); e.inputs[1].default_value=1
bpy.ops.mesh.primitive_plane_add(size=1,location=(1,14,2.5),rotation=(math.pi/2,0,0)); q=bpy.context.object; q.scale=(14,8,1); q.data.materials.append(emis('sky',sky))
star=emis('star',lambda nt,e:e.inputs[1].__setattr__('default_value',4))
for i in range(60): ball((random.uniform(-2.5,4.5),13.5,random.uniform(1.4,5)),random.uniform(.008,.022),star,1)
# Licht
def light(kind,at,energy,color,size=.1,to=None):
    l=bpy.data.lights.new('l',kind); l.energy=energy; l.color=color; o=bpy.data.objects.new('l',l); o.location=at; col.objects.link(o)
    if kind=='AREA': l.size=size
    elif kind!='SUN': l.shadow_soft_size=size
    if to: o.rotation_euler=(Vector(to)-Vector(at)).to_track_quat('-Z','Y').to_euler()
    return o
light('POINT',(.02,1.38,.98),14,(1,.6,.28),.09); light('POINT',(.02,1.26,.74),2,(1,.6,.28),.06)
light('AREA',(1.2,4.6,3.9),1100,(.45,.58,1),.8,(-.2,-.6,0)); light('AREA',(2.5,3.1,2.5),75,(1,.72,.42),.7,(2.1,.2,.3))
light('AREA',(-1.5,-5,3.4),55,(.5,.55,1),3,(0,.8,.6)); light('AREA',(2.6,-2.8,2.2),22,(1,.7,.5),1.2,(.6,.6,.9))
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.10,.10,.26,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8
# Kamera mit Fahrt und Tiefenschärfe
c=bpy.data.cameras.new('c'); c.lens=30; co=bpy.data.objects.new('c',c); col.objects.link(co); s.camera=co; c.dof.use_dof=True; c.dof.aperture_fstop=2.2; c.dof.focus_distance=5
FPS=24; s.render.fps=FPS
s.render.engine='CYCLES'; s.cycles.samples=SPP; s.cycles.use_denoising=True; s.cycles.max_bounces=3; s.render.use_persistent_data=True; s.render.resolution_x=W; s.render.resolution_y=W*9//16
s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Punchy'; s.view_settings.exposure=1.0
P=[Vector(q) for q in((2.4,3.1),(2.42,.5),(1.7,.22),(.62,.3))]
def bez(t): u=1-t; return P[0]*u**3+P[1]*3*u*u*t+P[2]*3*u*t*t+P[3]*t**3
pts=[bez(i/400) for i in range(401)]; acc=[0]
for q0,q1 in zip(pts,pts[1:]): acc.append(acc[-1]+(q1-q0).length)
L=acc[-1]
def along(d):
    import bisect; i=min(399,max(0,bisect.bisect_right(acc,d)-1)); t=pts[min(400,i+6)]-pts[max(0,i-6)]; return pts[i],math.atan2(t.y,t.x)+math.pi/2
walk,idle=pa['Walk'],pa['Idle_Neutral']; wl=walk.frame_range[1]-walk.frame_range[0]; 
N=150; WALKF=92
def ease(t): return t*t*(3-2*t)
print('walk len',wl)
steps=round(L/1.95*2)/2
for fr in range(f0,f1+1):
    k=min(1,fr/WALKF); q,heading=along(k*L); ph.location=(q.x,q.y,0)
    if k<1: characters.use(papa,walk); s.frame_set(int(walk.frame_range[0]+(k*L/1.95%1)*wl)); turn=heading
    else: characters.use(papa,idle); s.frame_set(int(1+(fr-WALKF)%60)); t=ease(min(1,(fr-WALKF)/16)); turn=heading+((math.radians(290)-heading))*t
    ph.rotation_euler[2]=turn
    t=ease(fr/N); co.location=(.75-.55*t,-4.3+1.1*t,1.75-.15*t); tgt=Vector((.15-.35*t,1,1.12-.06*t)); co.rotation_euler=(tgt-co.location).to_track_quat('-Z','Y').to_euler(); c.dof.focus_distance=(tgt-co.location).length
    s.render.filepath=f'{out}{fr:04d}.png'; bpy.ops.render.render(write_still=True)
