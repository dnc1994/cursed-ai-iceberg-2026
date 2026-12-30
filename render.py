import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G, zoom
W,T=1600,620; N=9; H=T*N
WL=2*T  # waterline
rng=np.random.default_rng(11)
def fbm(cx,cy,oct=6,ridge=False,seed=0,gain=.5):
    r=np.random.default_rng(seed); out=np.zeros((H,W),np.float32); a=1;s=0
    for o in range(oct):
        gx=max(2,int(cx*2**o)); gy=max(2,int(cy*2**o))
        if gx>W or gy>H: break
        g=r.random((gy+4,gx+4)).astype(np.float32)
        z=zoom(g,((H)/(gy)*1.0,(W)/(gx)*1.0),order=3 if o<4 else 1)[:H,:W]
        n=z*2-1
        if ridge: n=1-2*np.abs(n)
        out+=a*n; s+=a; a*=gain
    return out/s
y,x=np.mgrid[0:H,0:W].astype(np.float32)
xx=(x-W/2)/(W/2)           # -1..1
yy=y/T                      # tiers
warp=fbm(5,28,6,seed=1); warp2=fbm(9,48,6,seed=2,ridge=True)
# silhouette half widths, left/right, by depth
ky=[1.0,1.13,1.3,1.5,1.75,2.0,2.2,2.6,3.1,3.7,4.3,4.8,5.15,5.4,5.55]
L =[0,.10,.17,.30,.52,.74,.80,.86,.80,.70,.52,.36,.20,.09,0]
R =[0,.07,.15,.22,.40,.62,.76,.84,.86,.74,.58,.40,.26,.10,0]
off=np.interp(yy,[1,1.6,2.2,4,5.6],[.06,.02,0,.03,-.05])
l=np.interp(yy,ky,L); r=np.interp(yy,ky,R)
xc=xx-off+warp*.10+warp2*.035
hw=np.where(xc<0,l,r)
u=np.where(hw>0,np.abs(xc)/np.maximum(hw,1e-3),9)
# second small peak on the left
xp=xx+.52+warp*.07+warp2*.03; pw=np.interp(yy,[1.36,1.5,1.75,2.0],[0,.07,.16,.26])
u2=np.where((yy>1.36)&(yy<2.02)&(pw>0),np.abs(xp)/np.maximum(pw,1e-3),9)
um=np.minimum(u,u2); mask=G((um<1).astype(np.float32),.9)
z=np.maximum(np.sqrt(np.clip(1-u**2,0,1))*hw,np.sqrt(np.clip(1-u2**2,0,1))*pw)
# facets: tilted voronoi planes
def facets(n,seed,amp):
    from scipy.spatial import cKDTree
    q=np.random.default_rng(seed); P=np.c_[q.random(n)*W,q.random(n)*H]
    k=cKDTree(P); wx=x+warp2*55; wy=y+warp*70
    _,i=k.query(np.c_[wx.ravel()[::1],wy.ravel()],workers=-1)
    s=q.normal(size=(n,2))*amp
    d=((wx.ravel()-P[i,0])*s[i,0]+(wy.ravel()-P[i,1])*s[i,1])
    return d.reshape(H,W).astype(np.float32)
f=facets(300,3,1)*.62+facets(1500,4,1)*.42
rough=fbm(14,76,6,seed=5,ridge=True,gain=.55)
h=z*W*.36+f*.62+rough*10
h=G(h,1.5)
gy,gx=np.gradient(h); nz=1/np.sqrt(gx**2+gy**2+1); nx=-gx*nz; ny=-gy*nz
def light(v):
    v=np.array(v,float);v/=np.linalg.norm(v);return np.clip(nx*v[0]+ny*v[1]+nz*v[2],0,1)
key=light([-.62,-.6,.5]); top=light([0,-1,.25])
ao=np.clip((h-G(h,22))/26,-1,1)
def mix(a,b,t): return a+(b-a)*t[...,None]
C=lambda s:np.array([int(s[i:i+2],16)/255 for i in(0,2,4)],np.float32)
def ramp(v,pts):
    return np.stack([np.interp(v,[p[0] for p in pts],[C(p[1])[c] for p in pts]) for c in range(3)],-1).astype(np.float32)
# sky
cl=fbm(3,40,7,seed=7,gain=.6); st=fbm(2.2,9*2.2,6,seed=8)
sky=ramp(yy,[(0,'0a3f9e'),(.8,'1660c4'),(1.5,'3d8bdc'),(2,'8fc3ee')])
c=np.clip((cl*.9+st*.9)*1.5+.02,0,1)**1.3*.62
sky=mix(sky,C('ffffff')[None,None],c)
# water
wat=ramp(yy,[(2,'2f8fc0'),(2.12,'1a6fae'),(2.6,'0f4f93'),(3.5,'0a356f'),(4.6,'07224f'),(5.6,'041434'),(6.6,'020a1e'),(7.6,'01040d'),(9,'000206')])
ang=(xx+.35)/(yy-1.2).clip(.3)
sh=np.interp(ang,np.linspace(-3,3,700),G(rng.random(700),3)); sh=(sh-sh.min())/(np.ptp(sh)+1e-6)
fall=np.clip(np.exp(-(yy-2)/1.05),0,1)*(yy>2)
wat+=(sh**2*fall*.22)[...,None]*C('9fe0ff')
wat+=(fbm(6,30,6,seed=9)*.035*np.clip((8.5-yy)/6,0,1))[...,None]*C('6fb4e8')
bg=np.where((yy<2)[...,None],sky,wat)
# ice above
s=np.clip(key*1.12+ao*.22,0,1)
ice=ramp(s,[(0,'2a5f96'),(.3,'5d93c2'),(.55,'a9cbe2'),(.8,'e6f1f6'),(1,'ffffff')])*np.array([.74,.78,.83],np.float32)
# ice below
d=np.clip((yy-2)/3.6,0,1)
s2=np.clip(key*.75+top*.35+ao*.28,0,1)
ib=ramp(s2,[(0,'07376b'),(.35,'1b74a8'),(.65,'55b6d3'),(1,'d2f6fa')])
dim=np.clip(1.0-d*1.02,0.05,1)**1.15
ib=ib*(dim[...,None]*np.stack([1-d*.65,1-d*.28,np.ones_like(d)],-1))
ib=ib*.86+wat*.30
rim=np.clip((um-.8)/.2,0,1)**2*(yy>2)
ib=mix(ib,wat*1.25,rim*.6)
ic=np.where((yy<2)[...,None],ice,ib)
img=bg*(1-mask[...,None])+ic*mask[...,None]
# waterline
wob=WL+G(rng.normal(size=W),6)*6
dy=y-wob[None,:]
rip=fbm(14,400,4,seed=12)
band=np.exp(-(dy/3.0)**2); img=mix(img,C('eaf8ff')[None,None],band*.75)
near=((dy>0)&(dy<70))*np.exp(-np.clip(dy,0,99)/26); img+= (near*(rip*1.6)*.35)[...,None]
# sea floor + drowned datacentre in last tier
fl=H-150+fbm(4,2,5,seed=13)[H//2]*70+np.interp(np.arange(W),[0,500,1100,W],[-40,30,20,-60])
floor=y>fl[None,:]
fd=np.clip((y-fl[None,:])/150,0,1)
fc=mix(np.broadcast_to(C('06182a'),(H,W,3)).copy(),C('010409')[None,None],fd)*(1+rough[...,None]*.5)
img=np.where(floor[...,None],fc,img)
glow=np.zeros((H,W,3),np.float32); q=np.random.default_rng(21)
X=60
while X<W-70:
    w=int(q.integers(34,58)); hh=int(q.integers(95,250)*(1.0 if 420<X<1200 else .7)); base=int(fl[min(W-1,X+w//2)])+16; t=base-hh
    if q.random()<.86:
        g=np.linspace(1.25,.65,w)[None,:,None]
        img[t:base,X:X+w]=C('0a1c2e')*g; img[t:t+2,X:X+w]=C('1c4260'); img[t:base,X:X+1]=C('1a3c58')
        for ry in range(t+8,base-8,8):
            img[ry+5:ry+6,X+3:X+w-3]=C('040c16')
            for rx in range(X+6,X+w-6,5):
                p=q.random()
                if p<.34: col=C('39e6c8') if p<.25 else C('ffb347') if p<.32 else C('ff4d4d'); glow[ry:ry+2,rx:rx+2]=col*q.uniform(.5,1)
    X+=w+int(q.integers(3,9) if q.random()<.8 else q.integers(30,70))
b=np.stack([G(glow[...,c],14) for c in range(3)],-1); b2=np.stack([G(glow[...,c],2) for c in range(3)],-1)
img+=glow+b*3.4+b2*1.2
# marine snow, bathysphere-lit specks
sn=np.zeros((H,W),np.float32); k=1500; sy=(q.random(k)*(H-WL-60)+WL+50).astype(int); sx=q.integers(0,W,k); sn[sy,sx]=q.random(k)**3
sn=sn*.8+G(sn,1.3)*5; img+=(sn*np.clip(.5-(yy-5.5)*.05,.2,.5))[...,None]*C('bfe6ff')
img+=q.normal(size=(H,W,1))*.010
img=(np.clip(img,0,1)*255).astype(np.uint8)
for i in range(N): Image.fromarray(img[i*T:(i+1)*T]).save(f'public/t{i}.jpg',quality=80,optimize=True,progressive=True)
