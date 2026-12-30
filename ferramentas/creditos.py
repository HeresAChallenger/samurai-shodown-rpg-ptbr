"""Rótulos dos créditos da abertura (CHIP00B2.SPR, blocos seguidos a partir de 0xb82)"""
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import numpy as np
from build import tiles,enctile
import extra
extra.L[':']=np.array([[c=='#' for c in r] for r in('......','..##..','..##..','......','..##..','..##..','......')])
if 'Ó' not in extra.L: raise Exception
def aplica(b):
    b=bytearray(b);T=tiles(bytes(b))
    for p,n,(x0,x1),l1,l2 in R2:
        im=np.hstack([T[p+k] for k in range(n)]).copy();v=im[:,x0:x1];cor=np.bincount(v[v>0]).argsort()[::-1];im[:,x0:x1]=0
        M=np.zeros((16,16*n),bool)
        for y,s in((0,l1),(8,l2)):
            w=sum(7 if c!=' ' else 4 for c in s)-1;x=x0+max(0,(x1-x0-w)//2) if y==0 else x1-w-1;assert w<=x1-x0,(s,w,x1-x0)
            if y==0: x=min(x,x1-w-1)
            for c in s:
                if c==' ': x+=4;continue
                M[y:y+7,x:x+6]|=extra.L[c];x+=7
        S=np.zeros_like(M);S[:,1:]|=M[:,:-1];S[1:]|=M[:-1];S[1:,1:]|=M[:-1,:-1]
        o=np.where(M,cor[0],np.where(S,cor[1] if len(cor)>1 else 1,0))
        im[:,x0:x1]=o[:,x0:x1]
        for k in range(n): b[(p+k)*128:(p+k+1)*128]=enctile(im[:,k*16:k*16+16].astype(np.uint8))
    return bytes(b)
R2=[(0xb82,4,(0,64),'OBRA','ORIGINAL:'),(0xb92,6,(0,83),'TRADUÇÃO','EM INGLÊS:'),(0xb9e,5,(0,80),'CÓDIGO DO','PROGRAMA:'),(0xbae,6,(8,86),'NOVOS','GRÁFICOS:')]
if __name__=='__main__':
    from PIL import Image
    F=open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../en/fs/CHIP00B2.SPR','rb').read();A,B=tiles(F),tiles(aplica(F))
    print(np.bincount(np.hstack([A[t] for t in range(0xb82,0xb86)]).ravel()))
    im=np.vstack([np.hstack([X[t] for t in range(a,a+22)]) for X in(A,B) for a in(0xb80,0xb92,0xba8)])
    Image.fromarray(np.minimum(im*40,255).astype(np.uint8)).resize((im.shape[1]*4,im.shape[0]*4),0).save('/tmp/cr2.png')
