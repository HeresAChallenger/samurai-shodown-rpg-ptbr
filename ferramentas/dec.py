import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from halves import *
import glob,os,struct
LS=['']*6+list('0123456789')+list(" -,:!?.'()/&+0123456789aAbBCcDdEefFgGHhIiJjjkKkKlLMmNnoOPpqQrRSstTUuVvwWXxyYZz")
RS=['']*6+list('0123456789')+list("-?'(/+AaBbcCdDeEfFgGHhIijJkKlLmMnNoOPpQqRrsStTUuVvwWxXYyZz !).1C023456789,:")+[',',"'"]
kl=sorted(L,key=lambda k:L[k][0]);kr=sorted(R,key=lambda k:R[k][0])
assert len(LS)==94 and len(RS)==93,(len(LS),len(RS))
T={}
for k,c in zip(kl,LS):
    for i in L[k]: T[i]=c
for k,c in zip(kr,RS):
    for i in R[k]: T[i]=T[i]+c if not(0x11<=i<=0x1a) else c+'~'
def words(p): b=open(p,'rb').read(); return struct.unpack('>%dH'%(len(b)//2),b[:len(b)//2*2])
def msgs(p):
    w=words(p); n=w[0]//2
    off=[w[0]+x for x in w[1:n]]
    return n,off,w
def dec(ws):
    o=''
    for x in ws:
        if x==0:o+='\n'
        elif x==1:o+='_'
        elif 0x212a<=x: o+=T.get(x-0x212a) or f'<{x-0x212a:x}>'
        else:o+=f'[{x:x}]'
    return o
if __name__=='__main__':
    for f in sys.argv[1:]:
        n,off,w=msgs(f); print(os.path.basename(f),n)
        s=sorted(set(off))+[len(w)*2]
        for i,o in enumerate(off[:]): 
            e=min([x for x in s if x>o] or [o]); print(i,hex(o),dec(w[o//2:e//2]))
