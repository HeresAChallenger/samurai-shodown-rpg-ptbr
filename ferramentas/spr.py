import sys
from PIL import Image,ImageDraw
import numpy as np
def tiles(b):
    # Neo Geo CD sprite: 128 bytes/tile, 4 blocks 8x8 (TR,BR,TL,BL), 4 bytes per row
    n=len(b)//128;a=np.frombuffer(b[:n*128],np.uint8).reshape(n,4,8,4)
    bits=np.unpackbits(a[...,None],axis=-1,bitorder='little') # n,4,8,4,8
    o=[1,0,3,2]
    v=sum(bits[:,:,:,o[p],:].astype(np.uint8)<<p for p in range(4)) # guess
    out=np.zeros((n,16,16),np.uint8)
    for k,(y,x) in enumerate([(0,8),(8,8),(0,0),(8,0)]): out[:,y:y+8,x:x+8]=v[:,k]
    return out
def sheet(t,path,start=0,cols=32,scale=2,label=0,pal=None):
    r=(len(t)+cols-1)//cols
    im=np.zeros((r*18,cols*18),np.uint8)
    for i,g in enumerate(t):
        y,x=divmod(i,cols);im[y*18:y*18+16,x*18:x*18+16]=g*17
    I=Image.fromarray(im).resize((cols*18*scale,r*18*scale),0)
    I2=Image.new('L',(I.width+60,I.height));I2.paste(I,(60,0));d=ImageDraw.Draw(I2)
    for y in range(r): d.text((2,y*18*scale+8),hex(label+start+y*cols),fill=255)
    I2.save(path)
if __name__=='__main__':
    t=tiles(open(sys.argv[1],'rb').read());s=int(sys.argv[3],0);n=int(sys.argv[4],0)
    print(len(t));sheet(t[s:s+n],sys.argv[2],s)
