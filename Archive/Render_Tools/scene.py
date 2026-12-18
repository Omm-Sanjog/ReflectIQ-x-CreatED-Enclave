import bpy, sys, math, os
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
P = os.path.join(ROOT, 'Archive', '3D_Assembly_Reference', 'parts') + os.sep
TEX = os.path.join(HERE, 'textures') + os.sep
S = 0.01  # mm -> scene units


def srgb(h):
    h = h.lstrip('#')
    c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (1,)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.use_denoising = True
    sc.render.film_transparent = False
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Punchy'
    sc.cycles.max_bounces = 8
    sc.cycles.transparent_max_bounces = 8
    return sc


def mat(name, color, rough=0.5, metal=0.0, coat=0.0, emit=None, estr=0.0, trans=0.0, sss=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = srgb(color)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    if trans:
        b.inputs['Transmission Weight'].default_value = trans
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss
        b.inputs['Subsurface Radius'].default_value = (0.3, 0.15, 0.08)
        b.inputs['Subsurface Scale'].default_value = 0.02
    if emit:
        b.inputs['Emission Color'].default_value = srgb(emit)
        b.inputs['Emission Strength'].default_value = estr
    return m


def acrylic_mat(design, glow):
    """Opal acrylic with the engraving image. glow=0 -> off."""
    m = bpy.data.materials.new('acrylic_' + design)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = srgb('#F4F1EA')
    b.inputs['Roughness'].default_value = 0.25
    b.inputs['Coat Weight'].default_value = 0.6
    b.inputs['Subsurface Weight'].default_value = 0.4
    b.inputs['Subsurface Scale'].default_value = 0.03
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Location'].default_value = (0.5, 0.5, 0)
    mp.inputs['Scale'].default_value = (1 / (78 * S), 1 / (78 * S), 1)
    # object coords are in object space (we keep acrylic object unscaled with origin at centre)
    img = nt.nodes.new('ShaderNodeTexImage')
    img.image = bpy.data.images.load(TEX + design + '.png')
    img.extension = 'CLIP'
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], img.inputs['Vector'])
    inv = nt.nodes.new('ShaderNodeInvert')
    nt.links.new(img.outputs['Color'], inv.inputs['Color'])  # engraved = 1
    # base colour: engraving slightly frosted/grey when off
    mix = nt.nodes.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.inputs['A'].default_value = srgb('#F4F1EA')
    mix.inputs['B'].default_value = srgb('#9A958C') if glow == 0 else srgb('#FFF6E8')
    nt.links.new(inv.outputs['Color'], mix.inputs['Factor'])
    nt.links.new(mix.outputs['Result'], b.inputs['Base Color'])
    if glow:
        # whole disc glows warm, engraving glows brighter
        em = nt.nodes.new('ShaderNodeMix')
        em.data_type = 'RGBA'
        em.inputs['A'].default_value = srgb('#FF8C3A')
        em.inputs['B'].default_value = srgb('#FFF6EC')
        nt.links.new(inv.outputs['Color'], em.inputs['Factor'])
        nt.links.new(em.outputs['Result'], b.inputs['Emission Color'])
        st = nt.nodes.new('ShaderNodeMapRange')
        st.inputs['To Min'].default_value = glow * 0.3
        st.inputs['To Max'].default_value = glow
        nt.links.new(inv.outputs['Color'], st.inputs['Value'])
        nt.links.new(st.outputs['Result'], b.inputs['Emission Strength'])
    return m


def imp(name, material, z_off=0.0):
    bpy.ops.wm.stl_import(filepath=P + name + '.stl')
    o = bpy.context.selected_objects[0]
    o.name = name
    o.scale = (S, S, S)
    o.location.z += z_off * S
    o.data.materials.clear()
    o.data.materials.append(material)
    return o


def acrylic(design, glow, z_off=0.0, loc=(0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=256, radius=39 * S, depth=5 * S,
                                        location=(loc[0], loc[1], (39.8 + z_off) * S))
    o = bpy.context.object
    o.name = 'Acrylic'
    bpy.ops.object.shade_auto_smooth(angle=0.6)
    o.data.materials.append(acrylic_mat(design, glow))
    return o


MATS = {}


def materials(glow_leds=0.0):
    MATS['body'] = mat('body', '#F0560A', rough=0.42, coat=0.15)
    MATS['bezel'] = mat('bezel', '#141414', rough=0.38, coat=0.2)
    MATS['pcb'] = mat('pcb', '#111317', rough=0.35, coat=0.3)
    MATS['pads'] = mat('pads', '#D9A441', rough=0.25, metal=1.0)
    MATS['chip'] = mat('chip', '#1E2026', rough=0.45)
    MATS['module'] = mat('module', '#2B2F38', rough=0.4)
    MATS['white'] = mat('white', '#EDEAE2', rough=0.5)
    MATS['res'] = mat('res', '#D8C39A', rough=0.5)
    MATS['cap'] = mat('cap', '#202226', rough=0.3, coat=0.4)
    MATS['steel'] = mat('steel', '#B9BCC2', rough=0.28, metal=1.0)
    MATS['lipo'] = mat('lipo', '#C9CCD1', rough=0.3, metal=0.6)
    MATS['orange'] = mat('orangep', '#F26B1D', rough=0.45)
    MATS['ring'] = mat('ring', '#111317', rough=0.35, coat=0.3)
    if glow_leds:
        MATS['leds'] = mat('leds', '#FFF3E0', rough=0.3, emit='#FF9A3C', estr=glow_leds)
        MATS['uled'] = mat('uled', '#FF7A1A', rough=0.2, emit='#FF7A1A', estr=glow_leds * 0.5, trans=0.5)
    else:
        MATS['leds'] = mat('leds', '#F2F0EA', rough=0.3)
        MATS['uled'] = mat('uled', '#FF7A1A', rough=0.1, trans=0.6)


PCB_PARTS = [('PCB_v3.1', 'pcb'), ('PCB_pads', 'pads'), ('Berg_female_9p_x2', 'chip'), ('C1_470uF', 'cap'),
             ('C2_100nF', 'orange'), ('ChargeBoost_Module', 'module'), ('D1_1N5822', 'chip'),
             ('ESP32_S3_SuperMini', 'chip'), ('F1_PTC_fuse', 'orange'), ('JST_XH_headers', 'white'),
             ('LDR_5mm', 'res'), ('Module_Spacer_3mm', 'white'), ('Resistors', 'res'),
             ('Screw_Terminal_2P', 'module'), ('Screws_M3x6', 'steel'), ('User_LED_5mm', 'uled')]


def build(design='Design_2_PORTAL', glow=0.0, explode=None, parts=True, leds=0.0):
    """explode: dict of z offsets in mm for groups body/pcb/ring/acrylic/bezel."""
    materials(leds)
    e = explode or {}
    objs = {}
    objs['body'] = [imp('Body', MATS['body'], e.get('body', 0))]
    objs['bezel'] = [imp('Bezel', MATS['bezel'], e.get('bezel', 0))]
    objs['acrylic'] = [acrylic(design, glow, e.get('acrylic', 0))]
    if parts:
        objs['ring'] = [imp('LED_Ring_16_WS2812B', MATS['ring'], e.get('ring', 0)),
                        imp('LED_Ring_LEDs', MATS['leds'], e.get('ring', 0))]
        objs['pcb'] = [imp(n, MATS[m], e.get('pcb', 0)) for n, m in PCB_PARTS]
        objs['lipo'] = [imp('LiPo_1S_50x34x10', MATS['lipo'], e.get('lipo', 0)),
                        imp('Rocker_KCD11', MATS['bezel'], e.get('body', 0))]
    return objs


def floor(color='#F3EEE6', rough=0.6, size=40):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, 0))
    f = bpy.context.object
    f.data.materials.append(mat('floor', color, rough=rough))
    return f


def backdrop(color='#F3EEE6', rough=0.7):
    # curved sweep
    bpy.ops.mesh.primitive_plane_add(size=1)
    o = bpy.context.object
    me = o.data
    import bmesh
    bm = bmesh.new()
    W = 30
    pts = []
    for i in range(41):
        t = i / 40
        a = t * math.pi / 2
        R = 6
        if t == 0:
            pass
        pts.append((None, a))
    bm.free()
    bpy.data.objects.remove(o)
    # simple: big plane floor + big plane back, sweep via bevel
    verts = []
    faces = []
    R = 5.0
    prof = [(-30, 0)] + [(R * math.sin(a), R - R * math.cos(a)) for a in [i * math.pi / 2 / 20 for i in range(21)]]
    prof = [(y - R, z) for (y, z) in [(-30, 0)] + [(R * math.sin(a), R - R * math.cos(a)) for a in [i * math.pi / 2 / 20 for i in range(21)]]]
    prof.append((0, 30))
    for (y, z) in prof:
        verts.append((-W, -y, z))
        verts.append((W, -y, z))
    for i in range(len(prof) - 1):
        faces.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    me = bpy.data.meshes.new('sweep')
    me.from_pydata(verts, [], faces)
    o = bpy.data.objects.new('sweep', me)
    bpy.context.collection.objects.link(o)
    o.location.y = 4
    for p in me.polygons:
        p.use_smooth = True
    o.data.materials.append(mat('sweep', color, rough=rough))
    return o


def area(name, loc, target, size, energy, color='#FFFFFF', shape='RECTANGLE', sy=None):
    l = bpy.data.lights.new(name, 'AREA')
    l.energy = energy
    l.color = srgb(color)[:3]
    l.shape = shape
    l.size = size
    if sy:
        l.size_y = sy
    o = bpy.data.objects.new(name, l)
    bpy.context.collection.objects.link(o)
    o.location = loc
    o.visible_camera = False
    d = Vector(target) - Vector(loc)
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return o


def camera(loc, target, lens=70, shift_y=0.0):
    c = bpy.data.cameras.new('cam')
    c.lens = lens
    c.shift_y = shift_y
    c.dof.use_dof = False
    o = bpy.data.objects.new('cam', c)
    bpy.context.collection.objects.link(o)
    o.location = loc
    d = Vector(target) - Vector(loc)
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = o
    return o


def world(color, strength):
    w = bpy.data.worlds.new('w')
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = srgb(color)
    bg.inputs['Strength'].default_value = strength
    bpy.context.scene.world = w


def render(path, w, h, samples):
    sc = bpy.context.scene
    sc.render.resolution_x = w
    sc.render.resolution_y = h
    sc.render.resolution_percentage = 100
    sc.cycles.samples = samples
    sc.render.image_settings.file_format = 'PNG'
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def catcher(size=40):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, 0))
    f = bpy.context.object
    f.is_shadow_catcher = True
    bpy.context.scene.render.film_transparent = True
    return f
