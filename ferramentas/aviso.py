"""Aviso da primeira tela (LOGO_U/E/J.PRG): 26x5 blocos de 8x8 a partir do bloco 0x273; letras do SFIX0000.FIX"""
import numpy as np
T0=0x26+(0x273-0x100)*32
def dec(b,o):
    a=np.frombuffer(b[o:o+32],np.uint8).reshape(4,8);q=np.zeros((8,8),np.uint8)
    for c,x in ((0,4),(1,6),(2,0),(3,2)): q[:,x]=a[c]&15;q[:,x+1]=a[c]>>4
    return q
def enc(q): return b''.join(bytes(q[:,x]|q[:,x+1]<<4) for x in (4,6,0,2))
AC={'~':['.66..6..','6cc66c..'],"'":['...66...','..66c...']}
CED=['...66c..','..66c...']
LINHAS=['ESTA TRADUÇÃO É GRATUITA.','NÃO VENDA, NÃO ALUGUE','NEM FABRIQUE REPRODUÇÕES','DESTE JOGO TRADUZIDO.']
DE={'Ã':('A','~'),'Õ':('O','~'),'É':('E',"'"),'Ç':('C',',')}
def px(l): return np.array([[0 if c=='.' else int(c,16) for c in r] for r in l],np.uint8)
def aplica(logo,sfix):
    def g(c):
        if c==' ': return np.zeros((8,8),np.uint8)
        if c.isalpha(): q=dec(sfix,(21*64+1+ord(c)-65)*32)
        else: q=px(['........']*5+(['..66....','..66c...','...cc...'] if c=='.' else ['..66....','...6c...','..6c....']))
        return np.where(q==0,0,np.where(q==15,12,6)).astype(np.uint8)
    im=np.zeros((40,208),np.uint8)
    for n,s in enumerate(LINHAS):
        y=2+n*10;x=(208-8*len(s))//2
        for c in s:
            b,a=DE.get(c,(c,None));m=g(b)
            def poe(y0,q):
                v=im[y0:y0+q.shape[0],x:x+8];v[q>0]=q[:v.shape[0]][q[:v.shape[0]]>0]
            poe(y,m)
            if a in AC: poe(y-2,px(AC[a]))
            if a==',': poe(y+7,px(CED[:1]))
            x+=8
    b=bytearray(logo);im=np.where(im==0,15,im).astype(np.uint8)
    for r in range(5):
        for c in range(26): o=T0+(r*26+c)*32;e=enc(im[r*8:r*8+8,c*8:c*8+8]);b[o:o+32]=bytes(e[i^1] for i in range(32)) # bytes trocados aos pares
    return bytes(b)
