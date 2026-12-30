"""Telas cheias (LOGO0*.PRG e BOSS*.PRG): "NOW LOADING" -> "CARREGANDO", texto final, aviso de ficção e tela extra.
Formato: 6 bytes, 2 blocos de paleta, blocos 8x8 (bytes trocados aos pares) e mapa 40x28 no fim do arquivo."""
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import numpy as np,glob,os
from PIL import Image,ImageFont,ImageDraw
from collections import Counter
from aviso import dec,enc
AQUI=os.path.dirname(os.path.abspath(__file__))
troca=lambda b:bytes(b[i^1] for i in range(len(b)))
class Tela:
    def __init__(s,b):
        s.b=bytearray(b);s.m=np.frombuffer(b[-2240:],'>u2').reshape(28,40).astype(int).copy()
    def off(s,t): return 6+((t&0xfff)-0xff)*32
    def bloco(s,t): o=s.off(t);return dec(troca(bytes(s.b[o:o+32])),0)
    def poe(s,t,q): o=s.off(t);s.b[o:o+32]=troca(enc(q.astype(np.uint8)))
    def imagem(s,y0,y1,x0,x1): return np.vstack([np.hstack([s.bloco(s.m[y,x]) for x in range(x0,x1)]) for y in range(y0,y1)])
    def pinta(s,y0,x0,im,sobras=False):
        """troca a área pela imagem, reaproveitando só os blocos que eram exclusivos dela"""
        h,w=im.shape[0]//8,im.shape[1]//8;reg=s.m[y0:y0+h,x0:x0+w];p=reg[0,0]&0xf000;assert (reg&0xf000==p).all()
        fora=Counter(s.m.ravel().tolist())-Counter(reg.ravel().tolist());livres=sorted(set(reg.ravel().tolist())-set(fora))
        if sobras: livres+=[p|t for t in range(0x101,0x2f8) if p|t not in set(s.m.ravel().tolist())]
        ex={s.bloco(t).tobytes():t for t in fora if t&0xf000==p};novo={}
        for y in range(h):
            for x in range(w):
                q=im[y*8:y*8+8,x*8:x*8+8].astype(np.uint8);k=q.tobytes()
                if k in ex: reg[y,x]=ex[k];continue
                if k not in novo: novo[k]=livres.pop(0);s.poe(novo[k],q)
                reg[y,x]=novo[k]
        return len(livres)
    def bytes(s): s.b[-2240:]=s.m.astype('>u2').tobytes();return bytes(s.b)
C='''...#####...
..########.
.####..####
.###....###
####.....#.
###........
###........
###........
###........
###........
####.....#.
.###....###
.####..####
..########.
...#####...'''
R='''########..
#########.
.###..####
.###...###
.###...###
.###...###
.###..###.
.#######..
.######...
.###.###..
.###.###..
.###..###.
.###..####
.###...###
.###....#.'''
EE='''#########
#########
.###....#
.###.....
.###.....
.###..#..
.######..
.######..
.###..#..
.###.....
.###.....
.###.....
.###....#
#########
#########'''
def carregando(b):
    t=Tela(b);fundo=int(np.bincount(t.bloco(0x101).ravel()).argmax())
    im=np.vstack([np.hstack([t.bloco(l+k) for k in range(16)]) for l in(0x102,0x113)]);cor=int(np.bincount(im[im!=fundo]).argmax())
    L=im==cor;cols=L.any(0);seg=[];i=0
    while i<128:
        if cols[i]:
            j=i
            while j<128 and cols[j]: j+=1
            seg.append((i,j));i=j
        else: i+=1
    assert len(seg)==10,seg    # N O W L O A D I N G
    ys=np.nonzero(L.any(1))[0];y0=ys[0];assert ys[-1]-y0==14
    g=dict(zip('NOWL_AD',[L[y0:y0+15,a:b] for a,b in seg[:7]]));g['G']=L[y0:y0+15,seg[9][0]:seg[9][1]]
    for k,s in(('C',C),('R',R),('E',EE)): g[k]=np.array([[c=='#' for c in r] for r in s.split('\n')])
    n=np.full((16,128),fundo,np.uint8);x=0;P='CARREGANDO';tot=sum(g[c].shape[1] for c in P);sob=min(18,128-tot)
    for k,c in enumerate(P):
        q=g[c];v=n[y0:y0+15,x:x+q.shape[1]];v[q]=cor;x+=q.shape[1]+(sob*(k+1)//9-sob*k//9)
    assert x<=128+2
    for r,l in enumerate((0x102,0x113)):
        for k in range(16): t.poe(l+k,n[r*8:r*8+8,k*8:k*8+8])
    return t.bytes()
FIM=['Agora, deixem as lâminas','e descansem. Até o dia em','que, nesta nova paz, o','espírito de um samurai','seja necessário.']
def fim(b):
    from build import G
    t=Tela(b);i=0x101
    for s,n in zip(FIM,(26,25,26,25,16)):
        assert len(s)<=n,s
        g=np.hstack([G[c] for c in s.ljust(n)]);im=np.where(g==6,1,np.where(g>0,5,0)).astype(np.uint8)
        for r in(0,1):
            for k in range(n): t.poe(i,im[r*8:r*8+8,k*8:k*8+8]);i+=1
    return t.bytes()
def letras(s,fonte,tam,lim=110):
    f=ImageFont.truetype(fonte,tam);a=f.getbbox(s);i=Image.new('L',(a[2]+4,tam*2));ImageDraw.Draw(i).text((1,0),s,font=f,fill=255);return np.asarray(i)>lim
def ficcao(b):
    t=Tela(b);im=np.full((64,33*8),15,np.uint8);im[:]=t.imagem(20,28,4,37);im[:]=15
    for n,s in enumerate(('Esta é uma obra de ficção.','Qualquer semelhança com pessoas','ou fatos reais é coincidência.')):
        m=letras(s,FT,12);x=(im.shape[1]-m.shape[1])//2;m=m[:16];im[n*16+4:n*16+4+m.shape[0],x:x+m.shape[1]][m]=6
    s=t.pinta(20,4,im);return t.bytes(),s
FT='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
def extra(b):
    t=Tela(b);prot=os.path.join(AQUI,'ProtestRevolution-Regular.ttf')
    h=t.imagem(21,26,9,32)==2;c=h.any(0);seg=[];i=0
    g={}
    im=np.full((40,23*8),6,np.uint8);m=letras('obrigado por jogar',prot,22,120)
    ys=np.nonzero(m.any(1))[0];m=m[ys[0]:ys[-1]+1];xs=np.nonzero(m.any(0))[0];m=m[:,xs[0]:xs[-1]+1]
    x=(im.shape[1]-m.shape[1])//2;im[8:8+m.shape[0],x:x+m.shape[1]][m]=2;a=t.pinta(21,9,im,True)
    im=np.full((56,17*8),6,np.uint8);m=letras('EXTRA',prot,40,120);ys=np.nonzero(m.any(1))[0];m=m[ys[0]:ys[-1]+1];xs=np.nonzero(m.any(0))[0];m=m[:,xs[0]:xs[-1]+1]
    y,x=16,(im.shape[1]-m.shape[1])//2
    for d in(2,1): im[y+d:y+d+m.shape[0],x+d:x+d+m.shape[1]][m]=1
    im[y:y+m.shape[0],x:x+m.shape[1]][m]=10
    b_=t.pinta(4,5,im,True);return t.bytes(),(a,b_)
def tudo(S):
    r={};rd=lambda f:open(S+'en/fs/'+f,'rb').read()
    for f in [f'BOSS000{c}.PRG' for c in 'ACGHKMNU']+[f'LOGO000{c}.PRG' for c in 'BCGHKNU']: r[f]=carregando(rd(f))
    r['LOGO000E.PRG']=fim(rd('LOGO000E.PRG'));r['LOGO000F.PRG'],s=ficcao(rd('LOGO000F.PRG'));print('sobra ficção',s)
    for f in('LOGO0002.PRG','LOGO000O.PRG'): r[f],s=extra(rd(f));print('sobra extra',s)
    return r
if __name__=='__main__':
    S=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))+'/';r=tudo(S);o=Image.new('L',(330*4,240*2));k=0
    for f in('BOSS000A.PRG','LOGO000H.PRG','LOGO000N.PRG','LOGO000F.PRG','LOGO000O.PRG','LOGO000U.PRG'):
        t=Tela(r[f]);i=Image.fromarray(t.imagem(0,28,0,40)*17);o.paste(i,(k%4*330,k//4*240));k+=1
    t=Tela(r['LOGO000E.PRG']);i=0x101;y=0
    for n in(26,25,26,25,16):
        for q in(0,1):
            o.paste(Image.fromarray(np.hstack([t.bloco(i+z) for z in range(n)])*40),(660,240+y));y+=8;i+=n
    o.save('/tmp/telas.png')
