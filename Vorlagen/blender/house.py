"""Möbel aus dem Ultimate House Interior Pack (Quaternius, CC0) laden und auf unsere Palette umfärben."""
import bpy,kit,math,os
from mathutils import Vector
MAP={'White':'white','Grey':'grey','Black':'black','Mirror':'metal','LightMetal':'metal','Couch_Blue':'blue','Metal':'metalDark','Brown':'woodDark','Red':'red','Wood':'wood','DarkRed':'redDark','LightOrange':'gold','Wood_Dark':'woodDark','Cushin':'cream','Marble':'cream','Couch_BeigeDark':'greyDark','Couch_Beige':'grey','Couch_Green':'greenDark','Couch_Mustard':'gold','Glass':'glass','Gold':'gold','Wood_Light':'woodLight','Plant_Green':'green','DarkGreen':'greenDark','Kitchen':'teal','KitchenTop':'cream','DarkMetal':'greyDark','Light':'lamp'}
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','quaternius-haus','%s.fbx')
def load(name,at=(0,0,0),yaw=0,scale=.5,colors={},drop=()):
    old=set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=P%name); new=[o for o in bpy.data.objects if o not in old]
    r=bpy.data.objects.new(name,None); bpy.context.scene.collection.objects.link(r); mats=kit.materials(); order=['Palette','Glow','Glass']
    for o in new:
        if o.parent is None: o.parent=r
        if o.type!='MESH': continue
        me=o.data; names=[m.name.split('.')[0] for m in me.materials]; uv=me.uv_layers[0] if me.uv_layers else me.uv_layers.new(name='UVMap'); idx=[p.material_index for p in me.polygons]
        if drop:
            import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm,geom=[f for f in bm.faces if names[f.material_index] in drop],context='FACES'); bm.to_mesh(me); bm.free(); idx=[p.material_index for p in me.polygons]; uv=me.uv_layers[0]
        me.materials.clear(); [me.materials.append(mats[k]) for k in order]
        for p,i in zip(me.polygons,idx):
            c={**MAP,**colors}[names[i]]; p.material_index=1 if c in kit.GLOW else 2 if c in kit.GLASS else 0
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
            for p in o.data.polygons:
                loops = list(p.loop_indices)[::-1 if flip else 1]
                try:
                    face = target.faces.new([verts[o.data.loops[i].vertex_index] for i in loops])
                except ValueError:
                    continue  # doppelte Fläche im Original
                face.material_index, face.smooth = p.material_index, p.use_smooth
                for loop, i in zip(face.loops, loops):
                    loop[layer].uv = uv[i].uv
    for o in [root, *root.children_recursive]:
        bpy.data.objects.remove(o)
    return m
