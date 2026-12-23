from fast import *
from scipy.optimize import least_squares
r=np.random.default_rng(9)
def su2(x): q=x/np.linalg.norm(x);w,a,b,c=q;return np.array([[w-1j*c,-b-1j*a],[b-1j*a,w+1j*c]])
z=np.array([0,0,1.])
P=lambda x:[su2(x[4*k:4*k+4]) for k in range(4)]
def gate(x): u,v,a,b=P(x);return np.kron(u,v)@gpq(z,z)@np.kron(a,b)
def kap(x): u,v,a,b=P(x);return ((rotm(v)@z@(rotm(a).T@z))**2+(rotm(u)@z@(rotm(b).T@z))**2)/2
def f(x):
    g=gate(x);a,b=np.kron(g,I2),np.kron(I2,g);d=(a@b@a-b@a@b).ravel();return np.r_[d.real,d.imag]
S=[]
for i in range(300):
    s=least_squares(f,r.standard_normal(16),xtol=1e-15,ftol=1e-15,gtol=1e-15,max_nfev=300)
    if np.linalg.norm(s.fun)<1e-8: S.append((kap(s.x),gate(s.x)))
k=np.array([a for a,_ in S]);print(len(S),'kappa min/max',k.min() if len(k) else None,k.max() if len(k) else None);print(np.histogram(k,bins=5))
sd=[seed(FRESH,i) for i in range(192)];L=locals_for(sd,16,10)
for a,g in S[:12]: print(round(a,6),round(ev(L,g,10,[10])[10].mean(),4))
# iSWAP class: YBE-exact conjugates vs general dressings
c=[];d=[]
for i in range(25):
    u,v=haar_u(r,2),haar_u(r,2);g=np.kron(u,u)@ISWAP@np.kron(u,u).conj().T;h=np.kron(u,v)@ISWAP
    c.append((ybe_residual(g),ev(L,g,10,[4])[4].mean()));d.append((ybe_residual(h),ev(L,h,10,[4])[4].mean()))
print('iswap conj',np.array(c).max(0),np.mean([x[1] for x in c]),'dressed',np.array(d).min(0),np.mean([x[1] for x in d]))
