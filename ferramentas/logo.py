"""Logotipo do título: troca TALES OF THE por CONTOS DO na camada do CHIP00B2.SPR"""
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
from spr import tiles
from build import enctile
BASE=[0x432,0x438,0x43d,0x442,0x447,0x44c,0x451,0x456,0x45b,0x460]  # colunas x=76.. de 16 px, linha y=72..
# contornos: lista de traços (pontos em px, largura) numa caixa 14x17
S={
'C':[[(12.2,5.5,4),(10.5,2.6,4.6),(6.5,2.4,5),(3.6,6,5.4),(3.2,10.5,5.4),(5.6,14.2,5),(9.6,14.6,4.6),(12.6,12.2,3.4)]],
'O':[[(7,2.4,4.8),(3.6,5,5),(2.9,9.5,5.2),(4.6,13.6,5),(7.8,14.8,4.6),(11,12.6,5),(11.8,8,5.2),(10.4,4,5),(7,2.4,4.8)]],
'N':[[(2.6,1.6,4),(3.2,8,5),(2.6,15.6,4.6)],[(3,2.6,4.6),(7.4,8.6,5),(11.4,14.6,4.6)],[(12.4,.8,3.6),(11.4,8,4.8),(11.8,15.4,4.2)]],
'T':[[(.6,3.6,2.4),(4,3.4,4.6),(10,2.8,4.8),(14,1.4,2.6)],[(7.6,3,5),(7.4,9,5.4),(5.8,15.4,5)]],
'S':[[(12.4,3.6,3.4),(8.6,2.4,4.6),(4.2,3.6,4.8),(3.8,6.6,4.8),(8,8.6,4.8),(10.8,11.2,4.8),(8.6,14.4,4.8),(4.6,14.8,4.6),(1,13,3)]],
'D':[[(3.4,1.4,4.6),(3.6,8,5.2),(2.8,15.4,4.6)],[(1,2.4,3),(6,2.4,4.8),(10.4,5,5),(11.4,9,5.2),(8.4,13.2,5),(2.4,15,4.4)]]}
def letra(c,w,h):
    K=16;im=Image.new('L',(20*K,24*K));d=ImageDraw.Draw(im)
    sx,sy=w/14.5,h/17
    for tr in S[c]:
        for (x0,y0,a),(x1,y1,b) in zip(tr,tr[1:]):
            for i in range(25):
                t=i/24;x=(x0+(x1-x0)*t)*sx+2;y=(y0+(y1-y0)*t)*sy+2;r=(a+(b-a)*t)/2*min(1,(sx+sy)/2)*.92
                d.polygon([((x+r*u)*K,(y+r*v)*K) for u,v in((-.9,-.5),(-.2,-1),(.8,-.75),(1,.3),(.35,1),(-.75,.8))],fill=255)
    return np.asarray(im.resize((20,24),Image.BOX))>120
def camada(t): return np.concatenate([np.concatenate([t[b+k] for k in range(4)],0) for b in BASE],1)
def novo_logo(g):
    g=g.copy();H,W=g.shape
    v=lambda y,x:g[y,x]
    BR,PR,GR,RX,CL=CORES
    fill=~np.isin(g,[0,PR,GR,RX,BR])
    lb,n=nd.label(fill);keep=np.zeros_like(fill)
    for i,s in enumerate(nd.find_objects(lb)):
        if s[0].stop>34: keep|=lb==i+1
    keep|=False
    cheio=np.ones((3,3),bool);cruz=nd.generate_binary_structure(2,1)
    k1=nd.binary_dilation(keep,cheio);k2=nd.binary_dilation(k1,cheio)
    zona=np.zeros_like(keep);zona[:27]=True;zona&=~k2
    # texto
    T=np.zeros_like(keep);x=XI
    for c,w,h,y in PAL:
        if c==' ': x+=w;continue
        m=letra(c,w,h);yy=y-2;xx=x-2
        T[yy:yy+24,xx:xx+20]|=m[:H-yy,:min(20,W-xx)];x+=w+1
        LET.append((m,yy,xx))
    out=g.copy();out[zona]=0
    w=nd.binary_dilation(T,cheio);b=nd.binary_dilation(w,cruz)
    sh=np.zeros_like(b)
    for d in range(1,6): sh|=np.roll(np.roll(b,d,1),d*2//3,0)
    # vão entre o texto e BUSHIDO: preto e roxo
    for X in range(W):
        ys=np.nonzero(b[:,X])[0]
        if len(ys): sh[ys.max():27,X]=True
    out[sh&zona]=RX
    out[nd.binary_dilation(k2&(np.arange(H)[:,None]<27),cruz)&zona&sh]=PR
    out[nd.binary_dilation(k2,cruz)&zona]=PR
    resto=k2&~k1&np.isin(out,range(2,12));out[resto]=PR
    out[b&~k1]=PR
    # contorno de BUSHIDO intacto; texto por cima só fora dele
    out[w&~k1]=BR
    for y in range(H):
        for X in np.nonzero(T[y]&~k1[y])[0]: out[y,X]=GRAD(y,X)
    # separa letras vizinhas com filete claro
    for m,yy,xx in LET:
        mm=np.zeros_like(T);h=min(24,H-yy);q=min(20,W-xx);mm[yy:yy+h,xx:xx+q]=m[:h,:q]
        e=nd.binary_dilation(mm,cruz)&~mm&T&~k1
        out[e]=BR
    return out
LET=[];XI=13
PAL=[('C',14,17,4),('O',14,16,5),('N',14,17,4),('T',14,17,4),('O',14,16,5),('S',13,17,4),(' ',9,0,0),('D',14,17,4),('O',14,16,5)]
CORES=(1,15,14,12,13)
_G={7:(8,7),8:(7,8),11:(7,6),12:(6,7),15:(6,5),16:(5,6),18:(5,4),19:(4,5),21:(4,3),22:(3,4)}
def GRAD(y,x):
    if y in _G: return _G[y][x%2]
    return 8 if y<7 else 7 if y<11 else 6 if y<15 else 5 if y<18 else 4 if y<21 else 3
def aplica(b):
    b=bytearray(b);g=novo_logo(camada(tiles(bytes(b))))
    for i,c in enumerate(BASE):
        for k in range(4): b[(c+k)*128:(c+k+1)*128]=enctile(g[k*16:k*16+16,i*16:i*16+16])
    return bytes(b),g
