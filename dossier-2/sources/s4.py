from lib import *
def build(ang=0,eyes=False):
    s=reset(); W,D,H=2.9,3.8,3.1
    wall=mat('#3a4f63',.85); fl=tiles('#7d5030','#6a4226','#3b2414',1.1,.15,.5,.35,False,.02)
    white=mat('#cfc8ba',.45); brass=mat('#d9a441',.22,1); blk=mat('#17191d',.4); wd=wood('#8a5632','#643a1e',2.2,.35,'X')
    world('#33466e',.5)
    # mur du fond perce : porte x .12..0.92, h 2.08
    x0,x1,dh=.05,.83,2.08
    box(((-W/2-.2+x0)/2,.05,H/2),(x0+W/2+.2,.1,H),wall,0); box(((x1+W/2+.2)/2,.05,H/2),(W/2+.2-x1,.1,H),wall,0); box(((x0+x1)/2,.05,(H+dh)/2),(x1-x0,.1,H-dh),wall,0)
    for sx in(-1,1): box((sx*(W/2+.05),-D/2,H/2),(.1,D,H),wall,0)
    box((0,-D/2+1,-.05),(W+.4,D+2.6,.1),fl,0); box((0,-D/2,H+.05),(W+.4,D+.4,.1),mat('#8e94a0',.9),0)
    # couloir noir
    nb=mat('#0b0d12',.95); box((.5,2.25,1.2),(2.4,.05,2.6),nb,0); box((-.7,1.2,1.2),(.05,2.2,2.6),nb,0); box((1.7,1.2,1.2),(.05,2.2,2.6),nb,0); box((.5,1.2,2.5),(2.4,2.2,.05),nb,0)
    # encadrement
    fm=mat('#d8d0c0',.45)
    for x in(x0-.035,x1+.035): box((x,-.012,dh/2+.02),(.085,.05,dh+.06),fm,.008)
    box(((x0+x1)/2,-.013,dh+.05),(x1-x0+.16,.052,.09),fm,.008)
    k=mat('#b9b1a2',.5)
    box(((-W/2+x0-.08)/2,-.01,.06),(x0-.08+W/2,.02,.12),k,.003); box(((W/2+x1+.08)/2,-.01,.06),(W/2-x1-.08,.02,.12),k,.003)
    # porte (gonds a droite, s'ouvre vers le couloir)
    hin=bpy.data.objects.new('h',None); bpy.context.collection.objects.link(hin); hin.location=(x1,.03,0)
    dm=mat('#8c3f36',.4); dw=x1-x0-.008; parts=[box((-dw/2-.003,0,dh/2),(dw,.045,dh-.012),dm,.004)]
    for z,h in((.5,.72),(1.42,.92)):
        for dx in(-1,1): parts.append(box((-dw/2-.003+dx*dw*.215,-.024,z),(dw*.33,.016,h),mat('#9c4a40',.4),.008))
    parts+= [cyl((-dw+.07,-.032,1.0),.03,.015,brass,rot=(math.pi/2,0,0)),ball((-dw+.07,-.075,1.0),.034,brass),cyl((-dw+.07,-.05,1.0),.012,.05,brass,rot=(math.pi/2,0,0))]
    for p in parts: p.parent=hin
    hin.rotation_euler=(0,0,-math.radians(ang))
    if eyes:
        for sx in(-1,1): ball((x0+.085+sx*.027,.4,1.5),.0105,mat('#fff3d0',.5,emit=5),(1,1,1))
    # canape
    sx0=-.62; sy=-.55; sf=mat('#c98a2e',.85); sf2=mat('#d99a3c',.85)
    box((sx0,sy,.27),(1.35,.75,.24),sf,.05); box((sx0,sy+.27,.56),(1.35,.2,.55),sf,.07)
    for d in(-1,1): box((sx0+d*.62,sy-.02,.42),(.17,.76,.4),sf,.07); box((sx0+d*.27,sy-.08,.44),(.53,.56,.15),sf2,.05)
    for x in(-.58,.58): cyl((sx0+x,sy-.3,.07),.018,.15,wd,.026)
    box((sx0-.36,sy+.08,.63),(.32,.12,.32),mat('#2a7f78',.9),.055,(math.radians(-14),.15,0)); box((sx0+.34,sy+.08,.62),(.3,.12,.3),mat('#c8503a',.9),.055,(math.radians(-14),-.2,0))
    # tableaux
    def pic(cx,cz,w,h,c,c2,c3,sun):
        box((cx,-.015,cz),(w,.03,h),brass,.004); box((cx,-.031,cz),(w-.04,.004,h-.04),mat('#e9e2d3',.8),0); box((cx,-.035,cz),(w-.12,.004,h-.12),mat(c,.8),0)
        ball((cx+sun[0],-.037,cz+sun[1]),.05,mat(c3,.8),(1,.04,1)); box((cx,-.038,cz-h/2+.06+.05),(w-.12,.004,.1),mat(c2,.8),0)
    pic(-.95,1.72,.5,.62,'#6f9fc0','#33584e','#f3dc9a',(.08,.1)); pic(-.37,1.9,.38,.3,'#e0a37a','#7a3b52','#f6f1e7',(-.05,.03)); pic(-.37,1.5,.38,.36,'#33584e','#c98a2e','#e76f51',(.05,.03))
    # horloge au-dessus de la porte
    cx,cz=.44,2.5; cyl((cx,-.025,cz),.17,.05,wd,rot=(math.pi/2,0,0)); cyl((cx,-.052,cz),.145,.008,mat('#f1e9d8',.6),rot=(math.pi/2,0,0))
    for i in range(12): a=i*math.pi/6; box((cx+.12*math.sin(a),-.058,cz+.12*math.cos(a)),(.008,.004,.022),blk,0,(0,a,0))
    for a,l,w in((math.radians(97),.075,.012),(math.radians(84),.108,.008)): box((cx+l/2*math.sin(a),-.062,cz+l/2*math.cos(a)),(w,.004,l),blk,0,(0,a,0))
    ball((cx,-.064,cz),.01,brass)
    # lampadaire a droite
    lx,ly=1.12,-.42; cyl((lx,ly,.015),.14,.03,blk); cyl((lx,ly,.8),.012,1.6,brass); lathe([(.1,.25),(.18,0),(.175,0),(.095,.25)],(lx,ly,1.5),mat('#ffdca0',.8,emit=1.5)); point((lx,ly,1.62),20,'#ffb86b',.06); point((lx,ly-.05,1.48),6,'#ffb86b',.05)
    # table basse
    ty=-1.6; cyl((-.35,ty,.38),.42,.035,wd)
    for i in range(3): a=i*2.09+.5; tube([(-.35+.2*math.cos(a),ty+.2*math.sin(a),.37),(-.35+.3*math.cos(a),ty+.3*math.sin(a),0.01)],.014,wd)
    lathe([(0,0),(.034,0),(.04,.08),(.035,.08),(.032,.01),(0,.01)],(-.52,ty-.08,.398),mat('#e8e0d0',.3,coat=.4)); cyl((-.52,ty-.08,.468),.034,.004,mat('#4a2a17',.3))
    for i,(c,r) in enumerate((('#2a7f78',.2),('#c8503a',-.05))): box((-.2,ty-.02,.415+i*.034),(.24,.17,.032),mat(c,.5),.005,(0,0,r))
    cyl((-.4,ty+.16,.44),.03,.09,mat('#f3e3c3',.5)); ball((-.4,ty+.16,.505),.01,mat('#ffb347',.5,emit=25),(1,1,2.2)); point((-.4,ty+.15,.55),1.2,'#ffb060',.02)
    # plante
    plant((1.13,-1.35,.0),mat('#3f7a45',.5),mat('#b8b0a0',.6),18,.75,.15,8,.1,.28)
    box((0,-1.85,.006),(2.1,1.35,.012),mat('#b9a98c',.95),.004); box((0,-1.85,.009),(1.96,1.21,.012),mat('#7a3b52',.95),.004); box((0,-1.85,.012),(1.84,1.09,.012),mat('#b9a98c',.95),.004)
    area((-1.35,-3.4,2.4),(0,-.3,1.1),1.4,75,'#8fabe6'); area((0,-2.4,3.05),(0,-.4,1),2,42,'#ffcf9a')
    camera((0,-6.2,1.62),(0,0,1.40),48)
    return parts
