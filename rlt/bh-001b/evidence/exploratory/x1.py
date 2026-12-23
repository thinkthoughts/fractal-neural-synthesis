from fast import *
sd=[seed(FRESH,i) for i in range(192)]
L=locals_for(sd,16,10);a=run(L[:4],DRESSED,10,16);b=ev(L[:4],DRESSED,10,[16])['st'];print('C vs numpy',np.abs(a-b).max())
t=time.time();ev(L,R,10,[10,16]);print(time.time()-t)
r=np.random.default_rng(5);unit=lambda:(lambda v:v/np.linalg.norm(v))(r.standard_normal(3))
rows=[]
for i in range(150):
    p,q=unit(),unit();u,v=haar_u(r,2),haar_u(r,2)
    if i<40:u=v=np.eye(2)
    g=np.kron(u,v)@gpq(p,q);c1,c2=(rotm(v)@q@p)**2,(rotm(u)@p@q)**2
    e=ev(L,g,10,[10])[10].mean();rows.append((i<40,ybe_residual(g),c1,c2,e))
a=np.array(rows,float);from scipy.stats import spearmanr
d=a[40:];print('dressed: resid',spearmanr(d[:,1],d[:,4]).statistic,'kappa',spearmanr((d[:,2]+d[:,3]),d[:,4]).statistic,'c1',spearmanr(d[:,2],d[:,4]).statistic,'c2',spearmanr(d[:,3],d[:,4]).statistic)
A=np.c_[np.ones(150),(a[:,2]+a[:,3])/2];co,_,_,_=np.linalg.lstsq(A,a[:,4],rcond=None);res=a[:,4]-A@co;print(co,'R2',1-res.var()/a[:,4].var(),'resid mean undressed/dressed',res[:40].mean(),res[40:].mean())
for nm,g in dict(R=R,CNOT=CNOT,CZ=CZ,ISWAP=ISWAP,ZZ=gpq([0,0,1],[0,0,1]),ZX=gpq([0,0,1],[1,0,0])).items():print(nm,round(ybe_residual(g),3),ev(L,g,10,[10])[10].mean())
