"""Baukasten für die TwoMoons-Modelle: Formen, Palette, Export. Läuft mit Blender oder dem Python-Modul „bpy“.

Maße: 1 Einheit = 1 Feld im Laden. Boden bei z = 0, Vorderseite zeigt nach -Y.
Alle Modelle teilen sich eine Palette (kleines Bild, ein Kästchen pro Farbe). Deshalb reicht im Spiel ein Material.
"""
import math

import bpy  # zuerst: stellt erst bmesh und mathutils bereit
import bmesh
from mathutils import Matrix, Vector

PALETTE_SIZE = 16  # Kästchen pro Seite

COLORS = {
    # Holz und Laden
    "wood": "B87B4B", "woodLight": "D9A066", "woodDark": "7A4A2E", "woodRed": "8E4A32", "cream": "F4E6C8",
    "wall": "8A78B8", "wallTop": "6B5A9A", "wallTrim": "EADFF5", "wallLow": "77659F",
    # Neutral
    "white": "F7F4EE", "grey": "B4B4BC", "greyDark": "6A6A76", "black": "2A2730", "metal": "C9CDD6", "metalDark": "8A909E",
    # Kräftige Farben
    "red": "D9483B", "redDark": "A52F2B", "orange": "EE8A3C", "gold": "F2B93B", "yellow": "F8D95A", "green": "57A85A",
    "greenDark": "35784A", "greenLight": "9BD06B", "teal": "3FB5A5", "blue": "4A83D4", "blueDark": "2D4F96", "blueLight": "9CCBF0",
    "purple": "8A5BC4", "purpleDark": "5B3A8E", "pink": "EF8FB4", "pinkDark": "CF5C8A",
    # Figuren
    "skin": "F2C6A0", "skinTan": "D9A077", "skinDark": "9A6542", "blush": "EBA58C", "hairBrown": "6A4026", "hairBlack": "2B2430",
    "hairBlond": "EBC15C", "hairRed": "C8562E", "hairGrey": "C4C0C4", "jeans": "4A5F8C", "jeansDark": "33415F", "khaki": "B49A6C", "shoe": "F0ECE4",
    "eye": "2A2230", "soil": "5A3A28", "asphalt": "5D5B68", "carton": "CF9C62", "cartonDark": "A97845", "tape": "EED9A6",
    "felt": "2F7A5C", "turf": "6CBF5A", "navy": "23284A",
    # Leuchtend (eigenes Material „Glow“)
    "screen": "7FD8FF", "screenGreen": "8CFFB0", "lamp": "FFE9A8", "neonPink": "FF6FC0", "neonBlue": "6FD0FF", "signalRed": "FF5A4A", "signalBlue": "5A8CFF",
    # Glas (eigenes Material „Glass“)
    "glass": "CFEFFF",
}
GLOW = {"screen", "screenGreen", "lamp", "neonPink", "neonBlue", "signalRed", "signalBlue"}
GLASS = {"glass"}
ORDER = list(COLORS)


def rgb(name):
    h = COLORS[name]
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def uv_of(name):
    i = ORDER.index(name)
    return ((i % PALETTE_SIZE + 0.5) / PALETTE_SIZE, (i // PALETTE_SIZE + 0.5) / PALETTE_SIZE)


def write_palette(path, cell=4):
    """Palette als PNG (Zeile 0 unten, passend zu den UVs)."""
    size = PALETTE_SIZE * cell
    img = bpy.data.images.new("palette", size, size)
    img.colorspace_settings.name = "sRGB"
    px = [1.0] * (size * size * 4)
    for i, name in enumerate(ORDER):
        c = rgb(name)
        for y in range(cell):
            for x in range(cell):
                o = ((i // PALETTE_SIZE * cell + y) * size + i % PALETTE_SIZE * cell + x) * 4
                px[o:o + 3] = c
    img.pixels = px
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    return img


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def materials():
    """Drei Materialien: Palette (normal), Glow (leuchtet), Glass (durchsichtig). Das Spiel erkennt sie am Namen."""
    result = {}
    for name in ("Palette", "Glow", "Glass"):
        m = bpy.data.materials.get(name)
        if m is None:
            m = bpy.data.materials.new(name)
            m.use_nodes = True
        result[name] = m
    return result


class Model:
    """Sammelt Formen in einem Mesh. Mehrere Teile (z. B. Arme und Beine) mit part(name, drehpunkt)."""

    def __init__(self, name):
        self.name = name
        self.parts = {}
        self.pivots = {}
        self.part(name, (0, 0, 0))

    def part(self, name, pivot):
        if name not in self.parts:
            bm = bmesh.new()
            bm.loops.layers.uv.new("UVMap")
            self.parts[name] = bm
            self.pivots[name] = Vector(pivot)
        self.current = name
        return self

    # ---------- Formen ----------

    def _finish(self, temp, color, matrix, smooth, recalc=True):
        bm = self.parts[self.current]
        slot = 1 if color in GLOW else 2 if color in GLASS else 0
        uv = uv_of(color)
        temp.transform(matrix)
        if recalc:
            bmesh.ops.recalc_face_normals(temp, faces=temp.faces)
        layer = bm.loops.layers.uv.active
        verts = {v: bm.verts.new(v.co) for v in temp.verts}
        for f in temp.faces:
            nf = bm.faces.new([verts[v] for v in f.verts])
            nf.smooth = smooth
            nf.material_index = slot
            for loop in nf.loops:
                loop[layer].uv = uv
        temp.free()

    @staticmethod
    def _matrix(at, rot):
        m = Matrix.Translation(at)
        if rot:
            for axis, angle in zip("XYZ", rot):
                if angle:
                    m = m @ Matrix.Rotation(math.radians(angle), 4, axis)
        return m

    def box(self, at, size, color, bevel=0.02, rot=None, taper=1.0, segments=2):
        """Quader mit runden Kanten; at = Mittelpunkt. taper < 1 macht ihn oben schmaler."""
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts:
            k = taper if v.co.z > 0 else 1.0
            v.co = Vector((v.co.x * size[0] * k, v.co.y * size[1] * k, v.co.z * size[2]))
        b = min(bevel, min(size) * 0.45)
        if b > 0.001:
            bmesh.ops.bevel(bm, geom=bm.edges[:], offset=b, segments=segments, profile=0.5, affect="EDGES")
        self._finish(bm, color, self._matrix(at, rot), b > 0.001)
        return self

    def cyl(self, at, radius, height, color, top=None, sides=20, bevel=0.012, rot=None):
        """Zylinder/Kegelstumpf; at = Mittelpunkt."""
        bm = bmesh.new()
        r2 = radius if top is None else top
        bmesh.ops.create_cone(bm, cap_ends=True, segments=sides, radius1=radius, radius2=max(r2, 0.0005), depth=height)
        b = min(bevel, height * 0.4, max(radius, r2) * 0.4)
        if b > 0.001:
            rim = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-6
                   and (r2 > 0.02 or e.verts[0].co.z < 0) and (radius > 0.02 or e.verts[0].co.z > 0)]
            bmesh.ops.bevel(bm, geom=rim, offset=b, segments=2, profile=0.5, affect="EDGES")
        self._finish(bm, color, self._matrix(at, rot), True)
        return self

    def ball(self, at, radius, color, scale=(1, 1, 1), rot=None, detail=3, cut_below=None):
        """Kugel/Ellipsoid. cut_below schneidet alles unterhalb dieser (lokalen) Höhe flach ab."""
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=8 * detail, v_segments=5 * detail, radius=radius)
        for v in bm.verts:
            v.co = Vector((v.co.x * scale[0], v.co.y * scale[1], v.co.z * scale[2]))
        if cut_below is not None:
            geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
            cut = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, cut_below), plane_no=(0, 0, 1), clear_inner=True)
            edges = [g for g in cut["geom_cut"] if isinstance(g, bmesh.types.BMEdge)]
            if edges:
                bmesh.ops.contextual_create(bm, geom=edges)
        self._finish(bm, color, self._matrix(at, rot), True)
        return self

    def lathe(self, at, profile, color, sides=24, rot=None, arc=None):
        """Drehkörper aus (radius, höhe)-Punkten, z. B. Blumentopf oder Pokal. arc = nur dieser Winkelbereich (Schürze)."""
        if arc:
            return self._shell(at, profile, color, sides, arc)
        bm = bmesh.new()
        rings = []
        for r, z in profile:
            rings.append([bm.verts.new((math.cos(2 * math.pi * i / sides) * max(r, 0.0005),
                                        math.sin(2 * math.pi * i / sides) * max(r, 0.0005), z)) for i in range(sides)])
        for a, b in zip(rings, rings[1:]):
            for i in range(sides):
                bm.faces.new((a[i], a[(i + 1) % sides], b[(i + 1) % sides], b[i]))
        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[-1])
        self._finish(bm, color, self._matrix(at, rot), True)
        return self

    def _shell(self, at, profile, color, sides, arc):
        bm = bmesh.new()
        rings = []
        for r, z in profile:
            angles = [math.radians(arc[0] + (arc[1] - arc[0]) * i / sides) for i in range(sides + 1)]
            rings.append([bm.verts.new((math.cos(a) * r, math.sin(a) * r, z)) for a in angles])
        for a, b in zip(rings, rings[1:]):
            for i in range(sides):
                bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
        self._finish(bm, color, self._matrix(at, None), True, recalc=False)
        return self

    def tube(self, points, radius, color, sides=10, flat=1.0):
        """Runder Schlauch durch die Punkte (Kabel, Neonröhren). radius darf eine Liste sein (Haarsträhnen); flat < 1 drückt ihn platt."""
        pts = [Vector(p) for p in points]
        bm = bmesh.new()
        rings = []
        normal = None
        if flat != 1.0:
            # Flache Seite zeigt vom Mittelpunkt der Punkte „nach außen“ (Strähnen liegen am Kopf an).
            normal = (pts[len(pts) // 2] - Vector((0, 0.02, 0.99))).normalized()
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            if normal is None:
                normal = d.orthogonal().normalized()
            else:
                normal = (normal - d * normal.dot(d)).normalized()
            side = d.cross(normal)
            size = radius[i] if isinstance(radius, (list, tuple)) else radius
            rings.append([bm.verts.new(p + (normal * math.cos(2 * math.pi * k / sides) * flat + side * math.sin(2 * math.pi * k / sides)) * size)
                          for k in range(sides)])
        for a, b in zip(rings, rings[1:]):
            for k in range(sides):
                bm.faces.new((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]))
        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[-1])
        self._finish(bm, color, Matrix.Identity(4), True)
        return self

    def prism(self, at, outline, depth, color, bevel=0.0, rot=None):
        """Flache Form (x, z)-Umriss, nach hinten (Y) ausgezogen – Sterne, Monde, Pfeile."""
        bm = bmesh.new()
        front = [bm.verts.new((x, -depth / 2, z)) for x, z in outline]
        back = [bm.verts.new((x, depth / 2, z)) for x, z in outline]
        bm.faces.new(front)
        bm.faces.new(back[::-1])
        n = len(outline)
        for i in range(n):
            bm.faces.new((front[i], back[i], back[(i + 1) % n], front[(i + 1) % n]))
        if bevel:
            rim = [e for e in bm.edges if abs(e.verts[0].co.y - e.verts[1].co.y) < 1e-6]
            bmesh.ops.bevel(bm, geom=rim, offset=bevel, segments=2, profile=0.5, affect="EDGES")
        self._finish(bm, color, self._matrix(at, rot), False)
        return self

    # ---------- Ausgabe ----------

    def build(self):
        """Blender-Objekte erzeugen: eins pro Teil, Ursprung im Drehpunkt."""
        mats = materials()
        objects = []
        for name, bm in self.parts.items():
            if not bm.faces:
                continue
            pivot = self.pivots[name]
            bm.transform(Matrix.Translation(-pivot))
            mesh = bpy.data.meshes.new(name)
            bm.to_mesh(mesh)
            used = sorted({p.material_index for p in mesh.polygons})
            names = ["Palette", "Glow", "Glass"]
            for slot in used:
                mesh.materials.append(mats[names[slot]])
            for p in mesh.polygons:
                p.material_index = used.index(p.material_index)
            obj = bpy.data.objects.new(name, mesh)
            obj.location = pivot
            bpy.context.scene.collection.objects.link(obj)
            # Weiche Rundungen, aber scharfe Kanten zwischen großen Flächen.
            bpy.context.view_layer.objects.active = obj
            mod = obj.modifiers.new("Normals", "WEIGHTED_NORMAL")
            mod.keep_sharp = True
            objects.append(obj)
        return objects


def export_fbx(objects, path):
    for o in bpy.context.scene.objects:
        o.select_set(o in objects)
    bpy.context.view_layer.update()
    bpy.ops.export_scene.fbx(
        filepath=path, use_selection=True, object_types={"MESH"}, apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL",
        bake_space_transform=True, axis_forward="-Z", axis_up="Y", use_mesh_modifiers=True, mesh_smooth_type="OFF",
        add_leaf_bones=False, bake_anim=False, path_mode="STRIP")
