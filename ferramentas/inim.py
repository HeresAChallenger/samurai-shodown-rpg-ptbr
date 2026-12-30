"""Nomes e golpes dos inimigos (EMP_xxxx.PRG): tabela de offsets longos; registro: nome em +0x20 (6 células), quantidade, golpes de 3+16 células"""
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from dec import *
def D(q): return ''.join(('_' if x==1 else T[x] if 2<=x<0x701 and x in T else '[%x]'%x) for x in q if x!=0xffff)
def campos(w):
    r=[]
    for k in range((w[0]<<16|w[1])//4):
        o=(w[2*k]<<16|w[2*k+1])//2
        r.append((o+16,6,'n'));q=w[o+22]
        for j in range(q): r.append((o+23+19*j+3,16,'g'))
    return r
if __name__=='__main__':
    N={};A={};E={}
    for f in sorted(glob.glob(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../en/fs/EMP_*')):
        w=words(f)
        try:
            for p,n,t in campos(w): (N if t=='n' else A).setdefault(D(w[p:p+n]),[]).append(f[-8:-4])
        except Exception as e: E[f[-12:]]=(repr(e),[hex(x) for x in w[:6]])
    print(E);print(len(N),'|'.join(N));print(len(A),'|'.join(A))
