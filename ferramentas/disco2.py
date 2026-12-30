"""Monta o disco completo: falas (MSGD1xxx/5xxx), PROG.PRG, EXT_SYS.PRG e a fonte CHIP000F.SPR"""
import sys,os,json,zlib,base64;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import build as BD,novo,luta
from novo import *
from blocos import blocos,frases,fim_bloco
VER='beta 4'
tr=carrega();falta=Counter()
def norm(ws):
    return re.sub(r'\[(\w+)\]',lambda m:'{'+m[1]+'}',''.join('/' if x==0 else '§' if x==0x212b else f'[{x:x}]' if x<0x212a else T.get(x-0x212a) or f'<{x-0x212a:x}>' for x in ws))
def chave(ws):
    o='';i=0
    while i<len(ws):
        x=ws[i]
        if x==0:o+='/'
        elif x==0x212b:o+='§'
        elif x<0x212a:
            if x in ARG: i+=1;o+='{%x,%x}'%(x,ws[i])
            else:o+='{%x}'%x
        else:o+=T.get(x-0x212a) or '<%x>'%(x-0x212a)
        i+=1
    return o
PG={}
for l in open(S+'pt/prog.txt'):
    l=l.rstrip('\n')
    if not l: continue
    m=re.match(r'(.*?[^+=])=(.*)$',l);PG[m[1].rstrip()]=m[2]
largos=[]
def encprog(ws,s,tile):
    # cada '/' do inglês: quebra (0) ou barra de verdade
    tipos=[]
    for x in ws:
        if x==0: tipos.append(0)
        elif x>=0x212a and '/' in (T.get(x-0x212a) or ''): tipos.append(1)
    if not any(tipos): tipos=[0]*s.count('/')
    if s.count('/')!=len(tipos): raise Exception(('barras',s,tipos))
    out=[];buf='';k=0
    def fl():
        nonlocal buf
        if len(buf)%2:buf+=' '
        out.extend(0x212a+tile(buf[i:i+2]) for i in range(0,len(buf),2));buf=''
    for t in re.findall(r'\{[^}]*\}|<\w+>|.',s):
        if t[0]=='{': fl();out.extend(int(v,16) for v in t[1:-1].split(','))
        elif t[0]=='<' and len(t)>1: fl();out.append(0x212a+int(t[1:-1],16))
        elif t=='§': fl();out.append(0x212b)
        elif t=='/':
            if tipos[k]==0: fl();out.append(0)
            else: buf+='/'
            k+=1
        else: buf+=t
    fl();return out
usadas=set()
def bloco(w,bl,tile,fim):
    t,b,n=bl;novo_=[];vis={};off=[]
    for x,s in frases(w,bl):
        k=chave(s).rstrip()
        z=re.sub(r'^Raise (\w+) by (\d)$',r'Sobe \1 em \2',k).replace('Elmt:','Elem:')
        if z!=k and k not in PG: PG[k]=z
        if k in PG: usadas.add(k);m=encprog(s,PG[k],tile)
        else:
            if re.search('[A-Za-z]{2}',k): falta['prog: '+k]+=1
            m=s
        def lar(q): return max([0]+[len(z) for z in ''.join('|' if y==0 else '#' if y>0x2000 else '' for y in q).split('|')])
        if lar(m)>max(lar(s),13): largos.append((k,PG.get(k),lar(s),lar(m)))
        elif lar(m)>lar(s) and lar(s)>=5: largos.append(('~'+k,PG.get(k),lar(s),lar(m)))
        m=tuple(m)+(0xffff,)
        if m not in vis: vis[m]=len(novo_)*2;novo_+=m
        off.append(vis[m])
    cap=(fim-b)//2
    if len(novo_)>cap: raise Exception(('bloco cheio',hex(t),len(novo_),cap))
    w[t//2:t//2+n]=off;w[b//2:b//2+len(novo_)]=novo_
    return len(novo_),cap
BP,_w=blocos()
BP.append((0x59f02,0x5a192,328)) # menu inicial (na 1.0 ficava em EXT_SYS.PRG)
EXT=(0x2f02,0x3192,328)
def tudo(tile):
    R={}
    for g in'12568':
        for f in sorted(glob.glob(S+f'en/fs/MSGD{g}*')): R[os.path.basename(f)]=monta_arq(f,tr,tile,falta)
    w=list(words(S+'en/fs/PROG.PRG'));esp=[]
    w0=tuple(w)
    for bl in BP: esp.append(bloco(w,bl,tile,FIM.get(bl[0]) or fim_bloco(w0,bl)))
    print('luta',luta.prog(w,tile));luta.elementos(w,tile)
    R['PROG.PRG']=struct.pack('>%dH'%len(w),*w)
    R.update(luta.inimigos(tile)[0])
    return R,esp
FIM={0x60dee:0x62b36,0x59f02:0x5a700}
if __name__=='__main__':
    P=Counter()
    def cont(p):P[p]+=1;return 1
    R,esp=tudo(cont);print('blocos (usado,capacidade)',esp)
    print('faltam',dict(falta));print('não usadas',[k for k in PG if k not in usadas])
    for l in dict.fromkeys(largos): print('largo',l)
    U=set()
    def textos(nome,b=None):
        w=struct.unpack('>%dH'%(len(b)//2),b) if b else words(S+'en/fs/'+nome)
        n=w[0]//2;of=[w[0]+x for x in w[1:n]];mx=max(of);
        return {x-0x212a for x in w[w[0]//2:mx//2] if x>=0x212a}
    for n,b in R.items():
        if n.startswith('MSGD'): U|=textos(n,b)
    for n,bs in(('PROG.PRG',BP),):
        w=struct.unpack('>%dH'%(len(R[n])//2),R[n])
        for bl in bs:
            for x,s in frases(w,bl): U|={y-0x212a for y in s if y>=0x212a}
    U|=luta.usados(R)
    spr=bytearray(open(S+'en/fs/CHIP000F.SPR','rb').read())
    par={}
    for i in range(0x1b,0x607):
        if i in T and len(T[i])==2 and T[i]!='  ': par.setdefault(T[i],i)
    ID={'  ':1}
    for p in P:
        if p in par: ID[p]=par[p];U.add(par[p])
    livres=[i for i in range(0x1b,0x607) if i in T and i not in U]
    nn=[p for p in P if p not in ID];print('pares',len(P),'novos',len(nn),'livres',len(livres))
    for p in sorted(nn):
        i=livres.pop(0);ID[p]=i;spr[i*128:i*128+128]=BD.enctile(BD.comp(p))
    import extra;extra.fonte(spr)
    R,_=tudo(lambda p:ID[p]);R['CHIP000F.SPR']=bytes(spr)
    json.dump(ID,open(S+'out/pares.json','w'),ensure_ascii=False)
    os.makedirs(S+'out/fs',exist_ok=True)
    for n,b in R.items(): open(S+'out/fs/'+n,'wb').write(b)
    R.update(extra.graficos(S))
    import abre;R.update(abre.intro(S));R['PROG.PRG']=abre.titulo(R['PROG.PRG'])
    import logo,letreiros,aviso,telas,miniatura,rotulos
    rd=lambda f:open(S+'en/fs/'+f,'rb').read()
    import creditos;x,_=logo.aplica(creditos.aplica(R['CHIP00B2.SPR']));R['CHIP00B2.SPR'],R['FOPD3200.PRG'],_=letreiros.aplica(x,rd('FOPD3200.PRG'))
    for f in('LOGO_U.PRG','LOGO_E.PRG','LOGO_J.PRG'): R[f]=aviso.aplica(rd(f),rd('SFIX0000.FIX'))
    for f in('TITLE_U.SYS','TITLE_E.SYS','TITLE_J.SYS'): R[f]=miniatura.aplica(rd(f))
    R.update(telas.tudo(S));R['CHIPF001.SPR']=rotulos.aplica(R['CHIPF001.SPR'])
    import batalha;R['CHIPF002.SPR']=batalha.aplica(R.get('CHIPF002.SPR') or rd('CHIPF002.SPR'))
    # última linha das telas de salvar/ler: aproxima as opções para caberem na moldura
    q=bytearray(R['PROG.PRG'])
    for o,v,n in((0x50e5c,9,8),(0x51150,9,8),(0x50e6a,0xf,0xd),(0x5115e,0xf,0xd),(0x51e9c,0x721a,0x71da),(0x51e9e,0x739a,0x731a)):
        assert q[o:o+2]==v.to_bytes(2,'big'),hex(o);q[o:o+2]=n.to_bytes(2,'big')
    R['PROG.PRG']=bytes(q)
    # ---- disco
    from disco import setor,load,files
    raw=open(S+'en/t1.bin','rb').read();d,_=load(S+'en/t1.bin');r=d[16*2048+156:]
    fs={n:(L,Z) for n,L,Z in files(d,int.from_bytes(r[2:6],'little'),int.from_bytes(r[10:14],'little'))}
    rec=[];new=bytearray(raw);maior=[]
    for n,b in R.items():
        L,Z=fs[n]
        if len(b)>Z: maior.append((n,Z,len(b)));raise Exception(maior)
        b=b.ljust(Z,b'\0')
        for i in range((Z+2047)//2048):
            o=(L+i)*2352;old=raw[o:o+2352];c=b[i*2048:i*2048+2048];c+=old[16+len(c):2064]
            if c==old[16:2064]: continue
            s=setor(old[:16],c);new[o:o+2352]=s;rec.append((L+i,zlib.crc32(old),s))
    ds={}
    for l,c,x in rec: assert ds.setdefault(l,(c,x))==(c,x),('setor em conflito',l)
    print('repetidos',len(rec)-len(ds));rec=[(l,c,x) for l,(c,x) in ds.items()]
    rec.sort();open(S+'out/t1.bin','wb').write(new)
    print('setores',len(rec),'crc %08x'%zlib.crc32(new))
    blob=zlib.compress(b''.join(bytes(p^q for p,q in zip(s,raw[l*2352:l*2352+2352])) for l,_,s in rec),9)  # só a diferença (XOR): sem dados do jogo
    h=open(S+'ferramentas/aplicador.html').read().replace('@@TAM@@',str(len(raw))).replace('@@LISTA@@',json.dumps([[a,b,zlib.crc32(s)] for a,b,s in rec])).replace('@@DADOS@@',base64.b64encode(blob).decode())
    open(S+'out/samurai-rpg-ptbr-beta4-aplicador.html','w').write(h);print('html',len(h))
