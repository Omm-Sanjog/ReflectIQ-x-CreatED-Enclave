import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene import *
shot, q = sys.argv[-2], sys.argv[-1]
reset()
R = {'preview':(0.45,24), 'final':(0.8,56)}[q]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
os.makedirs(OUT, exist_ok=True)
def go(name,w,h,s=None): render(os.path.join(OUT, f'{name}_{q}.png'), int(w*R[0]), int(h*R[0]), s or R[1])

if shot=='hero':
    o=build('Design_2_PORTAL', 0.0, parts=False)
    imp('Rocker_KCD11', mat('rk','#141414',0.4))
    catcher(); world('#FFFFFF',0.15)
    area('key', (-1.6,-1.8,2.2),(0,0,0.2),2.0,180)
    area('fill',(2.2,-1.2,0.9),(0,0,0.2),2.5,60,'#FFF4EA')
    area('rim',(0.6,2.4,1.6),(0,0,0.3),1.5,160)
    area('top',(0,0,3.0),(0,0,0),1.5,80)
    camera((1.45,-2.85,1.75),(0.0,0.05,0.14),lens=75)
    go('hero',1800,1350)

if shot=='night':
    o=build('Design_2_PORTAL', glow=9.0, parts=True, leds=8.0)
    bpy.ops.mesh.primitive_plane_add(size=40)
    bpy.context.object.data.materials.append(mat('fl','#0E0E0F',rough=0.22))
    world('#0A0A0C',0.05)
    area('rimL',(-1.6,1.4,0.5),(0,0,0.15),0.8,10,'#FF9A50')
    area('front',(0.6,-2.4,0.5),(0,0,0.12),1.6,14,'#FFD8B0')
    area('kick',(-2.2,-1.6,0.7),(0,0,0.15),1.8,35,'#FFE6CC')
    for ob in bpy.data.objects:
        if ob.type=='LIGHT': ob.visible_glossy=False
    camera((1.2,-2.6,2.1),(0.0,0.05,0.15),lens=70)
    go('night',1600,1600)

if shot=='exploded':
    ex={'body':0,'lipo':0,'pcb':42,'ring':78,'acrylic':112,'bezel':140}
    o=build('Design_2_PORTAL', 0.0, explode=ex, parts=True)
    catcher(); world('#FFFFFF',0.18)
    area('key',(-1.8,-2.0,3.2),(0,0,0.8),2.4,260)
    area('fill',(2.4,-1.4,1.4),(0,0,0.8),2.5,90,'#FFF4EA')
    area('rim',(0.6,2.6,2.6),(0,0,0.9),1.5,200)
    camera((1.9,-3.6,2.7),(0.0,0.0,0.9),lens=62)
    go('exploded',1400,1600)

if shot=='cutaway':
    o=build('Design_2_PORTAL', glow=0.0, parts=True, leds=0.0)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0.5,-0.5,0.5))
    cut=bpy.context.object; cut.scale=(1.0,1.0,1.2); cut.location=(0.5,-0.5,0.4); cut.hide_render=True; cut.display_type='WIRE'
    for k in ('body','bezel','acrylic'):
        for ob in o[k]:
            m=ob.modifiers.new('cut','BOOLEAN'); m.operation='DIFFERENCE'; m.object=cut; m.solver='EXACT'
    catcher(); world('#FFFFFF',0.15)
    area('key',(-1.4,-2.2,2.4),(0,0,0.2),2.0,200)
    area('fill',(2.4,-0.8,1.2),(0,0,0.2),2.5,80,'#FFF4EA')
    area('rim',(0.6,2.4,1.8),(0,0,0.3),1.5,140)
    area('top',(0.3,-0.3,2.6),(0,0,0),1.0,60)
    camera((2.2,-2.6,1.7),(0.05,-0.05,0.18),lens=70)
    go('cutaway',1800,1350)

if shot=='tops':
    materials()
    for i,d in enumerate(['Design_1_CIRCUIT','Design_2_PORTAL','Design_3_LOGO_ONLY']):
        a=acrylic(d, 6.0, z_off=-37.3, loc=((i-1)*0.9,0))
    bpy.ops.mesh.primitive_plane_add(size=40)
    bpy.context.object.data.materials.append(mat('fl','#0E0E0F',rough=0.3))
    world('#0A0A0C',0.05)
    area('soft',(0,-2,3),(0,0,0),3,30,'#FFE6CC')
    camera((0,-2.2,3.2),(0,0.02,0),lens=50)
    go('tops',1800,1100)
