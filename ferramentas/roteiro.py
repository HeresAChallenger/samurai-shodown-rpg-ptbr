import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from dec import *
ARG={5,6,7,9,0xb,0xd}
def itens(ws):
    """lista de ('t',par) | ('n',) | ('c',cod,arg)"""
    o=[];i=0
    while i<len(ws) and ws[i]!=0xffff:
        x=ws[i]
        if x==0:o.append(('n',))
        elif x<0x100:
            a=None
            if x in ARG:i+=1;a=ws[i]
            o.append(('c',x,a))
        elif 0x212a<=x<0x3000:
            g=x-0x212a
            o.append(('t','  ' if g==1 else (T.get(g) or '<%x>'%g)))
        else:o.append(('t','<%x>'%x))
        i+=1
    return o
def paginas(ws):
    """páginas: dict(spk,txt,cl) ; cl=[(pos,[codigos])] ; opções em 'op'"""
    pg=[];cur=None;col=0;ln=1;op=None;pend=[]
    def nova(s=None):
        nonlocal cur,col,ln
        cur=dict(spk=s,txt='',cl=[]);pg.append(cur);col=0;ln=1
    nova()
    def cod(c):
        if cur['cl'] and cur['cl'][-1][0]==len(cur['txt']): cur['cl'][-1][1].append(c)
        else: cur['cl'].append((len(cur['txt']),[c]))
    fimpag=False
    for it in itens(ws):
        if it[0]=='c' and it[1] in(2,3,0xa):
            if op is None: op=dict(k=it[1],o=[])
            if it[1]!=0xa or not op['o']: op['o'].append('')
            continue
        if op is not None:
            if it[0]=='t': op['o'][-1]+=it[1]
            elif it[0]=='n': op['o'][-1]+='/'
            else: op['o'][-1]+='[%x,%s]'%(it[1],it[2])
            continue
        if it[0]=='c' and it[1] in(6,7):
            if cur['txt'] or cur['cl'] or cur['spk']: nova((it[1],it[2]))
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
def limpa(t): return re.sub(r' +',' ',t).strip()
import re
def texto(pg,op):
    s='|'.join(limpa(p['txt']) for p in pg)
    if op: s+=''.join('>'+limpa(x) for x in op['o'] if limpa(x)) if op['k']!=0xa else '>>'+op['o'][0]
    return s
def lista(f):
    n,off,w=msgs(f);fim=sorted(set(off))+[len(w)*2];r=[]
    for i,o in enumerate(off):
        e=min([x for x in fim if x>o] or [o]);ws=list(w[o//2:e//2])
        if o==max(off) : r.append((i,None,None,ws));continue
        pg,op=paginas(ws);r.append((i,pg,op,ws))
    return r
S0=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
if __name__=='__main__':
    vis={};tot=0;N=0
    os.makedirs(S0+'src',exist_ok=True)
    grupo=sys.argv[1]
    out=[]
    for f in sorted(glob.glob(S0+f'en/fs/MSGD{grupo}*')):
        nm=os.path.basename(f)[4:8];ls=[]
        for i,pg,op,ws in lista(f):
            if pg is None: continue
            s=texto(pg,op)
            if not re.search('[A-Za-z]',s) or s in vis: continue
            vis[s]=1;N+=1;ls.append(f'{N} {s}');tot+=len(s.split())
        if ls: out+=['== '+nm]+ls
    open(S0+f'src/{grupo}.txt','w').write('\n'.join(out)+'\n')
    print(grupo,N,'únicas',tot,'palavras',os.path.getsize(S0+f'src/{grupo}.txt'))
