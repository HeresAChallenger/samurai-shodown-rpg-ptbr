import sys,re,zlib,json,base64,os,hashlib;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from dec import *
from iso import load,files
S=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))+'/'
# ---------- letras ----------
G={}
for D,N in((L,LS),(R,RS)):
    for k,c in zip(sorted(D,key=lambda k:D[k][0]),N):
        if c and c not in'0123456789C': G.setdefault(c,np.frombuffer(k,np.uint8).reshape(16,8))
for i,c in enumerate(LS):
    if i>=29 and c in'0123456789C': G[c]=np.frombuffer(kl[i],np.uint8).reshape(16,8)
G[' ']=np.zeros((16,8),np.uint8)
def P(s): return np.array([[0 if c=='.' else int(c) for c in r] for r in s.split()],np.uint8)
AC={'´':P('....665. ...6651. ...611.. ....1...'),'`':P('..566... ..1566.. ...1661. ....11..'),
'^':P('...66... ..6666.. .661166. ..11.11.'),'~':P('..665.66 .6666661 .6616611 ..11.11.')}
CORTE={'A':[3,6,12],'E':[3,8,11],'I':[5,7,9],'O':[4,8,9],'U':[4,7,9],'C':[5,8,9]}
def acento(b,a):
    g=G[b].copy()
    if b.islower():
        if b=='i': g[:5]=0
        elif g[:4].any(): raise Exception(b)
        g[:4]=np.where(AC[a]>0,AC[a],g[:4])
    else:
        rows=[y for y in range(15) if y not in CORTE[b]][:12]
        h=np.zeros((16,8),np.uint8); k=[r for r in rows if g[r].any()]
        h[4:4+len(k)]=g[k][:12]; h[:4]=AC[a]; g=h
    return g
for cs,a,bs in(('áéíóúÁÉÍÓÚ','´','aeiouAEIOU'),('âêôÂÊÔ','^','aeoAEO'),('ãõÃÕ','~','aoAO'),('àÀ','`','aA')):
    for c,b in zip(cs,bs): G[c]=acento(b,a)
for c,b in(('ç','c'),('Ç','C')):
    g=G[b].copy()
    if b=='C': g=np.vstack([g[1:5],g[6:]]+[np.zeros((2,8),np.uint8)])[:16]
    g[14]=[0,1,1,6,6,1,1,0]; g[15]=[0,0,6,6,1,1,0,0]; G[c]=g
G['è']=acento('e','`')
g=G[','].copy();g[8:11]=G['.'][12:15] if G['.'][12:15].any() else 0;G[';']=g
# ---------- blocos ----------
spr=bytearray(open(S+'en/fs/CHIP000F.SPR','rb').read())
par={}
for i in range(0x1b,0x607):
    if i in T and len(T[i])==2: par.setdefault(T[i],i)
def used():
    u=set()
    for f in os.listdir(S+'en/fs'):
        if re.match(r'(MSGD|PROG|EXT_|EVTD|ACTD|EMP_|SDLT|TRSD|FOPD|F_BG)',f) and f.endswith('PRG'):
            u|={x-0x212a for x in words(S+'en/fs/'+f)}
    return u
U=used(); livres=[i for i in range(0x1b,0x607) if i not in U]
nlivres=len(livres)
def enctile(g):
    o=bytearray()
    for y,x in((0,8),(8,8),(0,0),(8,0)):
        for r in g[y:y+8,x:x+8]:
            pl=[sum(((int(v)>>p)&1)<<i for i,v in enumerate(r)) for p in range(4)]
            o+=bytes([pl[1],pl[0],pl[3],pl[2]])
    return bytes(o)
assert enctile(t[0x200])==bytes(spr[0x200*128:0x201*128])
novos={}
def comp(p): f=np.hstack([G[p[0]],G[p[1]]]); return np.where(f>0,f,bg)
def tile(p):
    if p in novos:return novos[p]
    if p=='  ':return 1
    if p in par:
        if par[p] in livres: livres.remove(par[p])
        return par[p]
    i=livres.pop(0);par.pop(T.get(i),None);novos[p]=i;spr[i*128:i*128+128]=enctile(comp(p));return i
# ---------- texto ----------
W=32
def enc(s):
    out=[]
    for pi,pg in enumerate(s.split('|')):
        if pi: out+=fecha
        ln=1;col=0
        toks=re.findall(r'\{[^}]*\}|\*|_|[^{}*_]+',pg)
        buf='';
        def flush():
            nonlocal buf
            if len(buf)%2:buf+=' '
            out.extend(0x212a+tile(buf[i:i+2]) for i in range(0,len(buf),2));buf=''
        def nl():
            nonlocal ln,col,buf
            buf=buf.rstrip(' ')if col<W else buf
            flush()
            if col+col%2<W: out.append(0)
            ln+=1;col=0
        num=0
        for k in toks:
            if k[0]=='{':
                a=[int(x,16) for x in k[1:-1].split(',')]
                flush()
                if a[0] in(6,7): ln=1;col=0
                if a[0]==2 and ln==1: nl()
                if a[0]==5: num=1
                out+=a; continue
            if k=='*': flush();out.append(8);continue
            if k=='_':
                if col%2: buf+=' ';col+=1
                flush();out.append(1);continue
            for w in re.findall(r' *[^ ]+| +$',k):
                w=w.replace('~',' ')
                if col==0 and not num: w=w.lstrip(' ')if w.strip() else w
                if col+len(w)>W: nl(); w=w.lstrip(' ')
                assert len(w)<=W; buf+=w;col+=len(w)
        if ln>2 and '{2}' not in pg: raise Exception(('3 linhas',pg))
        pend=buf; 
        # fim da pagina
        c2=col+(col%2)
        flush(); fecha=[0] if ln==2 and c2<W else [] if ln==2 else ([0,0] if c2<W else [0])
    return out+[0xffff]
def monta(nome):
    src=S+'en/fs/'+nome; n,off,w=msgs(src); tr={}
    for l in open(S+'pt/'+nome[:-4]+'.txt'):
        k,_,s=l.rstrip('\n').partition(' ');tr[int(k)]=s
    fim=sorted(set(off))+[len(w)*2]
    novo=[];vis={};ptr=[n*2]
    for i,o in enumerate(off):
        e=min([x for x in fim if x>o] or [o])
        orig=list(w[o//2:e//2])
        if i in tr:
            try:m=enc(tr[i])
            except Exception as x: print('msg',i,x);continue
        else:
            j=next((j for j in range(i) if j in tr and off[j]!=o and w[off[j]//2:off[j]//2+len(orig)]==tuple(orig)),None)
            m=enc(tr[j]) if j is not None else orig
            if j is None:print('sem tradução',i,dec(orig)[:50])
        m=tuple(m)
        if m not in vis: vis[m]=len(novo)*2;novo+=m
        ptr.append(vis[m])
    return struct.pack('>%dH'%(n+0),*ptr[:n])+struct.pack('>%dH'%len(novo),*novo),tr
if __name__=='__main__':
    b,tr=monta('MSGD1000.PRG'); print('tamanho',len(b),'original',os.path.getsize(S+'en/fs/MSGD1000.PRG'),'livres',nlivres,'novos',len(novos))
    os.makedirs(S+'out',exist_ok=True); open(S+'out/MSGD1000.PRG','wb').write(b);open(S+'out/CHIP000F.SPR','wb').write(spr)
    json.dump({p:i for p,i in novos.items()},open(S+'out/novos.json','w'),ensure_ascii=False)
    TT=dict(T);TT.update({i:p for p,i in novos.items()})
    T.update(TT)
    n,off,w=msgs(S+'out/MSGD1000.PRG')
    for i in(0,2,12,28,31,51,71,82,87,120): 
        o=off[i]//2; print(i,dec(w[o:w.index(0xffff,o)]))
    t2=tiles(bytes(spr))
    im=[t2[novos[p]] for p in novos][:192]
    A=[np.hstack([G[a],G[b]]) for a,b in('áé','íó','úç','âê','ôã','õà','ÁÉ','ÍÓ','ÚÇ','ÂÊ','ÔÃ','ÕÀ')]
    sheet(np.array([np.where(x>0,x,bg) for x in A]),'/tmp/ac.png',0,12,6);sheet(np.array(im),'/tmp/novos.png',0,24,2)
