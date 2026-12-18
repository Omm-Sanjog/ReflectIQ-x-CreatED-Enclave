import cv2, numpy as np, sys
from PIL import Image
def bloom(src, dst, thr=200, strength=0.55):
    im=cv2.imread(src, cv2.IMREAD_UNCHANGED)
    if im.shape[2]==4: im=im[:,:,:3]
    small=cv2.resize(im,(im.shape[1]//4,im.shape[0]//4),interpolation=cv2.INTER_AREA)
    hi=cv2.threshold(cv2.cvtColor(small,cv2.COLOR_BGR2GRAY),thr,255,cv2.THRESH_TOZERO)[1]
    mask=(hi>0).astype(np.uint8)
    b=small*mask[:,:,None]
    g=cv2.GaussianBlur(b,(0,0),12)+cv2.GaussianBlur(b,(0,0),30)//2
    g=cv2.resize(g,(im.shape[1],im.shape[0]),interpolation=cv2.INTER_LINEAR)
    out=cv2.addWeighted(im,1.0,g,strength,0)
    cv2.imwrite(dst,out,[cv2.IMWRITE_JPEG_QUALITY,92])
def comp(src,dst,bg):
    im=Image.open(src).convert('RGBA'); b=Image.new('RGBA',im.size,bg); b.alpha_composite(im)
    b.convert('RGB').save(dst,quality=92)
if __name__=='__main__':
    import os
    here=os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(here,'out'))
    out=os.path.join(here,'out','final')+os.sep; os.makedirs(out,exist_ok=True)
    for n in ['hero','exploded','cutaway']:
        if os.path.exists(f'{n}_final.png'):
            comp(f'{n}_final.png', out+f'{n}_l.jpg', '#F1EBE3')
            comp(f'{n}_final.png', out+f'{n}_d.jpg', '#25211C')
    for n in ['night','tops']:
        if os.path.exists(f'{n}_final.png'):
            bloom(f'{n}_final.png', out+f'{n}.jpg')
