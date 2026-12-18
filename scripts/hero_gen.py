# Hero generator: draws the eight views (five right-facing + three left-facing) x three walk frames at 32x48 and writes scripts/hero_views.mjs
# (plus assets/hero-<view>-<n>.png when Pillow is installed). Run:  python3 scripts/hero_gen.py
# Original character: long black hair swept back with a white streak, tied at the nape with a jade band into a ponytail, a black-and-white goatee (mustache joined to a chin beard
# around the mouth), green eyes, a violet coat with a jade sash, a black pauldron, white collar and cuffs, black boots.
# Every sprite is built from small shapes plus hand-placed pixels, so edit the lists below and re-run to change the hero.
# Original hero, 32x48 cells, 8 views x 3 frames (the left-facing views are drawn, not mirrored: see LEFT and patch_left). Palette: violet + jade, black/white hair, goatee (Van Dyke ring), green eyes.
import json, os, sys
try:
    from PIL import Image
except ImportError:
    Image = None
W,H=32,48
BROW=2   # eyebrow style: 0 = two lines (forehead brow + lid line), 1 = forehead brow only, 2 = one line on the eye (shipped), 3 = one brow line just above the eye
EYUP=1   # raise the eyes and the line over them by this many rows (smaller forehead)
NOSE=1   # 1 = draw the nose, 0 = eyes and mouth only
ISO=1    # 2:1 isometric steps on the 3/4 bodies (shipped); 0 = flat
TURN=1   # 3/4 view alignment: 1 = shipped (smooth cheek, neck follows the face, head turned further on the back 3/4); 0 = old look; 2/3 = stronger chest turn
PAL={'o':'#17122a','h':'#262636','m':'#4b4f78','s':'#101018','w':'#f6f8ff',
 'k':'#f0b98d','K':'#ffd9b8','j':'#c98863','J':'#8f4f45',
 'e':'#1a1428','x':'#f3f1ff','g':'#3fb36a','G':'#8fe3a0',
 'W':'#f3f1ff','V':'#cfcbe6','U':'#9d98bd','B':'#2c2740','N':'#46405f','Z':'#17142a','S':'#d9dcec',
 '1':'#c7a4ff','2':'#9a6be0','3':'#7a47c2','4':'#56308f','5':'#3a2068','a':'#8fe3a0','b':'#3fb36a','c':'#237a4a'}
class Cv:
    def __init__(s): s.g=[['.']*W for _ in range(H)]
    def P(s,x,y,c):
        if 0<=x<W and 0<=y<H: s.g[y][x]=c
    def R(s,x0,y0,x1,y1,c):
        for y in range(y0,y1+1):
            for x in range(x0,x1+1): s.P(x,y,c)
    def stamp(s,o,dx=0,dy=0):
        for y in range(H):
            for x in range(W):
                if o.g[y][x]!='.': s.P(x+dx,y+dy,o.g[y][x])
    def mirror(s): s.g=[r[::-1] for r in s.g]
# ---------------------------------------------------------------- heads (20 cols x 22 rows, placed at ox,oy)
# Hair: swept back off the forehead, longer, gathered at the nape and tied with a jade band into a ponytail (see tail()).
def hd():  # blank 22x20 grid
    return [['.']*20 for _ in range(22)]
def fill(h,r,c0,c1,ch):
    for c in range(c0,c1+1):
        if 0<=c<20 and 0<=r<22: h[r][c]=ch
def squash(ext):  # lower the dome: old rows 0..4 become 3..7 (three rows of plain dome are dropped), the rest stay
    n={}
    for r,v in ext.items():
        if r<=4: n[r+3]=v
        elif r>=8: n[r]=v
    return n
def mass(h,ext,ch='h'):
    for r,(a,b) in squash(ext).items(): fill(h,r,a,b,ch)
FH={0:(6,13),1:(4,15),2:(3,16),3:(2,17),4:(2,17),5:(1,18),6:(1,18),7:(1,18),8:(1,18),9:(1,18),10:(2,17),11:(2,17),12:(2,17),13:(2,17),14:(2,17),15:(2,17)}
FH3={0:(7,14),1:(5,16),2:(3,17),3:(2,17),4:(1,18),5:(0,18),6:(0,18),7:(0,18),8:(0,18),9:(0,18),10:(0,17),11:(0,17),12:(0,17),13:(1,17),14:(1,17),15:(2,17),16:(3,5),17:(4,6)}
def head_front(q3=False):
    h=hd()
    ext=FH3 if q3 else FH
    if q3 and TURN>=3: ext={r:(a,min(b,17 if r<10 else 16)) for r,(a,b) in FH3.items()}
    mass(h,ext)
    if not q3:
        arch={9:(6,13),10:(4,15),11:(3,16)}
        L={12:3,13:3,14:3,15:3,16:3,17:4,18:5,19:6,20:7}; R={12:16,13:16,14:16,15:16,16:16,17:15,18:14,19:13,20:12}
        sh=0
    else:
        arch={9:(8,14),10:(6,16),11:(5,17)}
        L={12:5,13:5,14:5,15:5,16:5,17:6,18:7,19:8,20:9}; R={12:17,13:17,14:17,15:18,16:18,17:17,18:16,19:15,20:13}
        if TURN>=1: R={12:17,13:17,14:17,15:17,16:17,17:16,18:15,19:14,20:13}
        sh=2
    for r,(a_,b_) in arch.items(): fill(h,r,a_,b_,'k')
    for r in range(12,21): fill(h,r,L[r],R[r],'k')
    if not q3:
        for r in (13,14,15): h[r][1]='j';h[r][18]='j';h[r][2]='h' if r<15 else 'j';h[r][17]='h' if r<15 else 'j'
    else:
        for r in (13,14,15): h[r][4]='j'
    def P(c,r,ch): h[r][c]=ch
    # forehead shade under the hairline
    for c in (arch[9][0]+2,arch[9][0]+3): P(c,9,'K')
    e0=4+sh;u=EYUP
    for (ec,w) in ((e0,4),(12+sh,4 if not q3 else 3)):
        if BROW in (0,2):
            for i in range(w): P(ec+i,13-u,'e')
        if w==4:
            for i,ch in enumerate('xegx' if ec==e0 else 'xgex'): P(ec+i,14-u,ch)
            P(ec+1,15-u,'g' if ec==e0 else 'G');P(ec+2,15-u,'G' if ec==e0 else 'g')
        else:
            for i,ch in enumerate('xge'): P(ec+i,14-u,ch)
            P(ec+1,15-u,'g')
    br={0:11,1:11,2:None,3:12-EYUP}[BROW]
    if br is not None:
        for c in (5+sh,6+sh,7+sh): P(c,br,'s')
        for c in ((12+sh,13+sh,14+sh) if not q3 else (13+sh,14+sh)): P(c,br,'s')
    if NOSE: P(9+sh,15-(1 if EYUP>=2 else 0),'j');P(10+sh,15-(1 if EYUP>=2 else 0),'j')
    for c in range(7+sh,13+sh): P(c,16,'h')
    P(7+sh,17,'h');P(12+sh,17,'h')
    for c in range(8+sh,12+sh): P(c,17,'J')
    for c in range(7+sh,13+sh): P(c,18,'h')
    for c in range(8+sh,12+sh): P(c,19,'h')
    for c in (9+sh,10+sh): P(c,20,'h')
    P(9+sh,19,'w');P(9+sh,20,'w')
    return h
BH={0:(6,13),1:(4,15),2:(3,16),3:(2,17),4:(2,17),5:(1,18),6:(1,18),7:(1,18),8:(1,18),9:(1,18),10:(1,18),11:(1,18),12:(1,18),13:(2,17),14:(3,16),15:(4,15),16:(5,14),17:(7,12),18:(7,12)}
BH3={0:(5,12),1:(3,14),2:(2,15),3:(1,16),4:(1,16),5:(0,17),6:(0,17),7:(0,17),8:(0,17),9:(0,17),10:(0,17),11:(0,16),12:(0,16),13:(1,16),14:(2,15),15:(3,13),16:(4,12),17:(5,10),18:(5,10)}
def head_back(q3=False):
    h=hd()
    mass(h,BH3 if q3 else BH)
    if not q3:
        for r in (12,13,14): h[r][1]='j';h[r][18]='j'
        for r in (17,18,19): h[r][6]='j';h[r][13]='j'
        fill(h,15,4,5,'j') if False else None
        fill(h,20,6,13,'j')
    else:
        for r in (12,13,14): h[r][15]='k';h[r][16]='j'
        if TURN<1: h[14][17]='k';h[15][17]='k'
        for r in (17,18,19): h[r][4]='j';h[r][11]='j'
        fill(h,20,4,11,'j')
    return h
SHH={0:(6,12),1:(4,14),2:(3,15),3:(2,16),4:(1,17),5:(1,17),6:(1,17),7:(1,17),8:(1,16),9:(1,15),10:(1,14),11:(1,13),12:(1,12),13:(1,11),14:(2,10),15:(2,9),16:(2,6),17:(2,4),18:(2,4)}
def head_side():
    h=hd()
    mass(h,SHH)
    skin={9:(16,18),10:(15,18),11:(14,18),12:(13,18),13:(12,18),14:(12,18),15:(11,19),16:(11,19),17:(10,18),18:(9,18),19:(8,17),20:(8,16)}
    if not NOSE: skin[15]=(11,18);skin[16]=(11,18)
    for r,(a_,b_) in skin.items(): fill(h,r,a_,b_,'k')
    for r in (13,14,15): h[r][9]='j';h[r][10]='j';h[r][11]='k' if r!=15 else 'j'
    br={0:11,1:11,2:None,3:12-EYUP}[BROW]
    u=EYUP
    if br is not None:
        for c in (15,16,17): h[br][c]='s'
    if BROW in (0,2):
        for c in (15,16,17): h[13-u][c]='e'
    h[14-u][15]='x';h[14-u][16]='g';h[14-u][17]='e';h[15-u][16]='G';h[15-u][15]='g'
    h[15][12]='j'
    for c in (15,16,17,18): h[16][c]='h'
    h[17][15]='h';h[17][16]='J';h[17][17]='J';h[17][18]='J'
    for c in (14,15,16,17,18): h[18][c]='h'
    for c in (14,15,16,17): h[19][c]='h'
    for c in (14,15,16): h[20][c]='h'
    h[19][14]='w';h[20][14]='w'
    for (c,r) in [(10,17),(9,18),(8,19)]: h[r][c]='j'
    return h
# ---------------------------------------------------------------- ponytail (absolute sprite coordinates)
def tie(c,x,y,w=4):
    for i in range(w): c.P(x+i,y,'a' if i==0 else 'b');c.P(x+i,y+1,'b' if i==0 else 'c')
def tail(view,f,ox):
    c=Cv();sway=(0,1,-1)[f]
    if view in ('back','back3q'):
        x0=ox+7 if view=='back' else ox+5
        tie(c,x0,18,6)
        lean=(lambda y:0 if y<23 else (-1 if y<26 else -2)) if (view=='back3q' and TURN>=1) else (lambda y:0)
        rows=[(20,6),(21,6),(22,6),(23,6),(24,5),(25,5),(26,5),(27,4),(28,3),(29,2)]
        for (y,w) in rows:
            s_=sway*max(0,y-23)//3+lean(y)
            c.R(x0+s_,y,x0+s_+w-1,y,'h')
            if y%2==0: c.P(x0+s_+1,y,'s')
            if y%3==1: c.P(x0+s_+w-2,y,'s')
            if 21<=y<=26: c.P(x0+s_+w-1,y,'m')
        for y in (22,23,24,25,26,27): c.P(x0+(sway*max(0,y-23)//3)+lean(y)+2,y,'w')   # white streak running down the tail
        c.P(x0-1,20,'b');c.P(x0-1,21,'c')   # ribbon end
        c.P(x0+6,20,'b');c.P(x0+6,21,'c')
    elif view=='side':
        x0=7
        tie(c,x0,18)
        rows=[(20,4),(21,4),(22,4),(23,4),(24,4),(25,4),(26,3),(27,3),(28,2),(29,1)]
        for (y,w) in rows:
            s=-1 if y>=24 else 0
            s+=sway*max(0,y-23)//3
            c.R(x0-1+s,y,x0-1+s+w-1,y,'h')
            if y>20 and y<28: c.P(x0-1+s+1,y,'w')
            if w==4 and y%2==1: c.P(x0-1+s+w-1,y,'s')
        c.P(x0-2,20,'b');c.P(x0-2,21,'c')
    elif view=='front3q':
        x0=ox+4
        tie(c,x0,19,3)
        for (y,w) in [(21,3),(22,3),(23,3),(24,3)]: c.R(x0,y,x0+w-1,y,'h')
    return c
# ---------------------------------------------------------------- bodies
def legs_fb(f,dx=0):
    c=Cv();lf,rf=f==1,f==2
    for (x0,left) in ((11+dx,True),(17+dx,False)):
        top=42 if (rf if left else lf) else 43
        c.R(x0,39,x0+3,top-1,'B');c.R(x0,39,x0,top-1,'N')
        a,b=(x0-1,x0+3) if left else (x0,x0+4)      # shoe flares outward, away from the other leg
        c.R(a,top-1,b,top-1,'W');c.P(a,top-1,'V');c.P(b,top-1,'U')
        c.R(a,top,b,top+3,'Z');c.R(a,top,a,top+2,'N');c.P(a+1,top+3,'N')
    return c
def sash_front(c,dxs):
    pts=[(9+dxs,24),(10+dxs,25),(11+dxs,26),(12+dxs,27),(13+dxs,28),(14+dxs,29),(15+dxs,30),(16+dxs,31),(17+dxs,31)]
    for (x,y) in pts:
        c.P(x,y,'a');c.P(x+1,y,'b');c.P(x+2,y,'b');c.P(x+3,y,'c')
    c.R(18+dxs,31,23,32,'b');c.R(19+dxs,32,23,32,'c');c.P(18+dxs,31,'a')
def sash_side(c):
    for (x,y) in [(11,24),(12,25),(13,26),(14,27),(15,28),(16,29),(17,30),(18,31)]: c.P(x,y,'a');c.P(x+1,y,'b');c.P(x+2,y,'b');c.P(x+3,y,'c')
def upper_front(f,q3=False,back=False,paul=True,sash=True):
    c=Cv();lf,rf=f==1,f==2
    dxs=1 if q3 else 0
    nx=(0,1,1,2)[TURN] if q3 else 0          # neck + collar slide toward the way he faces
    if back: nx=-nx                          # (this canvas is mirrored afterwards)
    bk=(0,0,2,3)[TURN] if q3 else 0           # belt buckle slides the same way
    far_in=(0,0,1,2)[TURN] if q3 else 0       # far side of the chest narrows
    # far arm (viewer-right) foreshortened in 3/4
    if q3:
        fx=24-far_in
        c.R(fx,24,fx+2,32,'4');c.R(fx,30,fx+2,32,'B');c.R(fx,30,fx+2,30,'W');c.R(fx,33,fx+2,35,'j')
    # skirt
    c.R(9+dxs,34,22,38,'3');c.R(9+dxs,34,10+dxs,38,'2');c.R(21,34,22,38,'4');c.R(15,35,16,38,'5');c.R(9+dxs,38,22,38,'4');c.R(11+dxs,38,20,38,'c');c.P(9+dxs,38,'b');c.P(10+dxs,38,'b')
    # torso
    for y in range(23,32):
        t=(y-23)/8;x0=round(7+dxs+2*t);x1=round(24-(2 if q3 else 0)-2*t)-far_in;c.R(x0,y,x1,y,'3');c.R(x0,y,x0+1,y,'2');c.R(x1-1,y,x1,y,'4')
        if q3 and x1+1<=fx-1: c.R(x1+1,y,fx-1,y,'4')   # close the gap between chest and the far arm
    c.R(9+dxs,24,10+dxs,26,'1')
    # near arm (viewer-left) + far arm in plain front
    dyL=-1 if rf else (1 if lf else 0);dyR=-1 if lf else (1 if rf else 0)
    ax=4;c.R(ax,24,ax+4,32,'3');c.R(ax,24,ax+1,32,'2');c.R(ax+3,25,ax+4,32,'4');c.R(ax,30,ax+4,32,'B');c.R(ax,30,ax+4,30,'W');c.P(ax+4,30,'V')
    c.R(ax,33+dyL,ax+4,35+dyL,'k');c.R(ax+3,33+dyL,ax+4,35+dyL,'j');c.R(ax,35+dyL,ax+4,35+dyL,'j');c.P(ax,33+dyL,'K')
    if not q3:
        c.R(23,24,27,32,'3');c.R(23,24,24,32,'2');c.R(26,25,27,32,'4');c.R(23,30,27,32,'B');c.R(23,30,27,30,'W');c.P(27,30,'U')
        c.R(23,33+dyR,27,35+dyR,'k');c.R(26,33+dyR,27,35+dyR,'j');c.R(23,35+dyR,27,35+dyR,'j');c.P(23,33+dyR,'K')
    # pauldron (near shoulder)
    if paul: c.R(3,22,9,26,'B');c.R(3,22,9,22,'N');c.R(4,26,9,26,'Z');c.R(3,23,3,25,'N');c.R(4,23,5,23,'N');c.P(3,22,'W');c.P(4,22,'W');c.P(5,22,'V')
    # belt
    c.R(9+dxs,32,22,33,'B');c.R(9+dxs,32,22,32,'N')
    if not back: c.R(14+dxs+bk,32,17+dxs+bk,33,'S');c.R(15+dxs+bk,33,16+dxs+bk,33,'U');c.P(14+dxs+bk,32,'W')
    # sash
    if sash: sash_front(c,dxs)
    # collar + neck
    if not back:
        c.R(13+dxs+nx,21,18+dxs+nx,22,'j')
    cl,cr=11+dxs+max(nx,0),20+dxs+min(nx,0)
    c.R(cl,22,cr,24,'W');c.R(cl,22,cl,24,'V');c.R(cr,22,cr,24,'U');c.R(13+dxs+nx,24,18+dxs+nx,24,'V')
    if not back: c.R(14+dxs+nx,22,17+dxs+nx,23,'j')
    return c
def upper_side(f,paul=True,sash=True):
    c=Cv();sw=3 if f else 0;ns=sw if f==1 else -sw   # near arm swings opposite to near leg
    # far arm (behind)
    fa=-ns
    c.R(12+fa,25,15+fa,32,'4');c.R(12+fa,30,15+fa,32,'B');c.R(12+fa,33,15+fa,35,'j')
    # skirt + torso + belt
    c.R(10,34,21,38,'3');c.R(10,34,11,38,'2');c.R(20,34,21,38,'4');c.R(10,38,21,38,'4');c.R(12,38,19,38,'c');c.P(10,38,'b');c.P(11,38,'b');c.R(18,35,19,38,'5')
    for y in range(23,32): c.R(10,y,21,y,'3');c.R(10,y,11,y,'2');c.R(20,y,21,y,'4')
    c.R(10,32,21,33,'B');c.R(10,32,21,32,'N');c.R(19,32,21,33,'S');c.P(19,32,'W');c.P(21,33,'U')
    if sash: sash_side(c)
    # collar
    c.R(12,21,18,22,'j');c.R(12,22,19,24,'W');c.R(12,22,12,24,'V');c.R(19,22,19,24,'U');c.R(13,24,18,24,'V')
    # near arm + pauldron
    na=ns
    c.R(13+na,24,17+na,32,'3');c.R(13+na,24,14+na,32,'2');c.R(16+na,25,17+na,32,'4');c.R(13+na,30,17+na,32,'B');c.R(13+na,30,17+na,30,'W');c.P(17+na,30,'V')
    c.R(13+na,33,17+na,35,'k');c.R(16+na,33,17+na,35,'j');c.R(13+na,35,17+na,35,'j');c.P(13+na,33,'K')
    if paul: c.R(11,22,17,26,'B');c.R(11,22,17,22,'N');c.R(12,26,17,26,'Z');c.R(11,23,11,25,'N');c.P(11,22,'W');c.P(12,22,'W');c.P(13,22,'V')
    return c
def legs_side(f):
    c=Cv();sw=3 if f else 0;near=sw if f==1 else -sw
    def leg(x0,dark):
        c.R(x0,39,x0+3,41,'N' if dark else 'B');c.R(x0,39,x0,41,'B' if dark else 'N')
        c.R(x0,42,x0+3,42,'W' if not dark else 'V');c.R(x0,43,x0+3,44,'Z');c.R(x0,45,x0+5,46,'Z');c.R(x0,43,x0,44,'N');c.R(x0+4,45,x0+5,45,'N')
    leg(14-near,True);leg(14+near,False)
    return c
# ---------------------------------------------------------------- assembling
LEFT={'front3q_l':'front3q','side_l':'side','back3q_l':'back3q'}
def compose(view,f):
    left=view in LEFT;base=LEFT.get(view,view);view0=view;view=base;pl=not left
    out=Cv();bob=1 if f else 0
    if view in ('front','front3q'):
        q=view=='front3q'
        out.stamp(legs_fb(f,1 if q else 0))
        up=upper_front(f,q,paul=pl,sash=pl)
        hd_=head_front(q);ox=6+(1 if q else 0)
    elif view in ('back','back3q'):
        q=view=='back3q'
        out.stamp(legs_fb(f,0 if not q else 1))
        up=upper_front(f,q,back=True,paul=pl,sash=pl);up.mirror()
        hd_=head_back(q);ox=6+(-1 if q else 0)+(3 if (q and TURN>=1) else 0)
        # back emblem
        for (x,y) in [(15,29),(16,29),(14,30),(15,30),(16,30),(17,30),(15,31),(16,31)]: up.P(x+(1 if (q and TURN>=2) else 0),y,'W' if (x,y) not in [(15,30),(16,30)] else 'b')
    else:
        out.stamp(legs_side(f));up=upper_side(f,paul=pl,sash=pl);hd_=head_side();ox=6
    # head onto upper
    for r in range(22):
        for c_ in range(20):
            ch=hd_[r][c_]
            if ch!='.': up.P(ox+c_,1+r,ch)
    tl=tail(view,f,ox)
    if view=='front3q': out.stamp(tl,0,bob)      # ponytail hangs behind the shoulder
    else: up.stamp(tl)                           # back and side views: in front of / beside the back
    out.stamp(up,0,bob)
    if left:
        # the same figure turned the other way: flip it, then give back what flipping gets wrong (see patch_left)
        xs=[x for x in range(W) if out.g[27+bob][x] in '12345'];x0b,x1b=min(xs),max(xs)
        out.mirror();patch_left(out,view,f,bob,x0b,x1b)
    return out,ox,bob
# Left-facing views. A mirrored sprite is a mirror-image person, so three things that are not symmetric must be redrawn:
#   the jade sash (right shoulder to left hip) keeps its direction on the body, the black pauldron stays on his RIGHT shoulder
#   (the far one when he faces left, so only a sliver shows) and the white streak sits on his LEFT side (see STREAKS).
SASH_OK=set('12345BNSUcba')
def patch_left(c,base,f,bob,x0b,x1b):
    T=Cv()
    if base=='side': sash_side(T)
    else:
        q=base!='front'
        sash_front(T,1 if q else 0)
        if base.startswith('back'): T.mirror()
    d=(31-x1b)-x0b
    for y in range(H):
        for x in range(W):
            ch=T.g[y][x]
            if ch!='.':
                X,Y=x+d,y+bob
                if 0<=X<W and 0<=Y<H and c.g[Y][X] in SASH_OK: c.g[Y][X]=ch
    def cap(a,b):   # shoulder of the near sleeve, where the pauldron used to be
        for x in range(a,b+1):
            if c.g[23+bob][x]=='.': c.g[23+bob][x]='3'
        for x in range(a+1,b):
            if c.g[22+bob][x]=='.': c.g[22+bob][x]='2' if x<=a+2 else '3'
    def sliver(a,b):  # the far (right) shoulder: a narrow strip of pauldron
        for y in range(22,26):
            for x in range(a,b+1):
                if c.g[y+bob][x] in '.2345': c.g[y+bob][x]='N' if y==22 else ('Z' if y==25 else 'B')
    if base=='side':
        sw=3 if f else 0;na=sw if f==1 else -sw
        cap(31-(17+na),31-(13+na))
    else:
        far_in=(0,0,1,2)[TURN]
        fx=24-far_in
        if base=='front3q': cap(23,27);sliver(31-(fx+2),31-fx)
        elif base=='back3q': cap(4,8);sliver(fx,fx+2)
def outline_and_rim(c):
    g=c.g;snap=[r[:] for r in g]
    for y in range(H):
        for x in range(W):
            if snap[y][x]=='.':
                for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                    xx,yy=x+dx,y+dy
                    if 0<=xx<W and 0<=yy<H and snap[yy][xx]!='.': g[y][x]='o';break
    for y in range(1,16):
        for x in range(W):
            if g[y][x]=='h' and g[y-1][x]=='o' and (x<17 or x%2==0): g[y][x]='m'
    for y in range(2,14):
        for x in range(1,W):
            if g[y][x]=='h' and g[y][x-1]=='o' and x<14: g[y][x]='m'
def line(p,q):
    (x0,y0),(x1,y1)=p,q;n=max(abs(x1-x0),abs(y1-y0),1)
    return [(round(x0+(x1-x0)*i/n),round(y0+(y1-y0)*i/n)) for i in range(n+1)]
def pts_(lines): 
    o=[]
    for l in lines: o+=line(*l)
    return o
# strand (s), white (w) and sheen (m) pixels in head-grid coordinates (col,row); only hair pixels are changed
STREAKS={
 'front':{'s':pts_([((3,7),(3,4)),((6,7),(5,2)),((9,7),(9,1)),((17,8),(17,5)),((8,0),(9,0))]),
          'w':pts_([((14,9),(15,9)),((14,8),(15,8)),((13,7),(14,7)),((13,6),(14,6)),((14,5),(15,5)),((14,4),(15,4)),((15,3),(16,3)),((16,2),(16,2)),((12,6),(12,6))]),'m':pts_([((5,4),(7,3)),((11,3),(12,2))])},
 'front3q':{'s':pts_([((4,7),(3,4)),((7,7),(6,2)),((10,7),(10,1)),((17,8),(17,5)),((2,9),(2,12))]),
          'w':pts_([((14,9),(15,9)),((14,8),(15,8)),((13,7),(14,7)),((13,6),(14,6)),((14,5),(15,5)),((14,4),(15,4)),((15,3),(15,3))]),'m':pts_([((6,4),(8,3)),((11,3),(12,2))])},
 'back':{'s':pts_([((3,8),(7,16)),((6,5),(8,15)),((9,3),(9,15)),((13,4),(12,15)),((16,8),(12,16))]),
         'w':pts_([((14,3),(14,6)),((13,7),(13,10)),((12,11),(12,14)),((11,15),(11,16))]),'m':pts_([((6,3),(8,2)),((11,2),(13,3))])},
 'back3q':{'s':pts_([((2,8),(6,16)),((5,5),(7,15)),((8,3),(8,15)),((12,4),(11,15)),((15,8),(11,16))]),
         'w':pts_([((13,3),(13,6)),((12,7),(12,10)),((11,11),(11,14)),((10,15),(10,16))]),'m':pts_([((5,3),(7,2)),((10,2),(12,3))])},
 'side':{'s':pts_([((12,5),(7,4)),((13,7),(6,6)),((12,9),(5,9)),((9,11),(3,12)),((7,13),(3,15))]),
         'w':pts_([((15,8),(14,7)),((14,8),(13,7)),((14,7),(12,6)),((13,6),(12,5))]),    # facing right the streak is on the far side: only its start shows at the hairline
         'm':pts_([((6,2),(10,1)),((11,3),(13,3))])}}
# the streak is on his LEFT side. Facing left (near side = his left) it runs the full length of the hair:
STREAKS['side_l']={'s':STREAKS['side']['s'],'m':STREAKS['side']['m'],
         'w':pts_([((15,8),(14,7)),((14,8),(13,7)),((14,7),(12,6)),((13,6),(12,5)),((12,5),(9,5)),((9,5),(7,6)),((7,6),(4,9)),((4,9),(3,14)),((13,7),(12,6))])}
# the left-facing 3/4 views are drawn in the right-facing head grid and flipped, so their near side is the grid's left half
STREAKS['front3q_l']={'s':STREAKS['front3q']['s'],'m':STREAKS['front3q']['m'],
         'w':[(18-x,y) for (x,y) in STREAKS['front3q']['w']]}
STREAKS['back3q_l']={'s':STREAKS['back3q']['s'],'m':STREAKS['back3q']['m'],'w':STREAKS['back3q']['w']}
# seen from behind his left is on the viewer's left, so the back streaks move over there
for _k,_wd in (('back',19),('back3q',18)): STREAKS[_k]['w']=[(_wd-x,y) for (x,y) in STREAKS[_k]['w']]
def iso_shear(c,view):
    # 2:1 isometric step: below the collar each column rises one pixel per two columns, so belt, hem and boots run on a 2:1 diagonal
    base=LEFT.get(view,view)
    if base not in ('front3q','back3q'): return
    sign=1 if base=='front3q' else -1
    if view in LEFT: sign=-sign
    y0=24;g=c.g;new=[r[:] for r in g]
    for x in range(W):
        d=-int(round(max(0,min(2,((x-15.5)*sign)/2+1))))
        for y in range(y0,H): new[y][x]='.' if d else new[y][x]
        for y in range(y0,H):
            ny=y+d
            if g[y][x]!='.' and 0<=ny<H: new[ny][x]=g[y][x]
    c.g=new
def build(view,f):
    c,ox,bob=compose(view,f)
    st=STREAKS[view]
    def put(lst,ch,only):
        for (cx,ry) in lst:
            ry=ry+3 if ry<=4 else (7 if ry<8 else ry)
            x,y=ox+cx,1+ry+bob
            if view in LEFT: x=W-1-x
            if 0<=x<W and 0<=y<H and c.g[y][x] in only: c.g[y][x]=ch
    put(st['s'],'s','h');put(st['m'],'m','hs');put(st['w'],'w','hsm')
    if ISO: iso_shear(c,view)
    outline_and_rim(c)
    if view=='front3q' and TURN>=1:
        for (x,y) in ((26,8),(26,9),(26,10)): c.g[y+bob][x]='.'   # outline left off on purpose
    if view=='front3q_l' and TURN>=1:
        for (x,y) in ((5,8),(5,9),(5,10)): c.g[y+bob][x]='.'     # (the same spot on the flipped view)
    return c
VIEWS=['back','back3q','side','front3q','front','front3q_l','side_l','back3q_l']
def render(c):
    im=Image.new('RGBA',(W,H),(0,0,0,0));px=im.load()
    for y in range(H):
        for x in range(W):
            ch=c.g[y][x]
            if ch!='.':
                h=PAL[ch].lstrip('#');px[x,y]=(int(h[0:2],16),int(h[2:4],16),int(h[4:6],16),255)
    return im
if __name__=='__main__':
    root=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
    frames={v:[[''.join(r) for r in build(v,f).g] for f in range(3)] for v in VIEWS}
    for v in VIEWS:
        for rows in frames[v]:
            assert len(rows)==H and all(len(r)==W for r in rows),(v,len(rows))
            assert all(ch=='.' or ch in PAL for r in rows for ch in r),v
    js=['// GENERATED by scripts/hero_gen.py. Edit the generator and re-run it, or edit this file by hand.',
        '// Hero sprite views, 32x48 each, eight views x three walk frames (standing, step, step): the five right-facing views, then front3q_l, side_l and back3q_l facing left.',
        '// Facing left uses the *_l views (drawn, not mirrored, because the hero is asymmetric). Pure front and back are never mirrored.','',
        'export const HPAL = '+json.dumps(PAL,indent=2)+';','',
        'export const HERO_VIEWS = {']
    for v in VIEWS:
        js.append('  %s: { frames: ['%v)
        for rows in frames[v]:
            js.append('    ['); js+=['      %s,'%json.dumps(r) for r in rows]; js.append('    ],')
        js.append('  ] },')
    js.append('};'); js.append('')
    js.append("for (const [name, { frames }] of Object.entries(HERO_VIEWS)) {")
    js.append("  if (frames.length !== 3) throw new Error(`hero view ${name}: need 3 frames`);")
    js.append("  frames.forEach((rows, i) => { if (rows.length !== 48 || rows.some(r => r.length !== 32 || [...r].some(c => c !== '.' && !HPAL[c]))) throw new Error(`hero view ${name} frame ${i}: must be 32x48 using palette characters`); });")
    js.append("}")
    open(os.path.join(root,'scripts','hero_views.mjs'),'w').write('\n'.join(js)+'\n')
    if Image:
        for v in VIEWS:
            for i in range(3): render(build(v,i)).save(os.path.join(root,'assets','hero-%s-%d.png'%(v,i)))
    sheet=None
    print('wrote scripts/hero_views.mjs'+(' and 24 PNGs' if Image else ''))
