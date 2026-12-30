"""Montador geral: troca as falas em inglês pelas traduções, repondo códigos e paginação."""
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from roteiro import *
from collections import Counter
S=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))+'/'
W=32
AV=[]                      # avisos
def paginas2(ws):
    """igual a paginas(), mas separa os códigos que vêm depois da quebra de página (pos) e corta em 8 no meio"""
    pg=[];cur=None;col=0;ln=1;op=None;suf=[];fimpag=False
    def nova(s=None):
        nonlocal cur,col,ln
        cur=dict(spk=s,txt='',cl=[],pos=[],e8=False);pg.append(cur);col=0;ln=1
    nova()
    def cod(c):
        if fimpag: cur['pos'].append(c);return
        if cur['cl'] and cur['cl'][-1][0]==len(cur['txt']): cur['cl'][-1][1].append(c)
        else: cur['cl'].append((len(cur['txt']),[c]))
    for it in itens(ws):
        if it[0]=='c' and it[1] in(2,3,0xa):
            if op is None: op=dict(k=it[1],o=[],suf=[])
            if it[1]!=0xa or not op['o']: op['o'].append('')
            continue
        if op is not None:
            if it[0]=='t': op['o'][-1]+=it[1]
            elif it[0]=='c': op['suf']+=[it[1]]+([it[2]] if it[2] is not None else [])
            continue
        if it[0]=='c' and it[1] in(6,7):
            if cur['txt'] or cur['cl'] or cur['pos'] or cur['spk']: nova((it[1],it[2]))
            else: cur['spk']=(it[1],it[2])
            fimpag=False;continue
        if it[0]=='c':
            if it[1]==4 or it[1]==5:
                if fimpag: nova();fimpag=False
                cur['txt']+='@' if it[1]==4 else '$%x'%it[2];col+=2
            else: cod((it[1],it[2]))
            continue
        if it[0]=='n':
            if fimpag and ln>=2: continue
            ln+=1;col=0
            if ln>2: ln=2;fimpag=True
            elif cur['txt'] and cur['txt'][-1]!=' ': cur['txt']+=' '
            continue
        if fimpag: nova();fimpag=False
        elif col==16:
            if ln==1:
                ln=2;col=0
                if cur['txt'][-1]!=' ':cur['txt']+=' '
            else: nova()
        cur['txt']+=it[1];col+=1
    return pg,op
PONT=re.compile(r'[.,!?:;…)]+(?= |$)')
def cortes(t):
    """posições após pontuação / após palavra"""
    a=[m.end() for m in PONT.finditer(t)];b=[m.start() for m in re.finditer(' ',t)]
    return a,b
def acha(t,frac,forte,mn):
    a,b=cortes(t);alvo=frac*len(t)
    a=[x for x in a if x>=mn and x<len(t)];b=[x for x in b if x>=mn]
    if a and (forte or min(abs(x-alvo) for x in a)<12): return min(a,key=lambda x:abs(x-alvo))
    if b and not forte: return min(b,key=lambda x:abs(x-alvo))
    return None
def leng(s): return sum(8 if c=='@' else 1 for c in s)
def quebra(t):
    """quebra em linhas de até 32; devolve [(ini,fim)]"""
    ls=[];i=0
    while i<len(t):
        while i<len(t) and t[i]==' ': i+=1
        if i>=len(t):break
        nxt=t.find('/',i)
        # maior j com largura<=W terminando em espaço/fim
        j=i;best=None;lim=W
        k=i;w=0
        while k<len(t) and t[k]!='/':
            c=t[k]
            if c=='@': w+=w%2+8
            elif c=='$': w+=w%2+5
            elif c>='\ue000': w+=w%2+2
            else:
                w+=0 if (k>i and t[k-1]=='$') else 1
            mx=30 if ('@' in t[i:k+1] or '$' in t[i:k+1]) else W
            if w>mx: break
            k+=1
            if k==len(t) or t[k] in' /': best=k
        if best is None: raise Exception('palavra longa '+t)
        ls.append((i,best));i=best+(1 if best<len(t) and t[best]=='/' else 0)
    return ls or [(0,0)]
def junta(t):
    """divide um texto longo em páginas de 2 linhas, preferindo fim de frase"""
    r=[]
    base=0
    while True:
        ls=quebra(t)
        if len(ls)<=2: r.append((base,t));return r
        fim=ls[1][1]
        c=[m.end() for m in re.finditer(r'[.!?]+(?= )',t[:fim+1])]
        c2=[m.end() for m in re.finditer(r'[,:;]+(?= )',t[:fim+1])]
        p=max([x for x in c if x>18] or [x for x in c2 if x>26] or [fim])
        r.append((base,t[:p]));q=p
        while q<len(t) and t[q] in' /':q+=1
        base+=q;t=t[q:]
def distribui(E,P):
    if len(P)==len(E): return list(zip(E,P))
    n=len(E);tot=sum(len(p) for p in P) or 1;te=sum(len(x['txt']) for x in E) or 1
    fim=[];a=0
    for x in E: a+=len(x['txt']);fim.append(a/te)
    if len(P)>=n:
        U=[];k=0;a=0;res=[[] for _ in E]
        for i,t in enumerate(P):
            while k<n-1 and (a+len(t)/2)/tot>fim[k] and res[k]: k+=1
            # garante que sobrem páginas
            while n-1-k>len(P)-1-i: k-=0;break
            res[k].append(t);a+=len(t)
            if n-1-k>=len(P)-1-i and k<n-1: k+=1
        for x,ts in zip(E,res): U.append((x,'¦'.join(ts)))
    else:
        # junta páginas EN que sobram
        U=[]
        m=len(P);res=[[] for _ in P];k=0;a=0;ft=[]
        for p in P: a+=len(p);ft.append(a/tot)
        for i,x in enumerate(E):
            while k<m-1 and (fim[i]-len(x['txt'])/te/2)>ft[k] and res[k]: k+=1
            res[k].append(x)
            if m-1-k>=n-1-i and k<m-1:k+=1
        for t,xs in zip(P,res):
            y=une(xs)
            U.append((y,t))
    return U
def une(xs):
    y=dict(spk=next((x['spk'] for x in xs if x['spk']),None),txt=xs[0]['txt'],cl=[(q,[c for c in cs if c[0]!=8 or len(xs)==1]) for q,cs in xs[0]['cl']],pos=list(xs[-1]['pos']),e8=xs[-1]['e8'])
    for x in xs[1:]:
        y['txt']=y['txt'].rstrip()+' ';b=len(y['txt'])
        y['cl']+=[(b+q,[c for c in cs if c[0]!=8 or (x is xs[-1] and q>=len(x['txt'].rstrip())-1)]) for q,cs in x['cl']];y['txt']+=x['txt']
    if xs[0].get('cont'): y['cont']=1
    y['cl']=[z for z in y['cl'] if z[1]]
    return y
def monta_msg(ws,s,tile):
    s=re.sub(r'<([0-9a-f]+)>',lambda m:chr(0xe000+int(m[1],16)),s)
    pg,op=paginas2(ws)
    # corta páginas EN em '8' no meio
    E=[]
    for p in pg:
        L=len(p['txt'].rstrip());ini=0;cl=[]
        q=dict(spk=p['spk'],txt='',cl=[],pos=[],e8=0)
        for pos,cs in p['cl']:
            c8=[k for k,c in enumerate(cs) if c[0]==8]
            if c8 and pos<L-1:
                k=c8[-1];q['cl'].append((pos-ini,cs[:k+1]));q['txt']=p['txt'][ini:pos];q['e8']=1;E.append(q)
                q=dict(spk=None,txt='',cl=[],pos=[],e8=0,cont=1);ini=pos
                if cs[k+1:]: q['cl'].append((0,cs[k+1:]))
            else: q['cl'].append((pos-ini,cs))
        q['txt']=p['txt'][ini:];q['pos']=p['pos'];E.append(q)
        q['ncont']=1
    corpo,_,ops=s.partition('>');P=corpo.split('|')
    nE=[p for p in pg]
    # cortes pelo código 8 (espera botão) no meio: procura fim de página ou de frase em PT
    ini=[];a=0
    for t in P: ini.append(a);a+=len(t)
    TOT=a;te=sum(len(p['txt']) for p in pg) or 1
    segE=[[]];alvos=[];ip=-1;ac=0;tote=0
    for x in E:
        if x.get('cont'):
            if len(P)==len(pg):
                al=ini[ip]+ac/max(1,len(pg[ip]['txt']))*len(P[ip])
            else: al=tote/te*TOT
            alvos.append(al);segE.append([])
        else: ip+=1;ac=0
        segE[-1].append(x);ac+=len(x['txt']);tote+=len(x['txt'])
    segP=[[]];cand=[]
    for h,t in enumerate(P):
        if h: cand.append((ini[h],h,0,-30 if re.search(r'[.!?]"?$',P[h-1]) else 25))
        for m in re.finditer(r'[.!?]+(?= )',t): cand.append((ini[h]+m.end(),h,m.end(),0))
    esc=[];mn=0;velho=segE;segE=[velho[0]]
    for al,sg in zip(alvos,velho[1:]):
        c=[z for z in cand if z[0]>mn]
        c=min(c,key=lambda z:abs(z[0]-al)+z[3]) if c else None
        if c is None or abs(c[0]-al)>60:
            AV.append(('8 sem lugar',s));u=une([segE[-1][-1],sg[0]]);segE[-1]=segE[-1][:-1]+[u]+sg[1:]
        else: esc.append(c);mn=c[0];segE.append(sg)
    pos=(0,0);segP=[]
    for c in esc+[(TOT,len(P),0)]:
        r=[];h,o=pos
        while (h,o)<(c[1],c[2]) and h<len(P):
            f=c[2] if h==c[1] else len(P[h])
            if P[h][o:f].strip(): r.append(P[h][o:f].strip())
            elif not P[h]: r.append('')
            h,o=h+1,0
            if h>c[1]:break
        segP.append(r or ['']);pos=(c[1],c[2])
    U=[]
    for a_,b_ in zip(segE,segP):
        for x in a_[1:]: x.pop('cont',None)
        U+=distribui(a_,b_)
    out=[];spk=None
    for ui,(x,t) in enumerate(U):
        partes=[]
        for ti,t0 in enumerate(t.split('¦')):
            partes+=[b for _,b in junta(t0)]
        if len(partes)>len(t.split('¦')): AV.append(('página dividida',t))
        L=len(x['txt'].rstrip());full=sum(len(b) for b in partes) or 1
        # distribui clusters
        ini=[];fimc=[];mid=[[] for _ in partes]
        a=0;lim=[]
        for b in partes: lim.append((a,a+len(b)));a+=len(b)
        ult=(0,0)
        npm=sum(1 for q,cs in x['cl'] if 0<q<L-1);
        for q,cs in x['cl']:
            if q==0 and L>0: ini+=cs;continue
            if q>=L-1: fimc+=cs;continue
            fr=q/max(1,L);forte=bool(re.search(r'[.,!?:;]\s*$',x['txt'][:q]))
            z=fr*full;k=next(i for i,(u,v) in enumerate(lim) if z<=v)
            if k<ult[0]:k=ult[0]
            loc=(z-lim[k][0])/max(1,len(partes[k]))
            pos=acha(partes[k],loc,forte,ult[1] if k==ult[0] else 1)
            soP=all(c[0]==1 for c in cs)
            if pos is None:
                if soP: continue
                pos=acha(partes[k],loc,False,ult[1] if k==ult[0] else 1)
                if pos is None: pos=len(partes[k])
            if mid[k] and mid[k][-1][0]==pos:
                if soP and all(c[0]==1 for c in mid[k][-1][1]): 
                    if len(cs)>len(mid[k][-1][1]): mid[k][-1]=(pos,cs)
                    continue
                mid[k][-1]=(pos,mid[k][-1][1]+cs)
            else: mid[k].append((pos,cs))
            ult=(k,pos)
        sp=x['spk'] if (x['spk'] or x.get('cont')) else None
        spk_cont=spk if x.get('cont') else None
        if not x.get('cont'): spk=x['spk']
        for k,b in enumerate(partes):
            s_=sp if k==0 else (spk if spk else None)
            if s_: out+=list(s_)
            if k==0:
                for c in ini: out+=[v for v in c if v is not None]
            ls=quebra(b);cl=dict(mid[k]);larg=0
            for li,(u,v) in enumerate(ls):
                if li: 
                    if larg<W: out.append(0)
                larg=0;buf='';i=u
                def flush():
                    nonlocal buf,larg
                    if len(buf)%2: buf+=' '
                    for h in range(0,len(buf),2): out.append(0x212a+tile(buf[h:h+2]));larg+=2
                    buf=''
                cont=False
                while i<v:
                    if i in cl:
                        # pausa: precisa fechar o par; se impar, engole o espaço seguinte
                        if len(buf)%2: 
                            buf+=' '
                            engole=True
                        else: engole=False
                        flush()
                        for c in cl.pop(i): out.extend(w for w in c if w is not None)
                        if engole and i<v and b[i]==' ': i+=1;continue
                    c=b[i]
                    if c=='@': flush();out.append(4);larg+=1;i+=1;cont=True;continue
                    if c=='$': flush();out.extend((5,int(b[i+1],16)));larg+=1;i+=2;cont=True;continue
                    if c>='\ue000': flush();out.append(0x212a+ord(c)-0xe000);larg+=2;i+=1;continue
                    buf+=c;i+=1
                flush()
                for z in [z for z in cl if z<=v]:
                    for c in cl.pop(z): out.extend(w for w in c if w is not None)
                if larg>W: AV.append(('LINHA LARGA',b))
            for z in sorted(cl):
                for c in cl[z]: out.extend(w for w in c if w is not None)
            ultimo=ui==len(U)-1 and k==len(partes)-1
            if k==len(partes)-1:
                for c in fimc: out+=[v for v in c if v is not None]
            e8=k==len(partes)-1 and (x['e8'] or (fimc and fimc[-1][0]==8))
            if not ultimo and not e8:
                out+=[0] if (len(ls)==2 and larg<W) else [] if len(ls)==2 else [0,0] if larg<W else [0]
            if k==len(partes)-1:
                for c in x['pos']: out+=[v for v in c if v is not None]
    if op:
        o=ops.lstrip('>').split('>')
        if op['k']==2:
            for j,q in enumerate(o):
                if len(q)>30: AV.append(('opção longa',q))
                out.append(2 if j==0 else 3);q+=' '*(len(q)%2);out+=[0x212a+tile(q[h:h+2]) for h in range(0,len(q),2)]
            out.append(3)
        else:
            assert len(o)==3,s
            l1=('A '+o[0]);l1+=' '*(16-len(l1)%99 if len(l1)<16 else 2-len(l1)%2);l1+='B '+o[1];l1+=' '*(len(l1)%2);l2='C '+o[2];l2+=' '*(len(l2)%2)
            if len(l1)>32: AV.append(('opção A/B longa',l1))
            out.append(0xa);out+=[0x212a+tile(l1[h:h+2]) for h in range(0,len(l1),2)]+[3]+[0x212a+tile(l2[h:h+2]) for h in range(0,len(l2),2)]+[3]
        out+=op['suf']
    return out+[0xffff]
def H(s): return __import__('hashlib').sha1(s.encode()).hexdigest()[:12]
class Falas(dict):
    """dicionário cuja chave é o resumo (hash) da fala em inglês: o repositório não leva o texto original"""
    def __contains__(d,s): return dict.__contains__(d,H(s))
    def __getitem__(d,s): return dict.__getitem__(d,H(s))
    def setdefault(d,s,v): return dict.setdefault(d,H(s),v)
def carrega():
    ids={}
    for l in open(S+'pt/indice.txt'):
        c,k,h=l.split();ids[c,int(k)]=h
    tr=Falas()
    for c in('c1','c5','c2'):
        for f in sorted(glob.glob(S+f'pt/{c}/*.txt')):
            for l in open(f):
                k,_,s=l.rstrip('\n').partition(' ')
                if not k: continue
                if c=='c2': dict.setdefault(tr,ids[c,int(k)],s)
                else: dict.__setitem__(tr,ids[c,int(k)],s)
    for l in open(S+'pt/v11.txt'): # falas que mudaram na 1.10
        a,b=l.rstrip('\n').split('=',1);dict.__setitem__(tr,a,b)
    # MSGD1000 (formato antigo) -> mesma chave
    ant={}
    for l in open(S+'pt/MSGD1000.txt'):
        k,_,s=l.rstrip('\n').partition(' ');ant[int(k)]=s
    for i,pg,op,ws in lista(S+'en/fs/MSGD1000.PRG'):
        if pg is None or i not in ant: continue
        s=re.sub(r'\*(?=\{[67])','|',ant[i]);s=re.sub(r'\{5,(\w)\}',r'$\1',s);s=re.sub(r'\{[23]\}','>',s);s=re.sub(r'\{4\}','@',s)
        s=re.sub(r'\{[^}]*\}|\*|_','',s).replace('~',' ').rstrip('>');tr.setdefault(texto(pg,op),re.sub(' +',' ',s))
    return tr
def monta_arq(f,tr,tile,falta):
    n,off,w=msgs(f);fim=sorted(set(off))+[len(w)*2];novo=[];vis={};ptr=[n*2];mx=max(off)
    for i,o in enumerate(off):
        e=min([x for x in fim if x>o] or [o]);ws=list(w[o//2:e//2])
        m=None
        if o!=mx:
            pg,op=paginas(ws);s=texto(pg,op)
            if s in tr:
                try:m=monta_msg(ws,tr[s],tile)
                except Exception as x: AV.append(('ERRO %s %s %d: %r'%(os.path.basename(f),'',i,x),tr[s]));m=ws
            elif re.search('[A-Za-z]{2}',s): falta[s]+=1
        if m is None:
            m=ws if o!=mx else [0xffff]
        m=tuple(m)
        if m not in vis: vis[m]=len(novo)*2;novo+=m
        ptr.append(vis[m])
    return struct.pack('>%dH'%n,*ptr[:n])+struct.pack('>%dH'%len(novo),*novo)
if __name__=='__main__':
    tr=carrega();P=Counter();falta=Counter()
    def tile(p): P[p]+=1;return 1
    big=[]
    for g in'12568':
        for f in sorted(glob.glob(S+f'en/fs/MSGD{g}*')):
            b=monta_arq(f,tr,tile,falta);o=os.path.getsize(f)
            if len(b)>40000 or (len(b)+2047)//2048>(o+2047)//2048: big.append((os.path.basename(f),o,len(b)))
    print('pares',len(P),'usados 1x',sum(1 for v in P.values() if v==1),'2x',sum(1 for v in P.values() if v==2))
    print('maiores',big);print('falta',falta)
    A=Counter(a[0][:22] for a in AV);print(A)
    vis=set()
    for a in AV:
        if a in vis or a[0]=='página dividida':continue
        vis.add(a);print(a)
    open('/tmp/div.txt','w').write('\n'.join(sorted({a[1] for a in AV if a[0]=='página dividida'})))
