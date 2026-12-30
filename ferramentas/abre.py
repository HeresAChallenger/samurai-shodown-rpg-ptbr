"""Telas iniciais: introdução (CHIP00B2.SPR, linhas de blocos seguidos, 2 letras por bloco) e menu do título (ASCII em PROG.PRG)"""
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import numpy as np,struct
from build import tiles,enctile,G
L=[(0xbbc,14,'1788. O xogunato Tokugawa'),(0xbca,15,'governava um país em paz,'),(0xbd9,12,'e o código do Bushido'),(0xbe5,15,'ainda não virara história.'),
(0xbf4,15,'Mas forças sombrias criaram'),(0xc03,16,'criaturas misteriosas...'),(0xc13,14,'Porém, alguns guerreiros'),(0x2129,13,'pegaram em armas contra'),
(0x2136,14,'os demônios. Tinham um'),(0x2144,14,'espírito indomável e'),(0x2152,12,'almas fortes.'),(0x215e,14,'Muitas histórias surgiriam'),
(0x216c,12,'sobre esses "samurais".'),(0x2178,12,'Diziam que quem vivia'),(0x2184,16,'desse modo possuía...')]
def intro(S):
    b=bytearray(open(S+'en/fs/CHIP00B2.SPR','rb').read());t=tiles(bytes(b));g=dict(G);g['"']=t[0x2173][:,:8]
    for p,n,s in L:
        m=np.zeros((16,16*n),np.uint8);x=(16*n-8*len(s))//2;assert x>=0,s
        for c in s: m[:,x:x+8]=g[c];x+=8
        for k in range(n): b[(p+k)*128:(p+k+1)*128]=enctile(m[:,k*16:k*16+16])
    return {'CHIP00B2.SPR':bytes(b)}
def titulo(b):
    b=bytearray(b);o=0x520d8;fim=0x520fa;assert b[o:o+10]==b'GAME START';p=o;pt=[]
    for s in(b'NOVO JOGO',b'CONTINUAR',b'AJUSTES',b'EXTRA'): b[p:p+len(s)+1]=s+b'\0';pt.append(p);p+=len(s)+1
    assert p<=fim;b[fim:fim+16]=struct.pack('>4I',*pt);return bytes(b)
