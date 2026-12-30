import sys,os,json,zlib,base64;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from iso import load,files
S=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))+'/'
EDC=[]
for i in range(256):
    e=i
    for _ in range(8): e=(e>>1)^(0xD8018001 if e&1 else 0)
    EDC.append(e)
def edc(b):
    e=0
    for x in b:e=(e>>8)^EDC[(e^x)&255]
    return e.to_bytes(4,'little')
F=[0]*256;B=[0]*256
for i in range(256):
    j=(i<<1)^(0x11d if i&0x80 else 0);F[i]=j&255;B[i^(j&255)]=i
def ecc(s,maj,mnr,mm,mi):
    sz=maj*mnr;o=bytearray(maj*2)
    for M in range(maj):
        ix=(M>>1)*mm+(M&1);a=b=0
        for _ in range(mnr):
            t=s[ix];ix+=mi
            if ix>=sz:ix-=sz
            a^=t;b^=t;a=F[a]
        a=B[F[a]^b];o[M]=a;o[M+maj]=a^b
    return bytes(o)
def setor(cab,dados):
    s=cab+dados;s+=edc(s)+bytes(8)
    s+=ecc(s[12:],86,24,2,86)
    s+=ecc(s[12:],52,43,86,88)
    return s
if __name__=='__main__':
    raw=open(S+'en/t1.bin','rb').read()
    for l in(16,2653,47446,100000): assert setor(raw[l*2352:l*2352+16],raw[l*2352+16:l*2352+2064])==raw[l*2352:l*2352+2352],l
    print('ECC/EDC conferem com o disco original')
    d,_=load(S+'en/t1.bin');r=d[16*2048+156:]
    fs={n:(L,Z) for n,L,Z in files(d,int.from_bytes(r[2:6],'little'),int.from_bytes(r[10:14],'little'))}
    rec=[];new=bytearray(raw)
    for n in('MSGD1000.PRG','CHIP000F.SPR'):
        L,Z=fs[n];b=open(S+'out/'+n,'rb').read();assert len(b)<=Z;b=b.ljust(Z,b'\0')
        for i in range((Z+2047)//2048):
            o=(L+i)*2352;old=raw[o:o+2352];c=b[i*2048:i*2048+2048];c+=old[16+len(c):2064]
            s=setor(old[:16],c)
            if s!=old: new[o:o+2352]=s;rec.append((L+i,zlib.crc32(old),s))
    open(S+'out/t1.bin','wb').write(new)
    print('setores',len(rec),'crc original %08x novo %08x'%(zlib.crc32(raw),zlib.crc32(new)))
    rec.sort()
    blob=zlib.compress(b''.join(s for _,_,s in rec),9)
    h=open(S+'ferramentas/aplicador.html').read().replace('@@TAM@@',str(len(raw))).replace('@@LISTA@@',json.dumps([[a,b] for a,b,_ in rec])).replace('@@DADOS@@',base64.b64encode(blob).decode())
    open(S+'out/samurai-rpg-ptbr-prova2-aplicador.html','w').write(h);print('html',len(h))
