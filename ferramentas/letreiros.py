"""Letreiros a pincel da introdução. Desenhos em CHIP00B2.SPR, posições em FOPD3200.PRG.
Fonte: Protest Revolution (licença livre OFL, github.com/google/fonts)."""
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from spr import tiles
from build import enctile
R5=[1,2,3,4,5]
# início, formato, fim, linhas por coluna, origem na tela, bloco vazio, rampa fundo..tinta, textos (texto, centro x, centro y, largura máx, altura máx)
CARD={
'KILL':(0xfd4,'b',0x1089,13,(40,25),1,[5,6,7,8,9],[('MATAR',152,107,205,80)]),
'OR':(0x108e,'3',0x1199,9,(16,34),0x5b,R5,[('OU',126,104,84,74)]),
'BE':(0x119e,'b',0x122d,12,(64,33),0x5b,[1,11,9,12,10],[('SER',160,78,64,36),('MORTO!',160,128,176,44)]),
'CALM':(0x1232,'3',0x1403,12,(48,33),0x5b,R5,[('Acalme o',152,53,180,36),('corpo',152,113,90,40),('e a mente...',152,174,196,34)]),
'FOLLOW':(0x1408,'w',0x153e,12,(48,33),0x5b,R5,[('Siga',152,55,80,42),('o seu',152,112,92,32),('caminho...',152,172,168,40)]),
'DESTINY':(0x1542,'3',0x17df,14,(24,22),0x5b,R5,[('pois o',152,48,92,32),('DESTINO',152,112,186,46),('O AGUARDA!',152,176,236,46)])}
def le(b,o,f,fim):
    r=[];k=0
    while o<fim:
        if f=='b': p,s=o,1
        elif f=='w': p,s=o,2
        else: p,s=o+k%2,3
        if o+s>fim: break
        r.append((p,b[p] if f=='b' else b[p]<<8|b[p+1]));o+=s;k+=1
    return r
F=__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'ProtestRevolution-Regular.ttf')
def texto(im,s,cx,cy,W,H):
    K=6;ft=ImageFont.truetype(F,60*K);x0,y0,x1,y1=ft.getbbox(s);q=Image.new('L',(x1-x0,y1-y0));ImageDraw.Draw(q).text((-x0,-y0),s,font=ft,fill=255)
    z=min(W/q.width,H/q.height);sx=min(z*1.12,W/q.width);w,h=round(q.width*sx),round(q.height*z);q=q.resize((w,h),Image.LANCZOS)
    a=np.asarray(q);y,x=round(cy-h/2),round(cx-w/2);im[y:y+h,x:x+w]=np.maximum(im[y:y+h,x:x+w],a)
def aplica(spr,fop):
    spr=bytearray(spr);fop=bytearray(fop);info={}
    for n,(o,f,fim,L,(X,Y),vz,R,T) in CARD.items():
        cel=le(fop,o,f,fim);im=np.zeros((256,320),np.uint8)
        for t in T: texto(im,*t)
        lv=np.array(R,np.uint8)[np.clip((im.astype(int)*5)//256,0,4)]
        livres=sorted({v for _,v in cel if v!=vz and not (0x79<=v<=0x80 or 0x252<=v<=0x259)});novos={};cob=np.zeros_like(im,bool);total=len(livres)
        for k,(p,v) in enumerate(cel):
            x,y=X+16*(k//L),Y+16*(k%L);q=lv[y:y+16,x:x+16];cob[y:y+16,x:x+16]=True
            if q.shape!=(16,16) or (q==R[0]).all(): t=vz
            else:
                c=q.tobytes()
                if c not in novos:
                    assert livres,(n,'faltam blocos');novos[c]=livres.pop(0);spr[novos[c]*128:novos[c]*128+128]=enctile(q)
                t=novos[c]
            if f=='b': assert t<255;fop[p]=t
            else: fop[p]=t>>8;fop[p+1]=t&255
        assert not (im[~cob]>50).any(),(n,'texto fora da grade')
        info[n]=(len(novos),total)
    # reticências ao lado de OU: 4 colunas x 2 linhas, em duas cópias
    im=np.zeros((256,320),np.uint8);texto(im,'...',204,130,52,15);lv=np.array(R5,np.uint8)[np.clip((im.astype(int)*5)//256,0,4)]
    for a in (0x79,0x252):
        for k in range(8): x,y=176+k//2*16,114+k%2*16;spr[(a+k)*128:(a+k+1)*128]=enctile(lv[y:y+16,x:x+16])
    return bytes(spr),bytes(fop),info
