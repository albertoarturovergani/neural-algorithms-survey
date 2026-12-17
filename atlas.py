"""Computational diagrams for the ten worked formulations in the survey.

Render vector PDF and a PNG preview with Python and Matplotlib 3.11.
Coordinates are in typographical points. Each row has two independent panels.
"""
from pathlib import Path
import math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon

ROOT = Path(__file__).resolve().parent
plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'font.size': 7.3,
    'mathtext.fontset': 'stix', 'pdf.fonttype': 42, 'svg.fonttype': 'none',
    'axes.unicode_minus': False, 'figure.facecolor': 'white',
})
INK, SEA, SLATE = '#18374b', '#006862', '#405a68'
PALE, COOL, GRAY = '#e1f2ef', '#f4f7f9', '#b6c8cf'
W, H = 511.2, 419
fig = plt.figure(figsize=(W/72, H/72))
ax = fig.add_axes([0,0,1,1], xlim=(0,W), ylim=(H,0))
ax.axis('off')
ox = oy = 0


def text(x, y, label, size=7.4, face=INK, bold=False, align='center'):
    return ax.text(ox+x, oy+y, label, color=face, fontsize=size,
                   ha=align, va='center', fontweight='bold' if bold else 'normal',
                   zorder=5)


def rule(path, lw=.73, color=SLATE):
    xs, ys = zip(*path)
    ax.plot([ox+x for x in xs], [oy+y for y in ys], lw=lw, color=color,
            solid_capstyle='butt', solid_joinstyle='round', zorder=1)


def arrow(*path):
    """Draw a polyline with a consistent triangular tip at any angle."""
    (x0,y0),(x,y)=path[-2:]
    d=math.hypot(x-x0,y-y0)
    dx,dy=(x-x0)/d,(y-y0)/d
    u,v=x-4*dx,y-4*dy
    rule([*path[:-1], (u+dx,v+dy)])
    points=[(x,y),(u+1.85*dy,v-1.85*dx),(u-1.85*dy,v+1.85*dx)]
    ax.add_patch(Polygon([(ox+i,oy+j) for i,j in points], closed=True,
                         facecolor=SLATE, edgecolor='none', zorder=2))


def box(x,y,w,label,learned=True,h=16,fs=7.15):
    """A fitted transformation has a solid edge, a prescribed operation dashes."""
    edge,fill=(SEA,PALE) if learned else (SLATE,COOL)
    ax.add_patch(Rectangle((ox+x-w/2,oy+y-h/2),w,h,lw=.8,edgecolor=edge,
                           facecolor=fill,linestyle='-' if learned else (0,(3,1.5)),
                           zorder=3))
    if label:
        text(x,y-.05,label,size=fs,face=edge)


def var(x,y,s,fs=9.7):
    text(x,y-0.1,'$'+s+'$',size=fs)


def head(i,title,desc):
    global ox,oy
    ox=4.5+259*(i%2)
    oy=24+79*(i//2)
    rule([(0,0),(243,0)],.56,GRAY)
    text(0,10,chr(65+i),8.6,SEA,True,'left')
    text(14,10,title,8.35,INK,True,'left')
    text(242,10,desc,7.15,SLATE,False,'right')


# Legend is also legible in grayscale. Variables appear on a white field.
var(10,9,r'z_t')
text(21,9,'Variable',7.4,INK,align='left')
box(95,9,16,'',False,h=10)
text(110,9,'Prescribed operation',7.4,INK,align='left')
box(230,9,16,'',True,h=10)
text(244,9,'Map with fitted parameters',7.4,INK,align='left')
arrow((383,9),(403,9))
text(409,9,'Data dependency',7.4,INK,align='left')
rule([(255.7,24),(255.7,H-5)],.55,GRAY)

# A. The current state, not the next one, determines the emission.
head(0,'HMM','State change and emission')
var(21,46,r's_t=i')
rule([(37,46),(47,46)])
arrow((47,46),(47,32),(62,32))
arrow((47,46),(47,60),(62,60))
box(84,32,44,r'$P_{i\,\cdot}$',fs=9.5)
box(84,60,44,r'$\mu_i,\ \Sigma_i$',fs=9.6)
for y,lab in [(32,'Draw state'),(60,'Gaussian draw')]:
    arrow((106,y),(124,y))
    box(158,y,68,lab,False)
    arrow((192,y),(211,y))
var(223,32,r's_{t+1}')
var(221,60,r'x_t')

# B. A sampled regime selects the affine map. The input also needs z_t.
head(1,'rSLDS','Regime selection')
var(19,32,r's_t,\ z_t')
arrow((34,32),(46,32))
box(73,32,54,r'Gate  $a,r$',fs=7.8)
arrow((100,32),(114,32))
box(138,32,48,r'Draw $j$',False,fs=7.65)
arrow((162,32),(182,32))
var(204,32,r's_{t+1}=j')
var(19,60,r'z_t,\ u_t')
arrow((34,60),(95,60))
box(138,60,86,r'Affine  $A_j,B_j,b_j$',fs=8.05)
arrow((138,40),(138,52))
arrow((181,60),(204,60))
var(218,60,r'z_{t+1}')

# C. Context is fixed, selecting the first variant in the LDS equation.
head(2,'LDS','Context-dependent recurrence')
for y,source,m in [(32,'z_t','A_c'),(60,'u_t','B')]:
    var(20,y,source)
    arrow((31,y),(53,y))
    box(77,y,48,'$'+m+'$',fs=9.9)
    port = 42 if y == 32 else 50
    arrow((101,y),(128,y),(128,port),(152,port))
box(165,46,26,'$+$',False,fs=10)
arrow((178,46),(206,46))
var(220,46,r'z_{t+1}')

# D. Hard masking is fixed; B is estimated and determines the mask.
head(3,'iSSM','Masking of recurrent drive')
for y,source,m in [(32,'z_t','A'),(60,'u_t','B')]:
    var(16,y,source)
    arrow((26,y),(40,y))
    box(56,y,32,'$'+m+'$',fs=9.9)
box(118,32,58,r'Mask  $M_t$',False,fs=7.8)
arrow((72,32),(89,32))
arrow((72,60),(103,60))
var(118,60,r'Bu_t')
arrow((118,52),(118,40))
arrow((147,32),(160,32),(160,42),(171,42))
arrow((132,60),(160,60),(160,50),(171,50))
box(183,46,24,'$+$',False,fs=10)
arrow((195,46),(212,46))
var(225,46,r'z_{t+1}')

# E. Evaluating a field and advancing the state are distinct operations.
head(4,'SINDy','Sparse field and integration')
var(17,32,r'x(t)')
arrow((31,32),(43,32))
box(76,32,66,r'Library  $\Theta$',False,fs=7.7)
arrow((109,32),(125,32))
box(157,32,64,r'Weights  $\Xi$',fs=7.7)
arrow((189,32),(207,32))
var(222,32,r'\dot{x}(t)')
arrow((17,40),(17,60),(125,60))
arrow((222,40),(222,46),(157,46),(157,52))
box(157,60,64,'Euler step',False)
arrow((189,60),(199,60))
var(218,60,r'x(t+\Delta)',9.3)

# F. Factors are a projection, not the state fed into the generator.
head(5,'LFADS','Generator and factor readout')
var(22,32,r'g_{t-1},\,v_t')
arrow((43,32),(56,32))
box(85,32,58,r'Generator $F_\theta$',fs=7.15)
arrow((114,32),(125,32))
var(134,32,r'g_t')
arrow((134,40),(134,52))
box(134,60,38,r'$W_f$',fs=9.3)
arrow((153,60),(207,60))
var(219,60,r'f_t')
arrow((144,32),(155,32))
box(176,32,42,r'$F_\theta(\cdot,v_{t+1})$',fs=8.6)
arrow((197,32),(207,32))
var(222,32,r'g_{t+1}')

# G. The tanh map precedes the recurrent weights.
head(6,'Task-trained RNN','Leaky dynamics')
var(14,32,r'h')
arrow((23,32),(36,32))
box(56,32,40,r'$\tanh$',False,fs=8.6)
arrow((76,32),(92,32))
box(109,32,34,r'$J$',fs=9.5)
var(14,60,r'u')
arrow((23,60),(78,60))
box(109,60,62,r'$Bu+b$',fs=9.1)
arrow((126,32),(152,32),(152,42),(164,42))
arrow((140,60),(152,60),(152,50),(164,50))
box(181,46,34,r'$\sum-h$',False,fs=8.8)
arrow((198,46),(216,46))
var(227,46,r'\tau\dot{h}')
# Leak also reads h.
arrow((14,25),(14,19),(181,19),(181,38))

# H. The latent state determines both outputs independently of its drift.
head(7,'LCI','Circuit and joint readouts')
var(15,32,r'z,\,u')
arrow((29,32),(42,32))
box(75,32,66,r'$Wz+Bu$',fs=9)
arrow((108,32),(122,32))
box(157,32,70,r'$\mathrm{ReLU}(\cdot)-z$',False,fs=8.8)
arrow((192,32),(212,32))
var(221,32,r'\dot z')
arrow((8,25),(8,19),(157,19),(157,24))
var(15,60,r'z')
arrow((25,60),(42,60))
box(75,60,66,r'$Qz+b$',fs=9)
arrow((108,60),(122,60))
var(130,60,r'\hat x')
var(150,60,r'z')
arrow((158,60),(171,60))
box(186,60,30,r'$C$',fs=9)
arrow((201,60),(213,60))
var(222,60,r'\hat y')

# I. This illustrates the case in which the convolution is estimated.
head(8,'Feedforward CNN','Feature maps by layer')
var(17,32,r'h_{\ell-1}')
arrow((32,32),(45,32))
box(79,32,68,r'Filter  $K_\ell,b_\ell$',fs=7.8)
arrow((113,32),(129,32))
box(162,32,66,r'$\phi_\ell$, then $P_\ell$',False,fs=7.8)
arrow((195,32),(211,32))
var(221,32,r'h_\ell')
arrow((221,40),(221,60),(195,60))
box(162,60,66,r'Readout  $g_i$',fs=7.8)
arrow((129,60),(109,60))
var(97,60,r'\hat\lambda_i')

# J. Neighborhood and synchronous clock specified, local firing rule calibrated.
head(9,'Binary CA','Local probabilistic update')
var(13,32,r's(t)')
arrow((25,32),(35,32))
box(78,32,86,r'Neighborhood  $\mathcal{N}_i$',False,fs=7.3)
arrow((121,32),(150,32))
box(172,32,44,r'Rule  $p_i$',fs=7.65)
var(13,60,r'u_t')
arrow((24,60),(136,60),(136,37),(150,37))
arrow((172,40),(172,52))
box(172,60,52,'Bernoulli',False)
arrow((198,60),(209,60))
var(225,60,r's_i(t+1)',9.2)

if __name__ == '__main__':
    fig.savefig(ROOT/'atlas.pdf', metadata={'Title':'Ten model updates and their computational dependencies','CreationDate':None})
    fig.savefig(ROOT/'atlas.png', dpi=205)
