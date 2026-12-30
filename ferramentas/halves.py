import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from spr import *
from collections import defaultdict
t=tiles(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../en/fs/CHIP000F.SPR','rb').read())
fg=np.where(t<=6,t,0)
bg=np.full((16,16),255,np.uint8)
for i in range(0x5a,0x607):
    m=(t[i]>6);bg[m]=t[i][m]
L=defaultdict(list);R=defaultdict(list)
for i in range(0xb,0x607):
    L[fg[i][:,:8].tobytes()].append(i);R[fg[i][:,8:].tobytes()].append(i)
if __name__=='__main__':
    print(len(L),len(R),'bg holes',(bg==255).sum())
    im=[]
    for D in (L,R):
        ks=sorted(D,key=lambda k:D[k][0]);
        im+= [np.pad(np.frombuffer(k,np.uint8).reshape(16,8),((0,0),(4,4)))*2 for k in ks]
        im+= [np.zeros((16,16),np.uint8)]*(-len(im)%32)
    sheet(np.array(im),'/tmp/halves.png',0,32,2)
    for D in(L,R): print([ (hex(D[k][0]),len(D[k])) for k in sorted(D,key=lambda k:D[k][0])])
