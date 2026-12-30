"""Rótulos desenhados nos gráficos: abas do menu, elementos, ferreiro"""
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import numpy as np
import build as BD
from build import tiles,enctile,G
L={}
for l in '''A ..##.. ..##.. .####. .#..#. ###### ##..## ##..##
T ###### ###### ..##.. ..##.. ..##.. ..##.. ..##..
Q .####. ##..## ##..## ##..## ##.### ##..## .#####
U ##..## ##..## ##..## ##..## ##..## ###### .####.
E ###### ##.... ##.... #####. ##.... ##.... ######
L ##.... ##.... ##.... ##.... ##.... ##.... ######
M #....# ##..## ###### ###### #.##.# #....# #....#
N ##..## ###.## ###.## ###### ##.### ##.### ##..##
O .####. ##..## ##..## ##..## ##..## ##..## .####.
G .####. ##..## ##.... ##.### ##..## ##..## .#####
R #####. ##..## ##..## #####. ##.##. ##..## ##..##
D #####. ##..## ##..## ##..## ##..## ##..## #####.
I ###### ..##.. ..##.. ..##.. ..##.. ..##.. ######
F ###### ##.... ##.... #####. ##.... ##.... ##....
J ...### ....## ....## ....## ##..## ##..## .####.
B #####. ##..## ##..## #####. ##..## ##..## #####.
C .####. ##..## ##.... ##.... ##.... ##..## .####.
H ##..## ##..## ##..## ###### ##..## ##..## ##..##
P #####. ##..## ##..## #####. ##.... ##.... ##....
S .##### ##.... ##.... .####. ....## ....## #####.
V ##..## ##..## ##..## ##..## .####. .####. ..##..
Y ##..## ##..## ##..## .####. ..##.. ..##.. ..##..
X ##..## ##..## .####. ..##.. .####. ##..## ##..##
Ç .####. ##..## ##.... ##..## .####. ...##. ..##..
Á ...##. ..##.. .####. ##..## ###### ##..## ##..##
Ã .##.#. #.##.. .####. ##..## ###### ##..## ##..##
Ê ..##.. .#..#. ###### ##.... #####. ##.... ######
Í ...##. ..##.. ###### ..##.. ..##.. ..##.. ######
Ô ..##.. .#..#. .####. ##..## ##..## ##..## .####.
Ó ...##. ..##.. .####. ##..## ##..## ##..## .####.
Ú ...##. ..##.. ##..## ##..## ##..## ##..## .####.
. ...... ...... ...... ...... ...... ..##.. ..##..
- ...... ...... ...... .####. ...... ...... ......'''.split('\n'):
    k,*r=l.split();L[k]=np.array([[c=='#' for c in x] for x in r])
def caps(l1,l2,ntiles,fundo):
    im=np.zeros((16,ntiles*16),bool)
    for y,s in((0,l1),(8,l2)):
        w=sum(7 if c!=' ' else 4 for c in s);x=max(0,(ntiles*16-w)//2);assert w<=ntiles*16+1,(s,w)
        for c in s:
            if c==' ':x+=4;continue
            g=L[c];im[y:y+7,x:x+6]|=g[:,:im.shape[1]-x];x+=7
    sh=np.zeros_like(im);sh[:,1:]|=im[:,:-1];sh[1:]|=im[:-1];sh[1:,1:]|=im[:-1,:-1]
    b=np.tile(fundo,(1,ntiles));return np.where(im,6,np.where(sh,1,b)).astype(np.uint8)
P3={'A':'.#. #.# ### #.# #.#','B':'##. #.# ##. #.# ##.','C':'','D':'##. #.# #.# #.# ##.','E':'### #.. ##. #.. ###','F':'### #.. ##. #.. #..','G':'.## #.. #.# #.# .##','I':'# # # # #','L':'#.. #.. #.. #.. ###','N':'#.# ### ### ### #.#','O':'### #.# #.# #.# ###','R':'##. #.# ##. #.# #.#','U':'#.# #.# #.# #.# ###','Z':'### ..# .#. #.. ###'}
def icone(t,s,fundo):
    o=t.copy();o[9:]=np.where(True,fundo[9:],0)
    gs=[np.array([[c=='#' for c in r] for r in P3[c].split()]) for c in s];w=sum(g.shape[1]+1 for g in gs)-1;x=(16-w)//2
    for g in gs:
        h=g.shape[1];o[10:15,x:x+h]=np.where(g,6,o[10:15,x:x+h]);o[15,x:x+h]=np.where(g[4],2,o[15,x:x+h]);x+=h+1
    return o
def pinta(b,i,m):
    for k in range(m.shape[1]//16): b[(i+k)*128:(i+k+1)*128]=enctile(m[:,k*16:k*16+16])
def dlg(s,n,fundo):
    s=s.ljust(n*2);g=np.hstack([G[c] for c in s]);return np.where(g>0,g,np.tile(fundo,(1,n))).astype(np.uint8)
def abas(b,mapa,A,fundos):
    """mapa: {'Itens':(t1,t2),...}; A=máscaras de letra tiradas das abas originais"""
    for s,(ts,x0) in mapa.items():
        n=len(ts);im=np.zeros((16,16*n),bool);x=x0
        for c in s: g=A[c];im[:,x:x+g.shape[1]]|=g;x+=g.shape[1]+1
        sh=np.zeros_like(im);sh[:,1:]=im[:,:-1]
        m=np.where(im,6,np.where(sh,1,np.tile(fundos,(1,n)))).astype(np.uint8);assert x<=16*n+1,(s,x)
        for k,t in enumerate(ts): b[t*128:t*128+128]=enctile(m[:,k*16:k*16+16])
def graficos(S):
    R={};E=S+'en/fs/'
    f=bytearray(open(E+'CHIPF001.SPR','rb').read());F=tiles(bytes(f))
    m=bytearray(open(E+'CHIP1094.SPR','rb').read());M=tiles(bytes(m))
    A={}
    def rec(c,t,a,b): A[c]=np.hstack([F[t],F[t+1]])[:,a:b]==6
    rec('I',0x369,4,5);rec('t',0x369,7,10);rec('e',0x369,11,15);rec('n',0x36f,22,26);rec('s',0x36f,27,31)
    rec('E',0x36d,5,9);rec('p',0x36b,6,10);rec('c',0x36b,16,20);rec('i',0x36b,21,22);rec('a',0x36b,23,27);rec('l',0x36b,29,30)
    rec('O',0x36f,0,5);rec('o',0x36f,17,21)
    q=A['c'].copy();q[11,1:3]=1;q[12,2]=1;q[13,1]=1;A['ç']=q
    q=A['o'].copy();q[3,[1,3]]=1;q[2,[0,2]]=1;q[2,1]=0;q[3]=[1,0,1,0];q[2]=[0,1,0,1];A['õ']=q
    q=A['O'].copy();q[5:7,4]=0;q[7,2:5]=1;q[8:10,4]=1;A['G']=q
    ab=lambda I,Es,Op:{'Itens':(I,4),'Golpes':(Es,2),'Opções':(Op,1)}
    fF=np.stack([np.where((F[t]==6)|(F[t]==1),99,F[t]) for t in range(0x369,0x371)]).min(0);fF[fF==99]=0xd
    tm=(0x88,0x8a,0x90,0x91,0x9d,0x9f,0x166,0x168);fM=np.stack([np.where((M[t]==6)|(M[t]==1),99,M[t]) for t in tm]).min(0);fM[fM==99]=0xd
    abas(f,ab((0x369,0x36a),(0x36b,0x36c),(0x36f,0x370)),A,fF);abas(m,ab((0x88,0x8a),(0x90,0x91),(0x166,0x168)),A,fM)
    z=np.zeros((16,16),np.uint8)
    for t,s in zip(range(0x419,0x420),('FOGO','GELO','AR','RAIO','LUZ','BREU','NADA')): pinta(f,t,icone(F[t],s,z))
    pinta(f,0x414,caps('ELEMENTO','ATUAL',4,z));pinta(f,0x424,caps('GRAU DA','ARMA',3,z));pinta(f,0x42e,caps('GRAU NO','LIMITE',8,z));pinta(f,0x429,dlg('p/ +1',3,z))
    # textos do menu Opções em CHIP1094
    def w(ts,s):
        x=dlg(s,len(ts),fM)
        for k,t in enumerate(ts): m[t*128:t*128+128]=enctile(x[:,k*16:k*16+16])
    w((0x109,0x10b,0x10d,0x10e),'Tesouros');w((0x10a,0x10c,0xa2,0xa4),'Ajustes');w((0x15e,0x15f),'Ráp.');w((0x160,0x161),'Len.');w((0x169,0x16a),'Sair')
    for ts,a,b_ in(((0x12a,0x12b,0x12c),'VELOC.','TEXTO'),((0x12d,0x163,0x164),'VELOC.','LUTA'),(range(0x123,0x129),'COMANDO DOS','GOLPES')):
        x=caps(a,b_,len(ts),fM)
        for k,t in enumerate(ts): m[t*128:t*128+128]=enctile(x[:,k*16:k*16+16])
    # "Required" -> "Custo"
    C=A['O'].copy();C[4:8,4]=0;C[5:9,3:]=0;C[7:9,4]=0;A['C']=C;A['u']=np.hstack([F[0x36d],F[0x36e]])[:,15:18]==6 if 0 else (A['n'][::1]*0)
    u=np.zeros((16,4),bool);u[5:10,0]=1;u[5:11,3]=1;u[10,1:3]=1;A['u']=u
    abas(m,{'Custo':((0xdd,0xe1),4)},A,fM)
    e=M[0xe6].copy();e[:,:6]=fM[:,:6];m[0xe6*128:0xe6*128+128]=enctile(e)
    R['CHIPF001.SPR']=bytes(f);R['CHIP1094.SPR']=bytes(m)
    return R
def fonte(spr):
    """rótulos dentro da própria fonte (CHIP000F)"""
    T_=tiles(bytes(spr));bg=T_[1]
    for t,s in zip(range(2,9),('NADA','FOGO','GELO','AR','RAIO','LUZ','BREU')): pinta(spr,t,icone(T_[t],s,bg))
    pinta(spr,9,caps('ATAQUE','ELEMENTAL',4,bg));pinta(spr,0xd,caps('ELEMENTO','ATUAL',4,bg))
    pinta(spr,0x607,caps('GRAU DA','ARMA',3,bg));pinta(spr,0x60a,caps('GRAU NO','LIMITE',8,bg));pinta(spr,0x612,caps('MUDAR','ELEMENTO',4,bg));pinta(spr,0x616,caps('FORJAR','ARMA',3,bg))
    for t,n,a,b in((0x61a,6,'DESCIDA DAS','TREVAS'),(0x620,6,'LAMENTO DAS','FLORES PÁLIDAS')): pinta(spr,t,caps(a,b,n,bg))
if __name__=='__main__':
    from PIL import Image
    S=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))+'/';R=graficos(S);sp=bytearray(open(S+'en/fs/CHIP000F.SPR','rb').read());fonte(sp)
    a=tiles(R['CHIPF001.SPR']);b=tiles(R['CHIP1094.SPR']);c=tiles(bytes(sp))
    rows=[a[0x366:0x372],a[0x412:0x420],a[0x422:0x436],b[[0x7a,0x80,0x88,0x8a,0x90,0x91,0x9d,0x9f,0x166,0x168]],b[[0x109,0x10b,0x10d,0x10e,0x10a,0x10c,0xa2,0xa4,0x15e,0x15f,0x160,0x161,0x169,0x16a]],b[[0xdd,0xe1,0xe6,0xe7]],c[2:0x11],c[0x606:0x61a],c[0x61a:0x62c],c[0x62c:0x63e],c[0x63e:0x64f],c[0x64f:0x658]]
    im=np.full((len(rows)*18,20*16),9,np.uint8)
    for i,r in enumerate(rows): h=np.hstack(list(r));im[i*18:i*18+16,:h.shape[1]]=h
    Image.fromarray(im*17).resize((im.shape[1]*4,im.shape[0]*4),0).save('/tmp/ex.png')
