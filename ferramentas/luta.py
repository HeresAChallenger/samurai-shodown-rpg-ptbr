"""Textos das batalhas: tabelas do PROG.PRG (posição,tamanho) e nomes/golpes dos inimigos (EMP_xxxx.PRG)"""
import sys,re;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from inim import D,campos
from dec import *
S=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))+'/'
TB=[(0x5045a,99),(0x50884,34),(0x509f2,34),(0x7b540,34)]
def pega(f):
    r=[{}]
    for l in open(S+'pt/'+f):
        l=l.rstrip('\n')
        if l=='##': r.append({})
        elif l:
            a,b=l.split('=',1);r[-1][a]=b
    return r
def cod(s,tile):
    o=[];buf=''
    def fl():
        nonlocal buf
        if len(buf)%2: buf+=' '
        o.extend(tile(buf[i:i+2]) for i in range(0,len(buf),2));buf=''
    for t in re.findall(r'\[\w+\]|.',s):
        if t[0]=='[' and len(t)>1: fl();o.append(int(t[1:-1],16))
        elif t in'_§': fl();o.append(1)
        else: buf+=t
    fl();return o
def prog(w,tile):
    B=pega('batalha.txt')[0];r=[]
    for t,n in TB:
        i=t//2;v=w[i]-65536 if w[i]&0x8000 else w[i];b=t//2+v//2;novo=[];tab=[]
        for k in range(n):
            o,l=w[i+1+2*k:i+3+2*k];q=list(w[b+o:b+o+l]);s=D(q)
            if s in B: q=cod(B[s],tile)
            elif re.search('[A-Za-z]{3}',s): print('batalha sem tradução',repr(s))
            tab+=[len(novo),len(q)];novo+=q
        cap=t//2-b-(15 if t==0x7b540 else 0)
        assert len(novo)<=cap,(hex(t),len(novo),cap)
        w[b:b+len(novo)]=novo;w[i+1:i+1+2*n]=tab
        if t==0x7b540: w[0x7b522//2+1:0x7b540//2]=tab[:14]
        r.append((len(novo),cap))
    return r
def inimigos(tile):
    N,G=pega('inimigos.txt');G2={}
    for l in open(S+'pt/prog.txt'):
        if '=' in l: a,b=l.rstrip('\n').rsplit('=',1);G2[a]=b
    R={};sem=set()
    for f in sorted(glob.glob(S+'en/fs/EMP_*')):
        w=list(words(f));w0=tuple(w)
        for p,n,t in campos(w0):
            s=D(w0[p:p+n]).strip();z=(N.get(s) if t=='n' else G.get(s) or G2.get(s))
            if not z: sem.add(s);continue
            q=cod(z,tile);assert len(q)<=n,(s,z);w[p:p+n]=q+[0xffff]*(n-len(q))
        R[os.path.basename(f)]=struct.pack('>%dH'%len(w),*w)
    return R,sem
EL={' No specific attribute. ':' Sem elemento.',' Emits crimson flames.':' Emite chamas rubras.',' Emits an icy chill.':' Emite um frio glacial.',' Fused with gale winds. ':' Unida aos ventos.',' Electrically charged.':' Carregada de raios.',' Full of divine power. ':' Cheia de poder divino.',' The darkness within. ':' Guarda as trevas.'}
def elementos(w,tile):
    """descrição do elemento da arma: frases de 14 células em 0x20970-0x20b30"""
    i=0x20986//2;fim=0x20b20//2;n=0
    while i<fim:
        e=i
        while w[e]!=0xffff:e+=1
        q=[x-0x212a for x in w[i:e]];s=''.join(' '*2 if x==1 else T[x] if 9<x<0x607 and x in T else '[%x]'%x for x in q);z=None
        for a,b in EL.items():
            if a.strip() in s: z=[q[0],1]+cod(b[1:],tile)
        if 'Strong against' in s:
            z=[1,1]+cod('Forte contra ',tile)+[x for x in q if 2<=x<9 or x==0x619]
        if z:
            z=[(tile(' e') if x==0x619 else x) for x in z];assert len(z)<=len(q),(s,len(z),len(q))
            w[i:e]=[x+0x212a for x in z+[1]*(len(q)-len(z))];n+=1
        i=e+1
    print('elementos',n)
def usados(R):
    U=set()
    w=struct.unpack('>%dH'%(len(R['PROG.PRG'])//2),R['PROG.PRG'])
    for t,n in TB:
        i=t//2;b=i+(w[i]-65536 if w[i]&0x8000 else w[i])//2
        for k in range(n): o,l=w[i+1+2*k:i+3+2*k];U|=set(w[b+o:b+o+l])
    U|={x-0x212a for x in w[0x20970//2:0x20b30//2]}
    for f,b in R.items():
        if f.startswith('EMP_'):
            w=struct.unpack('>%dH'%(len(b)//2),b)
            for p,n,_ in campos(w): U|=set(w[p:p+n])
    return U
if __name__=='__main__':
    P=set();t=lambda p:P.add(p) or 1
    print(prog(list(words(S+'en/fs/PROG.PRG')),t));R,sem=inimigos(t);print(len(R),sorted(sem));print(len(P))
