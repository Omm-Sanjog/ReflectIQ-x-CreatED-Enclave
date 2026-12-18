"""Rasterise the acrylic artwork (front-view SVGs) into textures for the Blender scene.
Run once before shots.py:  python make_textures.py   (needs: pip install cairosvg)"""
import os, glob, cairosvg
here = os.path.dirname(os.path.abspath(__file__))
root = os.path.abspath(os.path.join(here, '..', '..'))
os.makedirs(os.path.join(here, 'textures'), exist_ok=True)
for f in glob.glob(os.path.join(root, 'Archive', 'Laser_Cut_Previews', 'Design_*', '*front_view.svg')):
    name = os.path.basename(os.path.dirname(f))
    cairosvg.svg2png(url=f, write_to=os.path.join(here, 'textures', name + '.png'),
                     output_width=2048, output_height=2048, background_color='white')
    print('texture:', name)
