import sys,os
def load(p):
    b=open(p,'rb').read()
    if b[:12]==b'\0'+b'\xff'*10+b'\0':
        m=b[15]; off=16 if m==1 else 24
        n=len(b)//2352
        mv=memoryview(b)
        return b''.join(mv[i*2352+off:i*2352+off+2048] for i in range(n)),m
    return b,0
def files(d,lba,size,pre=''):
    p=lba*2048;e=p+size;out=[]
    while p<e:
        l=d[p]
        if l==0: p=(p//2048+1)*2048;continue
        r=d[p:p+l];n=r[33:33+r[32]]
        L=int.from_bytes(r[2:6],'little');S=int.from_bytes(r[10:14],'little')
        if n not in(b'\0',b'\1'):
            nm=pre+n.decode('latin1').split(';')[0]
            if r[25]&2: out+=files(d,L,S,nm+'/')
            else: out.append((nm,L,S))
        p+=l
    return out
def main():
    d,m=load(sys.argv[1]); o=sys.argv[2]; os.makedirs(o,exist_ok=True)
    r=d[16*2048+156:]
    fs=files(d,int.from_bytes(r[2:6],'little'),int.from_bytes(r[10:14],'little'))
    print('mode',m,'files',len(fs))
    for n,L,S in fs:
        q=os.path.join(o,os.path.normpath('/'+n)[1:]);os.makedirs(os.path.dirname(q),exist_ok=True)
        open(q,'wb').write(d[L*2048:L*2048+S])
if __name__=="__main__": main()
