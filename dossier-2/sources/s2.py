from lib import *
def build():
    s=reset(); W,D,H=2.7,3.6,3.1
    wall=mat('#3f5f73',.85); fl=tiles('#a8703f','#8d5a30','#5a381d',1.1,.15,.5,.32,False,.02)
    room(W,D,H,wall,fl); world('#ffe6c8',.5)
    wd=wood('#8a5632','#643a1e',2.2,.35,'Z'); wx=wood('#8a5632','#643a1e',2.2,.35,'X'); brass=mat('#d9a441',.22,1); white=mat('#f6f1e7',.4); blk=mat('#1f2226',.35)
    # bibliotheque
    bx,bw,bh,bd=-.05,2.1,2.5,.32
    box((bx,-.02,bh/2),(bw,.03,bh),mat('#5d3a22',.6),0)
    for x in(-bw/2,-.02,bw/2): box((bx+x,-bd/2,bh/2),(.04,bd,bh),wd,.004)
    zs=[.08,.98,1.36,1.74,2.12,2.5]
    for z in zs: box((bx,-bd/2,z),(bw+.04,bd+.01,.035),wx,.004)
    for i in range(4):
        w=bw/4; x=bx-bw/2+w*(i+.5); box((x,-bd-.005,.53),(w-.03,.025,.82),wood('#9a6238','#754626',2.2,.35,'Z',key=2),.008); cyl((x+(.18 if i%2==0 else -.18),-bd-.03,.6),.013,.13,brass)
    pal=['#c8503a','#e0a53a','#3f7f6e','#e9dcc3','#7a3b52','#5f7d4c','#b9764a','#d98f8a','#2f4a42','#8f6bb0']
    rnd=random.Random(12); T=[]
    def books(x0,x1,z,force=None):
        x=x0;i=0;last=None
        while True:
            w=rnd.uniform(.034,.062); h=rnd.uniform(.21,.305); d=rnd.uniform(.18,.23)
            if x+w>x1: break
            c=rnd.choice([p for p in pal if p!=last]); last=c; tgt=force is not None and i==force
            if tgt: c='#2f6fd6'; w=.056; h=.27; d=.22
            y=-bd+.03+d/2; o=box((x+w/2,y,z+.018+h/2),(w-.003,d,h),mat(c,.5),.006,name='book')
            if tgt: T.append(o)
            g=brass if c not in('#e9dcc3','#e0a53a') else mat('#7a3b52',.5)
            if rnd.random()<.75 or tgt:
                for k in((.8,.86) if rnd.random()<.6 else(.2,.8)): box((x+w/2,y-d/2-.0005,z+.018+h*k),(w-.012,.003,.008),g,0)
            x+=w;i+=1
        return x
    L0,L1,R0,R1=bx-bw/2+.03,bx-.05,bx+.01,bx+bw/2-.03
    books(L0,L1-.32,2.12); books(R0+.32,R1,2.12)
    books(L0,L1,1.74); books(R0,R1-.3,1.74)
    books(L0+.36,L1,1.36); books(R0,R1,1.36,7)
    books(L0,L1-.36,.98); books(R0+.3,R1,.98)
    # bibelots
    gx,gz=L1-.15,2.14; cyl((gx,-.17,gz+.012),.07,.02,brass); cyl((gx,-.17,gz+.04),.012,.06,brass); ball((gx,-.17,gz+.17),.105,mat('#3b8fb5',.3,coat=.5)); ball((gx-.03,-.205,gz+.19),.075,mat('#7fae5a',.5),(.8,.95,.7)); ball((gx+.05,-.215,gz+.12),.05,mat('#7fae5a',.5),(.8,1,1))
    plant((R0+.15,-.18,2.14),mat('#6fa04a',.5),mat('#e8e0d0',.6),18,.2,.06,5,.035,.1)
    px,pz=R1-.13,1.758
    lathe([(0,0),(.05,0),(.085,.07),(.07,.14),(.035,.18),(.045,.21),(.036,.21),(0,.12)],(px,-.17,pz),mat('#e76f51',.25,coat=.5))
    # sablier / reveil
    ax,az=L0+.17,1.378+.1; cyl((ax,-.2,az),.085,.06,mat('#e9c46a',.3,coat=.4),rot=(math.pi/2,0,0)); cyl((ax,-.234,az),.07,.006,white,rot=(math.pi/2,0,0))
    box((ax,-.24,az+.022),(.008,.004,.045),blk,0); box((ax+.018,-.24,az+.006),(.04,.004,.008),blk,0)
    for sx in(-1,1): ball((ax+sx*.05,-.2,az+.09),.026,brass); cyl((ax+sx*.05,-.2,az-.085),.01,.03,brass)
    # cadre photo + chat
    box((L1-.17,-.2,1.0+.115),(.2,.02,.23),brass,.005,(math.radians(-8),0,0)); box((L1-.17,-.213,1.0+.115),(.16,.006,.19),mat('#a9cfe0',.6),0,(math.radians(-8),0,0)); ball((L1-.17,-.216,1.075),.055,mat('#e76f51',.6),(1,.05,.8)); ball((L1-.13,-.216,1.17),.018,mat('#fbf3c0',.6),(1,.1,1))
    cx=R0+.15; cm=mat('#22252a',.3,coat=.5); lathe([(0,0),(.065,0),(.075,.05),(.045,.14),(.03,.16),(0,.17)],(cx,-.2,.998),cm); ball((cx,-.21,1.19),.05,cm,(1,.9,.9))
    for sx in(-1,1): lathe([(.018,0),(0,.045)],(cx+sx*.028,-.21,1.222),cm,(0,sx*.25,0)); ball((cx+sx*.018,-.252,1.195),.008,mat('#e9c46a',.3,emit=1))
    tube([(cx+.06,-.2,1.02),(cx+.12,-.24,1.02),(cx+.12,-.25,1.1),(cx+.09,-.24,1.13)],.012,cm)
    # bureau
    dy=-1.25; dt=wood('#c98d55','#a96c37',2.2,.35,'X',key=3)
    box((.05,dy,.72),(1.75,.72,.045),dt,.008)
    for x in(-.74,.84):
        for y in(-.28,.28): cyl((x,dy+y,.35),.018,.7,blk,.026)
    box((.05,dy-.3,.655),(1.5,.03,.09),dt,.004)
    # lampe bureau
    lx=-.55; g=mat('#2a9d8f',.25,coat=.5); cyl((lx,dy,.755),.085,.022,g); tube([(lx,dy,.76),(lx-.09,dy,.95),(lx-.06,dy,1.0)],.01,brass); tube([(lx-.07,dy,.99),(lx+.05,dy,1.13),(lx+.09,dy-.02,1.12)],.01,brass)
    lathe([(.02,.1),(.035,.09),(.1,0),(.095,0),(.03,.08),(.02,.09)],(lx+.13,dy-.03,1.05),g,(0,.35,0)); ball((lx+.135,dy-.03,1.06),.028,mat('#fff0c8',.5,emit=9)); point((lx+.14,dy-.03,1.02),4)
    # cahier, crayons, tasse, pile
    for sx in(-1,1): box((.08+sx*.1,dy-.08,.752),(.2,.27,.012),white,.003,(0,sx*-.03,0))
    for k in range(6): box((-.02,dy+.0-k*.035,.76),(.14,.006,.002),mat('#9aa6b2',.8),0,(0,.03,0))
    tube([(.1,dy-.17,.768),(.24,dy-.05,.775)],.005,mat('#e9c46a',.4))
    pp=mat('#e76f51',.4,coat=.3); lathe([(0,0),(.04,0),(.044,.1),(.038,.1),(.036,.01),(0,.01)],(.52,dy+.12,.743),pp)
    for i,c in enumerate(('#e9c46a','#2a9d8f','#c8503a','#f6f1e7')): tube([(.52+(i-1.5)*.012,dy+.12,.76),(.52+(i-1.5)*.035,dy+.13,.93)],.006,mat(c,.4))
    for i,(c,r) in enumerate((('#7a3b52',.1),('#e9dcc3',-.08),('#3f7f6e',.05))): box((.66,dy-.12,.762+i*.036),(.24,.17,.034),mat(c,.5),.005,(0,0,r))
    mm=mat('#f6f1e7',.25,coat=.4); lathe([(0,0),(.034,0),(.04,.08),(.035,.08),(.032,.01),(0,.01)],(.36,dy-.15,.743),mm); tube([(.4,dy-.15,.805),(.43,dy-.15,.805),(.43,dy-.15,.765),(.397,dy-.15,.765)],.006,mm); cyl((.36,dy-.15,.81),.034,.004,mat('#4a2a17',.3))
    # chaise de dos
    cy=-2.0; cv=mat('#c8503a',.75); cyl((.02,cy,.45),.24,.07,cv,b=.03); box((.02,cy-.23,.74),(.4,.05,.24),cv,.024,(math.radians(8),0,0))
    for sx in(-1,1): tube([(.02+sx*.17,cy-.17,.42),(.02+sx*.17,cy-.235,.62),(.02+sx*.17,cy-.24,.8)],.013,brass)
    cyl((.02,cy,.26),.022,.36,brass)
    for i in range(5):
        a=i*2*math.pi/5+.3; tube([(.02,cy,.1),(.02+.13*math.cos(a),cy+.13*math.sin(a),.09),(.02+.24*math.cos(a),cy+.24*math.sin(a),.06)],.015,brass); ball((.02+.24*math.cos(a),cy+.24*math.sin(a),.03),.03,blk)
    cyl((0,-2.0,.006),1.02,.012,mat('#e9d8b4',.95)); cyl((0,-2.0,.0085),.94,.012,mat('#2a7f78',.95)); cyl((0,-2.0,.011),.86,.012,mat('#e9d8b4',.95))
    # suspension
    cyl((0,-1.3,2.95),.005,.3,blk); ball((0,-1.3,2.72),.12,mat('#fff1d6',.5,emit=2.2)); point((0,-1.3,2.5),16)
    area((0,-2.6,3.0),(0,-.3,1.4),2,50,'#ffeeda'); area((1.3,-3.3,2.3),(-.2,-.2,1.5),1.2,50,'#ffe2b8')
    camera((0,-6.2,1.62),(0,0,1.40),48)
    return T
