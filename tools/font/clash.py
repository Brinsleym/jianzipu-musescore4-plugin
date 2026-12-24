# distance between every left-hand block and every stroke below it
from view import *
from concurrent.futures import ProcessPoolExecutor
def pts(n,k=500): return outline(sk(n),k)
def run(b):
    F=field(sk(b)); out=[]
    for l,P in LP.items():
        if (b[0]=='h')!=l.startswith('lh.'): continue
        o='.s.0.0' in l
        if o!=(('.o' in b)): continue
        d=F[np.clip(((P[:,1]-Y0)/RES).astype(int),0,NY-1),np.clip(((P[:,0]-X0)/RES).astype(int),0,NX-1)]; i=d.argmin(); out.append((round(float(d[i])),b,l,int(P[i][0]),int(P[i][1])))
    return out
LP={}
def init():
    for n in R:
        if n.startswith(('l.','lh.')): LP[n]=pts(n)
if __name__=='__main__':
    B=[n for n in R if n.split('.')[0] in('b','h','li') and n.split('.')[3] in('l','o') or n=='sg.qia.l']
    with ProcessPoolExecutor(initializer=init) as ex: A=[x for r in ex.map(run,B,chunksize=8) for x in r]
    print(len(A),'pairs'); A.sort()
    from collections import Counter
    for lim in (1,10,15,20,25): print(lim,sum(a[0]<lim for a in A))
    print('by stroke',Counter('.'.join([a[1].split('.')[0],a[1].split('.')[1] if a[1][0]!='l' else '',*a[1].split('.')[3:]]) for a in A if a[0]<16).most_common(40))
    print('by left',Counter('.'.join(a[2].split('.')[:2]) for a in A if a[0]<16).most_common()); print(A[:12])
