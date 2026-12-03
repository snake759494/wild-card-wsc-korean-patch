import numpy as np
from PIL import Image, ImageDraw, ImageFont
def render(ch, fontpath, size, dy=0, thr=(150,70), w=11, h=12, boldx=False):
    f=ImageFont.truetype(fontpath,size)
    im=Image.new('L',(32,32),0); dr=ImageDraw.Draw(im)
    bb=dr.textbbox((0,0),ch,font=f)
    cw=bb[2]-bb[0]; chh=bb[3]-bb[1]
    x=8+(w-cw)//2-bb[0]; y=8+dy-bb[1]+(h-chh)//2
    dr.text((x,y),ch,font=f,fill=255)
    a=np.asarray(im).astype(int)[8:8+h+1,8:8+w+1]
    g=np.zeros((14,16),int)
    sub=np.where(a>=thr[0],1,np.where(a>=thr[1],2,0))
    g[1:1+sub.shape[0],1:1+sub.shape[1]]=sub[:13,:15]
    # outline
    core=g>0
    out=np.zeros_like(core)
    for dy_ in (-1,0,1):
        for dx in (-1,0,1):
            out|=np.roll(np.roll(core,dy_,0),dx,1)
    g[(out)&(~core)]=3
    return g
def show(rows, fn, Z=3):
    W=max(len(r) for r in rows)
    im=Image.new('RGB',(W*12*Z+8,len(rows)*14*Z+8),(255,255,255))
    px=im.load()
    pal={0:(255,255,255),1:(0,0,0),2:(136,136,136),3:(255,255,255)}
    for ry,r in enumerate(rows):
        for i,g in enumerate(r):
            for y in range(14):
                for x in range(16):
                    if x>=12 and g[y][x]==0: continue
                    c=pal[g[y][x]]
                    if c==(255,255,255): continue
                    for zy in range(Z):
                        for zx in range(Z):
                            X=4+(i*12+x)*Z+zx; Y=4+(ry*14+y)*Z+zy
                            if X<im.width and Y<im.height: px[X,Y]=c
    im.save(fn)
def render_box(ch, fontpath, size=11, thr=(150,70), box=(1,11,1,11)):
    """원본 글리프 실측 박스(행1~11, 열1~11)에 맞춰 고정 기준선으로 그린다."""
    f=ImageFont.truetype(fontpath,size)
    im=Image.new('L',(40,40),0); ImageDraw.Draw(im).text((8,8),ch,font=f,fill=255)
    a=np.asarray(im).astype(int)
    ink=a>=thr[1]
    g=np.zeros((14,16),int)
    if not ink.any(): return g
    xs=np.where(ink.any(0))[0]; ys=np.where(ink.any(1))[0]
    ox=int(round((xs[0]+xs[-1])/2-(box[2]+box[3])/2))
    oy=8
    if ys[0]-oy<box[0]: oy=ys[0]-box[0]
    if ys[-1]-oy>box[1]: oy=ys[-1]-box[1]
    sub=np.where(a>=thr[0],1,np.where(a>=thr[1],2,0))
    for y in range(box[0],box[1]+1):
        for x in range(box[2],box[3]+1):
            g[y][x]=sub[y+oy][x+ox]
    core=g>0
    out=np.zeros_like(core)
    for dy_ in (-1,0,1):
        for dx_ in (-1,0,1):
            out|=np.roll(np.roll(core,dy_,0),dx_,1)
    g[(out)&(~core)]=3
    return g
