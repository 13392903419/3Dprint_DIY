"""Optional winter chibi style study for live_build.py. Adapt a project-local copy."""
import bpy, random, math
from math import sin,cos,sqrt,pi,exp,radians,atan2
from mathutils import Vector as V, Matrix,Quaternion
from functools import lru_cache
blue=True  # select one variant in a local copy before launching
random.seed(26)
rand=random.random
un=random.uniform
choice=random.choice
tau=2*pi
def sp(x,a):return math.copysign(abs(x)**a,x)
def sat(x):return min(max(x,0),1)
def mix(a,b,t):return a+(b-a)*t
def rgb(h):
    return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4)) if isinstance(h,str) else tuple(h)
def color(h):return (*rgb(h),1)
def cmap(a,b,t):return tuple(mix(x,y,t) for x,y in zip(rgb(a),rgb(b)))
def cat(P,t):
    f=sat(t)*(len(P)-1)
    k=min(len(P)-2,int(f))
    a,b,c,d=P[max(k-1,0)],P[k],P[k+1],P[min(len(P)-1,k+2)]
    f-=k
    return tuple(y+0.5*f*((z-x)+f*((2*x-5*y+4*z-w)+f*(3*(y-z)+w-x))) for x,y,z,w in zip(a,b,c,d))
def path(P,n=32):return [V(cat(P,i/n)) for i in range(n+1)]
sc=bpy.context.scene
def mat(name,h,rough=.55,metal=0,sheen=0,grain=0,bump=.18,emit=0,spec=.3):
    m=bpy.data.materials.new(name)
    m.diffuse_color=color(h)
    T=m.node_tree; B=T.nodes.get('Principled BSDF')
    for key,val in [('Base Color',color(h)),('Roughness',rough),('Metallic',metal),('Specular IOR Level',spec),('Sheen Weight',sheen)]:
        B.inputs[key].default_value=val
    if emit:
        B.inputs['Emission Color'].default_value=color(h)
        B.inputs['Emission Strength'].default_value=emit
    if grain:
        n=T.nodes.new('ShaderNodeTexNoise'); n.location=(-590,-100)
        tex=T.nodes.new('ShaderNodeTexCoord');tex.location=(-810,-100)
        T.links.new(tex.outputs['Object'],n.inputs['Vector']); n.inputs['Scale'].default_value=grain
        n.inputs['Detail'].default_value=2.5
        g=T.nodes.new('ShaderNodeBump');g.location=(-270,-140)
        g.inputs['Distance'].default_value=.013;g.inputs['Strength'].default_value=bump
        T.links.new(n.outputs[0],g.inputs['Height']);T.links.new(g.outputs['Normal'],B.inputs['Normal'])
    if name.startswith(('Powder','Black quilt','Rib knit','Ink denim','Cardigan')):
        speck=T.nodes.new('ShaderNodeValToRGB');speck.location=(-320,260)
        ramp=speck.color_ramp
        ramp.elements[0].position=.21;ramp.elements[1].position=.78
        ramp.elements[0].color=(*[v*.62 for v in rgb(h)],1)
        ramp.elements[1].color=(*[v*1.31 for v in rgb(h)],1)
        T.links.new(n.outputs[0],speck.inputs[0]);T.links.new(speck.outputs[0],B.inputs[0])
    return m
skin=mat('Porcelain | 杏桃','FFD2B8' if blue else 'FFCAA8',.52,spec=.24)
face=skin.copy();face.name='Cheeks | 渐变腮红'
T=face.node_tree; att=T.nodes.new('ShaderNodeVertexColor');att.layer_name='Blush';att.location=(-360,260)
T.links.new(att.outputs[0],T.nodes.get('Principled BSDF').inputs[0])
eye=mat('Glass bead | 黑曜石','15121B',.26,spec=.20)
lash=mat('Lashes','21151A',.57,spec=.1)
glint=mat('Catchlight','FFFAFE',.19,emit=.43)
brow=mat('Cocoa','643D31',.67)
nylon=mat('Black quilt | 墨黑','20202A',.68,sheen=.065,grain=68,bump=.53,spec=.16)
sky=mat('Powder blue | 雾蓝','A5C8EB',.69,sheen=.17,grain=61,bump=.55)
rib=mat('Rib knit | 蓝','8BAFD7',.78,sheen=.12,grain=90)
ribB=mat('Rib knit | 黑','171621',.77,sheen=.05,grain=90,spec=.14)
sweater=mat('Cardigan','35313C',.85,sheen=.07,grain=85)
grey=mat('Wool tee','B4ABB5',.8,sheen=.18,grain=105)
denim=mat('Ink denim','1B1B25',.78,sheen=.05,grain=98,spec=.15)
boot=mat('Boot | 磨砂皮','292632',.44,grain=68)
sole=mat('Sole','15131D',.71,grain=85)
frame=mat('Soft graphite acetate','302D36',.35)
bag=mat('Midnight leather','252532',.48,grain=74,bump=.28)
piping=mat('Edge stain','11111A',.5)
thread=mat('Seams','484553',.72)
zipper=mat('Pewter','C9C4CA',.3,.7)
silver=mat('Polished nickel','EAE3DB',.21,.76)
fleece=mat('Pearl | 银灰绒','D3CFE1',.85,sheen=.28,grain=76,bump=.45)
cream=mat('Lambswool | 羊羔绒','FFE7D2',.86,sheen=.27,grain=60,bump=.4)
snow=mat('First snow | 新雪','FEFCFF',.67,sheen=.12,emit=.16,grain=95)
hairpal=[[mat('Chestnut • '+str(i),h,.63,sheen=.015,spec=.115) for i,h in enumerate(['573020','693722','80432C','432417','8D5338'])],[mat('Raven • '+str(i),h,.615,sheen=.014,spec=.102) for i,h in enumerate(['14131C','1E1D27','252631','0E0D15','32313B'])]]
root=None
def col(n,parent=None):
    c=bpy.data.collections.new(n);(parent or sc.collection).children.link(c);return c
def obj(n,d,m=None):
    o=bpy.data.objects.new(n,d);C.objects.link(o)
    if root:o.parent=root
    if m:d.materials.append(m)
    return o
def mesh(n,vs,fs,m,smooth=True):
    d=bpy.data.meshes.new(n);d.from_pydata(vs,[],fs);d.update()
    if smooth:d.polygons.foreach_set('use_smooth',[True]*len(fs))
    return obj(n,d,m)
def grid(n,R,m,loop=True,cap=True,flip=False):
    h=len(R);w=len(R[0]);F=[]
    for i in range(h-1):
        k=i*w
        for j in range(w if loop else w-1):
            a=k+j;b=k+(j+1)%w;F.append((a,b,b+w,a+w))
    if cap and loop:F.extend([tuple(reversed(range(w))),tuple(range((h-1)*w,h*w))])
    if flip:F=[p[::-1] for p in F]
    return mesh(n,[p for r in R for p in r],F,m)
def qaxis(axis):return V((0,0,1)).rotation_difference(V(axis).normalized())
def ball(n,p,r,m,pow=1,axis=None,N=36,H=22):
    if isinstance(r,(int,float)):r=(r,)*3
    rr=pow if isinstance(pow,tuple) else (pow,pow)
    R=[]
    for i in range(H+1):
        t=(i/H-.5)*(pi-.0002);a=cos(t)**rr[1];z=sp(sin(t),rr[1])
        R.append([(r[0]*a*sp(cos(tau*j/N),rr[0]),r[1]*a*sp(sin(tau*j/N),rr[0]),r[2]*z) for j in range(N)])
    o=grid(n,R,m);o.location=p
    if axis:o.rotation_euler=qaxis(axis).to_euler()
    return o
def box(n,p,d,r,m,angle=0):
    x,y,z=[v/2 for v in d]
    vs=[(i*x,j*y,k*z) for k in (-1,1) for j in (-1,1) for i in (-1,1)]
    o=mesh(n,vs,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],m)
    o.location=p;o.rotation_euler.y=angle
    b=o.modifiers.new('Soft edge','BEVEL');b.width=r;b.segments=5;b.harden_normals=True
    o.modifiers.new('Face weights','WEIGHTED_NORMAL')
    return o
def lines(n,L,r,m,res=1,loop=False):
    if not L:return
    d=bpy.data.curves.new(n,'CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=res;d.use_fill_caps=True
    for P in L:
        if len(P)<2:continue
        s=d.splines.new('POLY');s.points.add(len(P)-1)
        s.points.foreach_set('co',[v for p in P for v in (*p[:3],1)])
        if len(P[0])>3:s.points.foreach_set('radius',[max(.002,p[3]) for p in P])
        s.use_cyclic_u=loop
    return obj(n,d,m)
def line(n,P,r,m,**kw):return lines(n,[P],r,m,**kw)
def stroke(n,P,r,m,num=32):return line(n,[cat(P,i/num) for i in range(num+1)],r,m,res=2)
def ring(n,p,A,B,r,m,e=1):
    return line(n,[V(p)+V(A)*sp(cos(tau*i/80),e)+V(B)*sp(sin(tau*i/80),e) for i in range(80)],r,m,res=2,loop=True)
def loft(n,P,m,N=88,steps=4,e=1):
    R=[]
    for i in range(steps*(len(P)-1)+1):
        z,x,y,c=cat(P,i/(steps*(len(P)-1)))
        R.append([(x*sp(sin(tau*j/N),e),c-y*sp(cos(tau*j/N),e),z) for j in range(N)])
    return grid(n,R,m)
def fabric(n,p,rad,axis,h,m,count=48,amt=.04):
    Q=qaxis(axis);R=[]
    for i in range(15):
        t=(i/14-.5)*pi*.999
        R.append([V(p)+Q@V((rad[0]*sp(cos(t),.42)*(1+amt*cos(count*a))*cos(a),rad[1]*sp(cos(t),.42)*(1+amt*cos(count*a))*sin(a),h*sp(sin(t),.57))) for a in [tau*j/(count*5) for j in range(count*5)]])
    return grid(n,R,m)
def addtuft(vs,fs,p,D,w,flat=.76,sides=5):
    a=D.normalized();b=a.orthogonal().normalized();c=a.cross(b);v=len(vs)
    for j in range(sides):
        t=tau*j/sides
        vs.append(p+D*.18+(b*cos(t)+c*sin(t)*flat)*w)
    vs.extend([p-D*.3,p+D])
    for i in range(sides):
        j=(i+1)%sides
        fs.extend([(v+i,v+j,v+sides+1),(v+j,v+i,v+sides)])
def fur(n,func,num,l,w,m):
    vs=[];fs=[]
    for i in range(num):
        p,a=func();a=a.normalized()
        v=V((un(-1,1),un(-1,1),un(-1,1)))
        D=(a+v*.55)*l*un(.55,1.3)
        addtuft(vs,fs,p-a*.012,D,w*un(.6,1.3),.67,4)
    return mesh(n,vs,fs,m)
def ellipseFur(p,r):
    a=un(0,tau);z=un(-1,1);t=sqrt(1-z*z);u=(cos(a)*t,sin(a)*t,z)
    return V(p)+V([x*y for x,y in zip(u,r)]),V([x/y for x,y in zip(u,r)])
def snowdrift(n,points):
    vs=[];fs=[]
    for p,a,r in points:
        a=a.normalized()
        b=a.orthogonal().normalized();c=a.cross(b)
        for i in range(1 if r<.035 else 22):
            t=rand()*tau;d=r*sqrt(rand()) if i else 0
            q=p+(b*cos(t)+c*sin(t))*d+a*(r-d)*.29
            s=r*un(.17,.48) if i else r*.73
            addtuft(vs,fs,q,(a+V((rand()-.5,rand()-.5,rand()-.5)))*s*.94,s,.95)
    mesh(n,vs,fs,snow)

headP=[(2.99,.02,.03,-.18),(3.03,.64,.77,-.18),(3.15,1.16,1.26,-.16),(3.38,1.51,1.56,-.14),(3.72,1.69,1.74,-.12),(4.15,1.78,1.83,-.09),(4.64,1.84,1.86,-.04),(5.23,1.91,1.85,0),(5.78,1.83,1.7,0),(6.23,1.58,1.48,0),(6.58,1.18,1.12,0),(6.84,.58,.58,0),(6.9,.01,.01,0)]
def fy(x,z):
    for p,q in zip(headP,headP[1:]):
        if p[0]<=z<=q[0]:
            _,w,d,c=[mix(a,b,(z-p[0])/(q[0]-p[0])) for a,b in zip(p,q)]
            return c-d*sat(1-abs(x/w)**2.55)**(1/2.55)
    return 0
def dollface():
    o=loft('脸颊  •  porcelain',headP,face,160,9,.785)
    colors=o.data.color_attributes.new(name='Blush',type='FLOAT_COLOR',domain='POINT')
    for v,d in zip(o.data.vertices,colors.data):
        x,y,z=v.co
        k=exp(-((abs(x)-1.05)/(.506 if blue else .46))**2-((z-3.75)/(.349 if blue else .32))**2)*sat(-y)
        k+=.31*exp(-(x/.18)**2-((z-3.93)/.17)**2)*sat(-y)
        d.color=(*cmap('FFD6BD' if blue else 'FFCEB3','FF7D74' if blue else 'FF7769',sat(k*.86)),1)
    yield '脸型与渐变腮红',0
    ball('小鼻尖',(0,-1.884,3.93),(.088,.089,.085),skin)
    ball('Neck',(0,0,2.99),(.58,.57,.48),skin)
    for s in (-1,1):
        x=s*.735;z=4.23;y=fy(x,z)-.026
        ob=ball('黑曜石眼睛',(x,y,z),(.242,.133,.272),eye,.91,N=56,H=36);ob.rotation_euler.z=s*.24
        ball('眼神光',(x-.066,y-.126-.018*s,z+.119),(.043,.02,.048),glint,N=20,H=12)
        for j in range(3):
            a=.22+.45*j
            u=x+s*.217*sin(a);v=z+.236*cos(a)
            stroke('Eyelash',[(u,y-.044,v,.95),(u+s*.048*sin(a),y-.046,v+.06*cos(a),1),(u+s*(.135*sin(a)),y-.066,v+.15*cos(a)+.025,.22)],.019,lash,12)
        P=[]
        for i in range(27):
            t=i/26
            u=(.49+t*.69)*s;v=4.914+.077*sin(t*pi)-t*.038
            P.append((u,fy(u,v)-.012,v,(.01+sin(t*pi))**.36*(1.15-.48*t)))
        line('小弯眉',P,.078,brow,res=3)
        if not blue:
            ring('圆框眼镜',(s*.842,-2.137,4.268),(.594,s*.039,0),(0,0,.497),.056,frame,.965)
            stroke('镜腿',[(s*1.426,-2.097,4.368),(s*1.55,-2.04,4.367),(s*1.782,-1.68,4.371),(s*2.0,-1.05,4.37),(s*2.1,-.18,4.37)],.074,frame)
            box('镜架铰链',(s*1.51,-2.081,4.37),(.173,.114,.16),.031,frame)
    if not blue:stroke('镜架鼻梁',[(-.255,-2.18,4.315),(-.17,-2.2,4.382),(0,-2.218,4.414),(.17,-2.2,4.382),(.255,-2.18,4.315)],.061,frame)
def earmuffs():
    def arch(t):return V((2.287*sin(t),.115,4.685+2.636*cos(t)))
    line('耳罩  •  绒带',[arch(1.49*(i-40)/40) for i in range(81)],.137,fleece,res=4)
    def bf():
        t=un(-1.5,1.5);u=rand()*tau;a=V((sin(t)*sin(u),cos(u),cos(t)*sin(u)))
        return arch(t)+a*.127,a
    fur('发箍短绒',bf,5800,.058,.026,fleece)
    for s in (-1,1):
        p=(s*2.315,-.116,4.205);r=(.635,1.043,1.082)
        ball('耳罩  •  羊绒芯',p,r,fleece,.94,N=56,H=40)
        fur('耳罩  •  簇绒',lambda:ellipseFur(p,r),11800,.105,.038,fleece)
        fur('耳罩  •  绒尖',lambda:ellipseFur(p,r),12700,.134,.009,fleece)
# Each half of the hair follows a continuous sculpted surface from crown to tips
def hair():
    M=hairpal[int(blue)]
    P=[(7.205,.015,.016,0,0),(7.163,.47,.476,0,0),(7.04,.9,.94,0,0),(6.815,1.303,1.404,0,0),(6.48,1.718,1.716,0,0),(6.115,1.994,1.977,0,.038),(5.82,2.106,2.075,0,.24),(5.48,2.19,2.137,0,.53),(5.125,2.207,2.185,.016,.725),(4.78,2.196,2.21,.026,.866),(4.45,2.158,2.197,.055,.92),(4.08,2.097,2.16,.093,.981),(3.73,2.0,2.096,.14,1.034),(3.29,1.943,2.01,.21,1.199)]
    if blue:P.extend([(2.75,1.959,1.938,.246,1.435),(2.14,2.035,1.91,.22,1.482),(1.59,2.057,1.838,.21,1.53),(1.062,1.994,1.711,.202,1.544),(.68,1.801,1.581,.245,1.62),(.477,1.493,1.424,.246,1.73)])
    else:P.extend([(2.948,2.019,1.961,.244,1.367),(2.637,2.092,1.93,.245,1.486),(2.322,2.023,1.858,.25,1.547),(2.041,1.837,1.651,.26,1.632),(1.79,1.54,1.26,.269,1.716)])
    @lru_cache(None)
    def profile(t):return cat(P,t)
    def surf(s,u,t,d=0):
        z,w,h,c,opening=profile(t)
        fall=sat((t-.55)*2.5)
        a=opening+(pi-opening)*u
        a+=sin(pi*u)*(.138*sin(7*t)+.031*sin(17*u+8*t)+(0 if blue else .07)*fall*sin(15*t+u*13+s))
        v=28*u+sin(9*u+t*4)*.54+fall*.36*sin(14*t+8*u+s)
        f=sat(t*5)
        wave=f*(.024*sin(tau*v)+.011*sin(11*v)+.03*sin(v*2.8)+.006*sin(23*v))
        end=sat((t-.765)/.235)**2
        z+=end*(.242*(1-u)+.079*sin(19*u+2*s)*sin(pi*u)+.036*cos(tau*v))
        k=d+wave*(1-end*.7)
        # Slightly inset the long back layers from the free outer tresses.
        mid=sat((3.78-z)/2.19)
        bend=sin(2.8*z+1.31*s+u*3.8)*mid*(.065 if blue else .18)
        if blue:
            a+=mid*.125*sin(pi*u)
            c+=.27*mid*sat(7*u)*sat(2-4*u)
            w-=(.4*mid+.093*end)*sat((u-.054)*6)
            z+=.076*end*(1-u)+.051*mid*sat(1-u*6)
        else:
            w-=.115*mid
        x=(w+k)*sin(a)+bend*sin(pi*u)
        return V((s*x,c-(h+k)*cos(a),z+d*sat((.4-t)/.32)))
    rows=112
    for s in (-1,1):
        R=[[surf(s,j/150,i/rows) for j in range(151)] for i in range(rows+1)]
        o=grid('披发  •  sculpted locks',R,M[0],False,False,s==1)
        mod=o.modifiers.new('Hair volume','SOLIDIFY');mod.thickness=.15;mod.offset=-1;mod.use_even_offset=False
        grp=o.vertex_groups.new(name='Taper')
        for ri in range(rows+1):
            grp.add(list(range(ri*151,(ri+1)*151)),max(.04,min(1,(rows-ri)/8)), 'REPLACE')
        mod.vertex_group=grp.name
        # tapered highlights and dark grooves
        L=[[] for m in M]
        for i in range(475):
            u=(i+rand())/475;start=un(.015,.225);length=un(.977,1.0)
            brightness=choice([1,1,1,2,2,3,3,3,4])
            linepts=[];phase=rand()*tau;w=un(.37,1.25);loose=un(.023,.105) if i%16==0 else un(.001,.013)
            for j in range(48):
                b=j/47;t=mix(start,length,b);uu=u+.002*sin(t*16+phase)
                dd=loose*sin(pi*b)**.5+.006*sin(t*27+phase)
                pt=surf(s,uu,t,dd)
                if j>40:pt.z-=((j-40)/7)**2*(loose*1.2+.058*w)
                linepts.append((*pt,w*sin(pi*b)**.45))
            L[brightness].append(linepts)
        for i,l in enumerate(L):lines('披发  •  strands',l,.0063,M[i],res=0)
    # soft swept forelocks
    yield '后发轮廓与发束',155
    def fringe(s,P,k,amount=1):
        def point(t,u):
            x,z,w=cat(P,t)
            ax,az,_=cat(P,min(t+.006,1));bx,bz,_=cat(P,max(t-.006,0))
            norm=math.hypot(ax-bx,az-bz)+1e-6
            x+=(bz-az)*w*u/norm;z+=(ax-bx)*w*u/norm
            z+=.016*sin(10*u+4*t)
            cap=2.18*sqrt(max(.003,1-((z-5.05)/2.17)**2-(x/2.29)**2))
            y=-max(cap,-fy(x,z))-.041-k+sat((5.65-z)/.97)*(.056+.089*sat((.75-abs(x))/.35))
            y-=(.092+.015*sin(18*u)+.009*sin(33*u))*amount*sqrt(sat(1-u*u))*sin(pi*t)**.55
            return V((s*x,y,z))
        R=[[point(i/40,2*j/32-1) for j in range(33)] for i in range(41)]
        o=grid('刘海  •  sweep',R,M[0],False,False,s>0)
        mod=o.modifiers.new('Fringe depth','SOLIDIFY');mod.thickness=.048;mod.offset=0
        L=[[] for m in M]
        for j in range(124):
            u=un(-1,1);a=un(.016,.24);b=un(.85,1);w=un(.46,1.24)
            S=[];end=rand()*.089
            for i in range(33):
                t=i/32;q=point(mix(a,b,t),u+.018*sin(7*t))
                q.y-=.03+.019*sin(pi*t);q.z-=end*t**8
                S.append((*q,w*sin(pi*t)**.44))
            L[choice([0,1,1,1,2,3,3,3,4])].append(S)
        for i,l in enumerate(L):lines('刘海  •  wisps',l,.007,M[i],res=0)
    for s in [-1,1]:
        # Additional slender temple locks crossing the broad front-to-side transition
        for i in range(2):
            L=[[] for _ in M]
            for j in range(46):
                u=j/45;phase=rand()
                ax=.8+i*.11+(u-.5)*.31
                pts=[]
                for l in range(30):
                    t=l/29
                    f=.173+.322*t
                    z,w,h,cy,op=profile(f)
                    a=.428+ax*(.64+.23*sin(t*pi))+.16*t+.043*sin(phase*4+t*3)
                    pts.append((s*(w+.065)*sin(a),cy-(h+.09)*cos(a),z+.023*phase-.09*t*t,(sin(pi*t)**.58)*(.47+.42*phase)))
                L[choice([0,0,1,2,3])].append(pts)
            for idx,l in enumerate(L):lines('鬓发',l,.009,M[idx],res=0)
        fringe(s,[(.018,7.146,.025),(.43,6.868,.273),(.989,6.318,.384),(1.496,5.61,.395),(1.728,4.905,.208),(1.857,4.32,.015)],.009)
        fringe(s,[(.018,7.142,.018),(.224,6.82,.23),(.718,6.227,.362),(1.064,5.55,.271),(1.384,5.011,.166),(1.701,4.56,.018)],.065)
        fringe(s,[(.023,7.091,.014),(.158,6.676,.113),(.457,6.016,.172),(.766,5.439,.192),(1.059,5.053,.092),(1.262,4.84,.011)],.115)
    if blue:
        fringe(-1,[(.066,6.939,.016),(.0,6.52,.08),(-.093,6.033,.148),(-.123,5.56,.122),(-.027,5.06,.105),(.29,4.795,.009)],.126,.68)
        fringe(-1,[(.04,6.4,.012),(.047,5.85,.053),(.06,5.36,.06),(.193,4.971,.053),(.39,4.822,.006)],.179,.56)
    else:
        fringe(1,[(.0,6.99,.01),(.018,6.563,.064),(.058,6.016,.106),(.192,5.542,.134),(.319,5.259,.09),(.574,5.055,.008)],.095)
    pts=[]
    for i in range(275):
        s=choice([-1,1]);t=un(.076,.275);u=un(.01,.99)
        p=surf(s,u,t,.025)
        a=V((p.x,p.y,p.z-5.04)).normalized()
        if p.y<-.2:p.y-=.16
        pts.append((p,a,un(.05,.145) if i%6==0 else un(.008,.036)))
    for x,z,r in [(-.19,6.965,.139),(.18,6.82,.109),(-1.033,6.521,.119),(.937,6.41,.102),(-.725,6.693,.042),(1.29,6.219,.041)]:
        y=-2.18*sqrt(max(.003,1-((z-5.05)/2.17)**2-(x/2.29)**2))
        pts.append((V((x,y-.251,z)),V((x,y,z-5.05)),r))
    snowdrift('发间落雪',pts)

def outfit():
    m=sky if blue else nylon; edge=rib if blue else ribB
    # boots and gathered denim
    frost=[]
    for s in (-1,1):
        x=s*.579
        ball('裤腿',(x,.02,.779),(.627,.692,.478),denim,.57)
        ball('裤脚',(x,-.01,.524),(.592,.743,.161),denim,.63)
        ring('裤线',(x,-.006,.509),(.598,0,0),(0,.752,0),.009,thread,.8)
        ball('靴底',(x,-.164,.101),(.555,.855,.094),sole,(.688,.46))
        ball('靴面',(x,-.174,.288),(.542,.848,.256),boot,(.79,.71))
        ring('鞋边',(x,-.171,.171),(.533,0,0),(0,.826,0),.018,piping,.75)
        for i in range(52):
            a=un(-1,1);b=un(.21,1.21)
            p=V((x+.542*(cos(b)**.71)*sp(sin(a),.79),-.174-.848*(cos(b)**.71)*sp(cos(a),.79),.288+.256*sp(sin(b),.71)))
            frost.append((p,V((sin(a),-cos(a),1)),un(.033,.083) if i%7==0 else un(.008,.029)))
    snowdrift('靴尖积雪',frost)
    yield '裤腿、靴子与积雪',-28
    fabric('下摆',(0,0,1.075),(1.39,.926),(0,0,1),.16,edge,92,.011)
    ball('内搭',(0,0,1.915),(.65,.98,.968),sweater if blue else ribB,.36)
    def coat(t):
        return cat([(1.137,1.408,1.025),(1.58,1.391,1.026),(2.05,1.285,1.016),(2.44,1.234,.98),(2.699,1.102,.948),(2.869,.974,.878)],t)
    def half(z):return .369+.192*sat((z-2.0)/.84)**2+.137*sat((1.894-z)/.78) if blue else 0
    def front(z):return 1.076-.103*sat((z-2.05)/.779)**2
    sections=5 if blue else 4
    for i in range(sections):
        R=[]
        for j in range(17):
            f=j/16;z,x,y=coat((i+f)/sections)
            u=(sin(f*pi)**.53)*.083
            a0=math.asin((half(z)/x)**1.28)
            row=[]
            for k in range(97):
                a=mix(a0,tau-a0,k/96)
                puff=u*sat(min(k,96-k)/3) if blue else u
                row.append(((x+puff)*sp(sin(a),.78),-(y+puff)*sp(cos(a),.78),z+.027*cos(3*a+i*.719)*sin(a)**2))
            R.append(row)
        o=grid('羽绒绗缝  %02d'%(i+1),R,m,False,False)
        mod=o.modifiers.new('Quilt lining','SOLIDIFY');mod.thickness=.059;mod.offset=-1
    yield '分层羽绒服与内搭',12
    if blue:
        # exposed knit sweater and metal zippers
        grid('灰色内衫',[[(-w,-y,z),(w,-y,z)] for w,y,z in [(.008,1.003,2.27),(.293,1.01,2.69),(.52,.982,2.94)]],grey,False,False)
        for s in [-1,1]:
            stroke('针织领边',[(0,-1.033,2.234),(s*.187,-1.03,2.551),(s*.446,-.994,2.927)],.032,sweater)
            for j in range(1,6):
                x=.064*j*s
                line('暗纹',[(x,-.966,1.21),(x,-.986,1.56),(x,-.986,2.207+abs(x)*1.38)],.012,sweater)
            def zippt(z):
                return V((s*half(z),-front(z)+.045,z))
            P=[zippt(1.089+i*.0175) for i in range(102)]
            line('拉链布边',P,.057,rib,res=2)
            teeth=[]
            for j in range(47):
                p=zippt(1.067+j*.038)+V((-s*.02,-.054,0))
                teeth.append([p,p+V((-s*.046,0,.004))])
            lines('金属链牙',teeth,.011,zipper)
        box('拉链头',(.501,-1.088,1.138),(.091,.066,.145),.02,silver)
        ring('拉链坠',(.515,-1.115,1.036),(.036,0,-.01),(.02,0,.086),.014,zipper,.52)
        line('内搭拉链',[(0,-1.0,1.195),(0,-1.008,2.242)],.019,thread)
        ring('内搭拉链头',(0,-1.049,2.192),(.034,0,0),(0,0,.082),.014,zipper,.6)
    else:
        box('门襟',(0,-1.104,1.897),(.423,.105,1.519),.052,nylon)
        for s in (-1,1):
            line('门襟压线',[(s*.178,-1.165,1.194),(s*.178,-1.165,2.64)],.009,ribB)
            box('斜口袋',(s*.918,-.91,1.745),(.208,.151,.65),.055,nylon,s*.712)
            line('口袋滚边',[(s*.621,-.983,1.536),(s*1.059,-.981,2.052)],.015,ribB)
        ring('拉链头',(0,-1,.997),(.022,0,0),(0,0,.084),.013,zipper)
    for s in (-1,1):
        D=V((s*.402,-.128,-.907)).normalized()
        a=V((s*1.024,.006,2.435))
        ball('袖芯',a+.467*D,(.442,.562,.848),m,.86,D)
        for i in range(3):
            ball('羽绒袖',a+D*(i*.312+.083),(.467+i*.017,.593,.345),m,.823,D)
        fabric('袖口',a+1.026*D,(.45,.516),D,.149,edge,39,.026)
        p=a+D*1.381
        ball('手心',p,(.269,.315,.317),skin,.89,D)
        ball('拇指',p+V((-s*.171,-.214,.013)),(.105,.13,.167),skin,.94,(s*.387,-.127,.93))
    def collar(t):
        return V((1.144*sin(t),-.957*cos(t),2.934-.123*exp(-(min(abs(t),abs(t-tau))/.37)**2)+.152*(1-cos(t))))
    if blue:
        for s in [-1,1]:
            line('翻领',[collar(s*(.33+2.811*i/42)) for i in range(43)],.215,sky,res=4)
            ball('领角',collar(s*.33),.216,sky)
    else:
        line('羊羔毛领',[collar(tau*i/100) for i in range(100)],.173,cream,loop=True,res=3)
        def cf():
            t=rand()*tau;a=rand()*tau
            N=V((sin(t)*cos(a),-cos(t)*cos(a),sin(a)))
            return collar(t)+.147*N,N
        fur('领边茸毛',cf,5100,.094,.046,cream)
def satchel():
    def track(t):
        return V(cat([(-1.002,-.502,2.765),(-.736,-1.028,2.705),(-.342,-1.19,2.484),(.056,-1.202,2.209),(.405,-1.142,1.938),(.637,-1.081,1.695),(.677,-1.081,1.54)],t))
    R=[];S=[]
    for j in range(65):
        t=j/64;p=track(t)
        d=(track(sat(t+.01))-track(sat(t-.01))).normalized()
        n=V((-d.z,0,d.x)).normalized()
        R.append([p-n*.113,p+n*.113])
        if j%2:
            for s in (-1,1):
                a=p+s*n*.082+V((0,-.028,0))
                S.append([a,a+d*.021])
    o=grid('斜挎包  •  背带',R,bag,False,False)
    q=o.modifiers.new('Strap leather','SOLIDIFY');q.thickness=.04;q.offset=0
    q=o.modifiers.new('Edging','BEVEL');q.width=.012;q.segments=3
    lines('背带车线',S,.0045,thread,0)
    p=track(.685)+V((0,-.032,0))
    ring('日字扣',p,(.124,.011,.097),(.083,.013,-.105),.02,silver,.32)
    # continuous rear strap hidden beneath hair
    stroke('后背带',[(-1,-.51,2.759),(-1.05,.3,2.863),(-.624,.943,2.666),(.155,1.067,2.158),(1.069,.839,1.638),(1.332,.076,1.433),(1.238,-1.1,1.38)],.075,bag)
    # bag parented group
    global root
    old=root;root=obj('挎包  |  pochette',None);root.empty_display_size=.11;root.location=(1.004,-1.039,1.246)
    root.rotation_euler=(.022,-.16,.355)
    box('包身',(0,0,0),(.907,.46,.834),.132,bag)
    box('翻盖',(0,-.231,.177),(.865,.115,.458),.055,bag)
    box('侧袋',(.413,0,-.033),(.098,.372,.631),.046,bag)
    ring('翻盖描边',(0,-.294,.174),(.405,0,0),(0,0,.205),.011,piping,.28)
    ring('包身滚边',(0,-.222,-.006),(.416,0,0),(0,0,.374),.011,piping,.34)
    ball('磁扣',(0,-.309,.065),(.061,.034,.061),silver)
    for s in (-1,1):ring('耳扣',(s*.34,0,.387),(.067,0,0),(0,0,.092),.016,zipper,.56)
    root=old
    stroke('侧边连接带',[(1.287,-1.1,1.522),(1.323,-.98,1.579),(1.337,-.718,1.523),(1.332,-.21,1.425)],.065,bag)


def build(scene,collection):
    global C,root
    C=collection
    root=obj('整体控制',None)
    root.empty_display_type='CIRCLE'
    root.scale=(4.6,)*3
    main=root
    C=col('五官',collection)
    yield from dollface()
    yield '眼神光、睫毛与五官',0
    C=col('冬装',collection)
    if blue:
        root=obj('身形控制',None)
        root.scale=(.96,.981,1)
    yield from outfit()
    root=main
    yield '袖口、双手与领口',-22
    C=col('发型',collection)
    yield from hair()
    yield '刘海与发间落雪',15
    C=col('耳罩',collection)
    earmuffs()
    yield '毛绒耳罩',-40
    if not blue:
        C=col('包',collection)
        satchel()
        yield '斜挎包、搭扣与背带',12
