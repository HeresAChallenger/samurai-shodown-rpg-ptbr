"""Rótulos desenhados em CHIPF001.SPR: capítulos, tipo de comando, sair/continuar (colunas de 2 blocos, 9 colunas)"""
import sys,os;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import numpy as np
from scipy import ndimage as nd
from build import tiles,enctile
from telas import letras
from extra import L as L6
AQUI=os.path.dirname(os.path.abspath(__file__))
def rot(M,faixas):
    """M: máscara 32xW das letras; faixas: [(y0,y1)] de cada linha de texto. Miolo roxo, contorno do amarelo ao vermelho, sombra preta"""
    H,W=M.shape;o=np.zeros((H,W),np.uint8)
    anel=nd.binary_dilation(M,np.ones((3,3)))&~M;tudo=M|anel
    s=tudo.copy();s[1:,1:]|=tudo[:-1,:-1];s[1:]|=tudo[:-1];s[:,1:]|=tudo[:,:-1]
    if faixas[-1][1]-faixas[-1][0]>12: s[2:,2:]|=tudo[:-2,:-2]
    o[s]=15
    for a,b in faixas:
        for y in range(max(0,a-1),min(H,b+2)):
            t=(y-a)/max(1,b-a);cor=2 if t<.05 else 3 if t<.35 else 4 if t<.65 else 5 if t<.95 else 6
            o[y][anel[y]]=cor
            fill=11 if t<.25 else 12 if t<.7 else 13 if t<.95 else 14
            o[y][M[y]]=fill
    return o
def g5(c):
    if c=='I': return np.ones((7,2),bool)
    g=L6[c]
    if c=='T': return np.array([[1,1,1,1,1,1]]*2+[[0,0,1,1,0,0]]*5,bool)
    if c=='N': return np.array([[k=='#' for k in r] for r in ('##..##','###.##','###.##','######','##.###','##.###','##..##')])
    if c=='M': return np.array([[k=='#' for k in r] for r in ('##...##','###.###','#######','##.#.##','##...##','##...##','##...##')])
    return np.delete(g,2,1)
def linha(M,s,y,larg):
    ws=[3 if c==' ' else g5(c).shape[1] for c in s];w=sum(ws)+len(s)-1;x=max(1,(larg-w)//2+1);assert x+w<=larg+2,(s,w)
    for c,k in zip(s,ws):
        if c!=' ': M[y:y+7,x:x+k]|=g5(c)
        x+=k+1
def aplica(b):
    b=bytearray(b);F=tiles(bytes(b))
    le=lambda p,n=9:np.vstack([np.hstack([F[p+2*c+r] for c in range(n)]) for r in(0,1)])
    def poe(p,im):
        for c in range(im.shape[1]//16):
            for r in(0,1): t=p+2*c+r;b[t*128:t*128+128]=enctile(im[r*16:r*16+16,c*16:c*16+16])
    for p,a,c in((0x3e4,'DESCIDA DAS','TREVAS'),(0x3f6,'LAMENTO DAS','FLORES PÁLIDAS')):
        o=le(p);n=o.copy();lim=86 if p==0x3e4 else 88;n[:,:lim]=0
        M=np.zeros((32,lim),bool);linha(M,a,4,lim-2);linha(M,c,14,lim-2);n[:,:lim]=rot(M,[(4,10),(14,20)]);poe(p,n)
    for p,s in((0x380,'MODO LUTA'),(0x392,'MODO MENU')):
        for tam in range(40,16,-1):
            m=letras(s,AQUI+'/ProtestRevolution-Regular.ttf',tam,120);ys=np.nonzero(m.any(1))[0];xs=np.nonzero(m.any(0))[0];m=m[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]
            if m.shape[0]<=20 and m.shape[1]<=138: break
        M=np.zeros((32,144),bool);y=3+(20-m.shape[0])//2;x=2;M[y:y+m.shape[0],x:x+m.shape[1]]=m;poe(p,rot(M,[(y,y+m.shape[0]-1)]))
    # letras finas "Sair ao Título" (4 blocos) e "Continuar" (3 blocos)
    q=np.hstack([F[t] for t in range(0x379,0x380)])==6;y0=4
    c=q[4:12].any(0);seg=[];x=0
    while x<c.size:
        if c[x]:
            k=x
            while k<c.size and c[k]: k+=1
            seg.append(q[4:12,x:k]);x=k
        else: x+=1
    assert len(seg)==19,len(seg)     # Q u i t t o T i t l e C o n t i n u e
    G=dict(zip('Q_i__oT_tleC__',seg));G['n']=seg[13];G['u']=seg[17]
    mk=lambda s:np.array([[c=='#' for c in r] for r in s.split()])
    G['S']=mk('.##. #..# #... .##. ...# ...# #..# .##.');G['a']=mk('.... .... .##. ...# .### #..# #..# .###');G['r']=mk('... ... #.# ##. #.. #.. #.. #..');G['í']=mk('.# #. .. #. #. #. #. #.')
    def fina(s,p,n):
        im=np.zeros((16,16*n),bool);x=2
        for c in s:
            if c==' ': x+=3;continue
            g=G[c];im[4:12,x:x+g.shape[1]]|=g;x+=g.shape[1]+1
        assert x<=16*n,(s,x);sh=np.zeros_like(im);sh[:,1:]=im[:,:-1];o=np.where(im,6,np.where(sh,1,0)).astype(np.uint8)
        for k in range(n): b[(p+k)*128:(p+k+1)*128]=enctile(o[:,k*16:k*16+16])
    fina('Sair ao Título',0x379,4);fina('Continuar',0x37d,3)
    return bytes(b)
if __name__=='__main__':
    from PIL import Image
    F=tiles(aplica(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../en/fs/CHIPF001.SPR','rb').read()))
    g=lambda b,n=9:np.vstack([np.hstack([F[b+2*c+r] for c in range(n)]) for r in(0,1)])
    I=[g(b) for b in(0x3e4,0x3f6,0x380,0x392)];q=np.pad(np.hstack([F[t] for t in range(0x379,0x380)]),((0,0),(0,176)))
    im=np.vstack([np.hstack(I[:2]),np.hstack(I[2:]),q])
    P=[(0,120,60),(255,255,255),(255,255,82),(255,198,0),(255,165,0),(255,125,0),(255,85,0),(246,76,0),(0,0,200),(0,0,200),(0,0,200),(106,85,148),(90,60,123),(65,28,90),(41,4,65),(0,4,0)]
    Image.fromarray(np.array(P,np.uint8)[im]).resize((288*5,im.shape[0]*5),0).save('/tmp/ct.png')
