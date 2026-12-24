"""Möbel aus dem Ultimate House Interior Pack (Quaternius, CC0) und den Kenney-Paketen (CC0, Name "paket/modell") laden und auf unsere Palette umfärben."""
import bpy,kit,math,os
from mathutils import Vector
MAP={'White':'white','Grey':'grey','Black':'black','Mirror':'metal','LightMetal':'metal','Couch_Blue':'blue','Metal':'metalDark','Brown':'woodDark','Red':'red','Wood':'wood','DarkRed':'redDark','LightOrange':'gold','Wood_Dark':'woodDark','Cushin':'cream','Marble':'cream','Couch_BeigeDark':'greyDark','Couch_Beige':'grey','Couch_Green':'greenDark','Couch_Mustard':'gold','Glass':'glass','Gold':'gold','Wood_Light':'woodLight','Plant_Green':'green','DarkGreen':'greenDark','Kitchen':'teal','KitchenTop':'cream','DarkMetal':'greyDark','Light':'lamp',
     'wood':'wood','woodDark':'woodDark','metal':'grey','metalMedium':'greyDark','metalDark':'black','_defaultMat':'cream','window':'screen'}
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','quaternius-haus','%s.fbx')
K=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','kenney','%s.obj')
PLAIN=['white','grey','greyDark','black','red','orange','gold','yellow','green','greenDark','teal','blue','blueDark','blueLight','purple','purpleDark','pink','wood','woodDark','cream']


def painted(mesh, image):
    """Kenney malt mit einem Farbbild: je Fläche die ähnlichste Farbe unserer Palette."""
    w, h = image.size
    pixels, uv = image.pixels[:], mesh.uv_layers[0].data
    names = []
    for p in mesh.polygons:
        u = sum(uv[i].uv.x for i in p.loop_indices) / p.loop_total % 1
        v = sum(uv[i].uv.y for i in p.loop_indices) / p.loop_total % 1
        at = (min(int(v * h), h - 1) * w + min(int(u * w), w - 1)) * 4
        if pixels[at + 2] > 0.995 and pixels[at] < 0.95:
            names.append("window")  # Scheiben und Bildschirme sind bei Kenney bläulich weiß
            continue
        names.append(min(PLAIN, key=lambda n: sum((a - b) ** 2 for a, b in zip(kit.rgb(n), pixels[at:at + 3]))))
    return names


def load(name,at=(0,0,0),yaw=0,scale=.5,colors={},drop=()):
    old=set(bpy.data.objects); bpy.ops.wm.obj_import(filepath=K%name) if '/' in name else bpy.ops.import_scene.fbx(filepath=P%name); new=[o for o in bpy.data.objects if o not in old]
    r=bpy.data.objects.new(name,None); bpy.context.scene.collection.objects.link(r); mats=kit.materials(); order=['Palette','Glow','Glass']
    for o in new:
        if o.parent is None: o.parent=r
        if o.type!='MESH': continue
        me=o.data; names=[m.name.split('.')[0] for m in me.materials]; uv=me.uv_layers[0] if me.uv_layers else me.uv_layers.new(name='UVMap'); idx=[p.material_index for p in me.polygons]
        if drop:
            import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm,geom=[f for f in bm.faces if names[f.material_index] in drop],context='FACES'); bm.to_mesh(me); bm.free(); idx=[p.material_index for p in me.polygons]; uv=me.uv_layers[0]
        image=next((n.image for m in me.materials if m.use_nodes for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image),None)
        if image: names=painted(me,image); idx=range(len(names))
        me.materials.clear(); [me.materials.append(mats[k]) for k in order]
        for p,i in zip(me.polygons,idx):
            c={**MAP,**colors}.get(names[i],names[i]); p.material_index=1 if c in kit.GLOW else 2 if c in kit.GLASS else 0
            for l in p.loop_indices: uv.data[l].uv=kit.uv_of(c)
    r.location=at; r.rotation_euler[2]=math.radians(yaw); r.scale=(scale,)*3; return r


def into(m, name, at=(0, 0, 0), yaw=0, scale=(.5, .5, .5), colors={}, drop=()):
    """Setzt ein Möbelstück aus dem Paket in ein kit.Model, damit es wie die eigenen Modelle ins Spiel kommt."""
    root = load(name, at, yaw, 1, colors, drop)
    root.scale = scale
    bpy.context.view_layer.update()
    target = m.parts[m.current]
    layer = target.loops.layers.uv.active
    for o in root.children_recursive:
        if o.type == 'MESH':
            verts = [target.verts.new(o.matrix_world @ v.co) for v in o.data.vertices]
            flip = o.matrix_world.determinant() < 0
            uv = o.data.uv_layers[0].data
            faces = []
            for p in o.data.polygons:
                loops = list(p.loop_indices)[::-1 if flip else 1]
                try:
                    face = target.faces.new([verts[o.data.loops[i].vertex_index] for i in loops])
                except ValueError:
                    continue  # doppelte Fläche im Original
                faces.append(face)
                face.normal_update()
                face.material_index, face.smooth = p.material_index, p.use_smooth
                for loop, i in zip(face.loops, loops):
                    loop[layer].uv = uv[i].uv
            for edge in {e for f in faces for e in f.edges}:
                f = edge.link_faces  # knickt die Fläche hier stark, bleibt die Kante scharf
                edge.smooth = len(f) == 2 and f[0].normal.angle(f[1].normal, 0) < math.radians(35)
    for o in [root, *root.children_recursive]:
        bpy.data.objects.remove(o)
    return m
