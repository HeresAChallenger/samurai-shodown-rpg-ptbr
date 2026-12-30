# Placa "ITEMS" da batalha -> "ITENS" (CHIPF002.SPR): só o M vira N.
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import numpy as np;from build import tiles,enctile
N=("1....11","11...1.","111..1.","1.1..1.","1..1.1.","1...11.","11...1.")
def aplica(b):
    F=tiles(b);c=[0x74a+4*k for k in range(5)]
    M=np.vstack([np.hstack([F[t-1] for t in c]),np.hstack([F[t] for t in c])]).copy()
    assert ''.join('%x'%v for v in M[12,26:41])=='1111111b1111111'
    for r in range(7):
        y=12+r
        for x in range(41,50):
            if M[y,x]==1: M[y,x]=M[19+r%4,x]          # ouro da própria placa
        for x,k in enumerate(N[r]):
            if k=='1': M[y,42+x]=1
    o=bytearray(b)
    for j,t in enumerate(c):
        for i,u in((0,t-1),(1,t)):
            g=M[i*16:i*16+16,j*16:j*16+16]
            if (g!=F[u]).any(): o[u*128:u*128+128]=enctile(g)
    return bytes(o)
