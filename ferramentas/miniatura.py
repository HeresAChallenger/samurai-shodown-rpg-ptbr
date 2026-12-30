"""Miniatura do logotipo na tela de carregamento do console (TITLE_U/E/J.SYS): 45 paletas + 45 blocos 16x16 (9x5)"""
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import numpy as np
from build import tiles,enctile
L={'C':'.####. ###### ##..## ##.... ##.... ##.... ##.... ##..## ###### .####.',
'O':'.####. ###### ##..## ##..## ##..## ##..## ##..## ##..## ###### .####.',
'N':'##..## ###.## ###.## ###### ###### ##.### ##.### ##..## ##..## ##..##',
'T':'###### ###### ..##.. ..##.. ..##.. ..##.. ..##.. ..##.. ..##.. ..##..',
'S':'.####. ###### ##..## ###... .####. ...### ....## ##..## ###### .####.',
'D':'#####. ###### ##..## ##..## ##..## ##..## ##..## ##..## ###### #####.'}
# cor por linha (paleta principal, paleta dos blocos 19 e 20)
GR=[(9,4),(8,5),(8,5),(7,6),(7,6),(6,7),(5,7),(4,8),(4,8),(3,9)]
def aplica(b):
    T=tiles(b[1440:]);im=np.vstack([np.hstack([T[y*9+x] for x in range(9)]) for y in range(5)]).copy();v=im.copy()
    p2=lambda x:16<=x<48
    im[32:42,42:113]=15
    M=np.zeros((12,144),bool);x=43
    for c in 'CONTOS DO':
        if c==' ': x+=7;continue
        g=np.array([[k=='#' for k in r] for r in L[c].split()]);M[0:10,x:x+6]|=g;x+=8
    for y in range(12):
        for X in range(144):
            if M[y,X]: im[32+y,X]=GR[y][1 if p2(X) else 0]
            elif X and ((y and M[y-1,X-1]) or M[y,X-1]) and y<11: im[32+y,X]=14 if p2(X) else 12
    im[42:]=v[42:]
    o=bytearray(b)
    for y in range(5):
        for X in range(9): o[1440+(y*9+X)*128:1440+(y*9+X+1)*128]=enctile(im[y*16:y*16+16,X*16:X*16+16])
    return bytes(o)
if __name__=='__main__':
    from PIL import Image
    t=aplica(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../en/fs/TITLE_U.SYS','rb').read());T=tiles(t[1440:]);im=np.zeros((80,144,3),np.uint8)
    for k in range(45):
        p=[[((((w>>s)&15)<<1)|((w>>b)&1))*8 for s,b in((8,14),(4,13),(0,12))] for w in(int.from_bytes(t[k*32+j:k*32+j+2],'big') for j in range(0,32,2))]
        y,x=divmod(k,9);im[y*16:y*16+16,x*16:x*16+16]=np.array(p,np.uint8)[T[k]]
    Image.fromarray(im).resize((576,320),0).save('/tmp/mini.png')
