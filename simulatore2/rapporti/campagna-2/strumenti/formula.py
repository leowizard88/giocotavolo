# formula.py : curva del costo giusto, dalle creature sonda delle due campagne (40.000 + 16.000 partite)
import re,json,numpy as np
S='/tmp/claude-0/s/475558273037/scratchpad/'
def corpi(f): return {(int(m[1]),int(m[2]),int(m[3])):(float(m[4]),float(m[5])) for m in re.finditer(r'^\s+(\d): (\d+)/(\d+) ([+-][\d.]+) ±([\d.]+)',open(S+f).read(),re.M)}
A,B=corpi('sonde.txt'),corpi('t1sonde.txt'); K=[k for k in A if k in B]
y=np.array([(A[k][0]/A[k][1]**2+B[k][0]/B[k][1]**2)/(1/A[k][1]**2+1/B[k][1]**2) for k in K]); c,a,v=[np.array([k[i] for k in K],float) for i in range(3)]
def fit(X): b,*_=np.linalg.lstsq(X,y,rcond=None); p=X@b; return b,1-((y-p)**2).sum()/((y-y.mean())**2).sum(),np.abs(y-p).max(),np.sqrt(((y-p)**2).mean())
L=fit(np.c_[np.ones(len(K)),c,a,v]); print('lineare',L); Q=fit(np.c_[np.ones(len(K)),c,a,v,a*a,v*v]); print('attacco e vita quadrati',Q); Z=fit(np.c_[np.ones(len(K)),c,c*c,a,v,a*a,v*v]); print('tutto',Z)
b=Q[0]; f=lambda c,s:max(b[0]+b[1]*c+b[2]*x+b[3]*(s-x)+b[4]*x*x+b[5]*(s-x)**2 for x in ((s+1)//2,))
for t in (1,2,3,4): print(t,[next((s for s in range(1,20) if f(c,s)>=t),None) for c in range(1,7)])
json.dump(dict(lin=list(L[0]),lin_r2=L[1],q=list(b),q_r2=Q[1],q_max=Q[2],q_rms=Q[3],n=len(K)),open(S+'formula.json','w'))
