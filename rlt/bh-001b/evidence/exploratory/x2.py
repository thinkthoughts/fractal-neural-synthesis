from fast import *
from scipy.optimize import least_squares
r=np.random.default_rng(9)
def su2(x): q=x/np.linalg.norm(x);w,a,b,c=q;return np.array([[w-1j*c,-b-1j*a],[b-1j*a,w+1j*c]])
z=np.array([0,0,1.])
def gate(x): return np.kron(su2(x[:4]),su2(x[4:]))@gpq(z,z)
def f(x):
    g=gate(x);a,b=np.kron(g,I2),np.kron(I2,g);d=(a@b@a-b@a@b).ravel();return np.r_[d.real,d.imag]
ks=[];traces=[]
for i in range(200):
    s=least_squares(f,r.standard_normal(8),xtol=1e-15,ftol=1e-15,gtol=1e-15)
    if np.linalg.norm(s.fun)<1e-9: ks.append(kappa(z,z,su2(s.x[:4]),su2(s.x[4:]))); traces.append(gate(s.x))
ks=np.array(ks);print('YBE solutions in dressed CNOT class',len(ks),'kappa histogram',np.histogram(ks,bins=[-1e-9,1e-6,.25,.5,.75,.999999,1.1]))
sd=[seed(FRESH,i) for i in range(192)];L=locals_for(sd,16,10)
for lo,hi in((-1,1e-6),(1e-6,.5),(.5,2)):
    g=[t for t,k in zip(traces,ks) if lo<k<=hi][:15]
    if g: print(lo,hi,len(g),np.round([ev(L,t,10,[10])[10].mean() for t in g],3), 'k',np.round([k for k in ks if lo<k<=hi][:15],3))
