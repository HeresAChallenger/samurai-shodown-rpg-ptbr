"""blocos de texto do PROG.PRG: tabela de deslocamentos (16 bits) + frases"""
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from dec import *
def blocos(p=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../en/fs/PROG.PRG',ini=0x60000,fim=0x7a000):
    w=words(p);r=[];i=ini//2
    while i<fim//2:
        if w[i]==0 and 0<w[i+1]<0x200:
            # tenta tabela: crescente; fim da tabela = base em que cada alvo-1 == ffff
            for n in range(3,400):
                b=i+n
                off=w[i:i+n]
                if any(o&1 for o in off) or max(off)>0x3000: break
                if w[b-1]==0xffff: break
                al=sorted(set(off))
                if b+max(al)//2>=len(w): continue
                if all(w[b+o//2-1]==0xffff for o in al[1:]) and any(0x2100<x<0x2900 for x in w[b:b+6]) and w[b]>=1 and not(0x2100>w[b]>0xf):
                    r.append((i*2,b*2,n));break
            else: i+=1;continue
            if r and r[-1][0]==i*2:
                b=r[-1][1]//2;i=b;continue
        i+=1
    return r,w
def frases(w,bl):
    t,b,n=bl;o=w[t//2:b//2];r=[]
    for x in o:
        s=b//2+x//2;e=s
        while w[e]!=0xffff:e+=1
        r.append((x,list(w[s:e])))
    return r
def fim_bloco(w,bl):
    f=frases(w,bl);return bl[1]+max(x+len(s)*2+2 for x,s in f)
if __name__=='__main__':
    r,w=blocos()
    for bl in r:
        print('##',hex(bl[0]),hex(bl[1]),bl[2],hex(fim_bloco(w,bl)))
        if len(sys.argv)>1:
            for i,(x,s) in enumerate(frases(w,bl)): print(i,dec(s).replace('\n','/'))
