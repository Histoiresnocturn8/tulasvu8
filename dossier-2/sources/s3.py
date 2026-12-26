from lib import *
def build():
    s=reset(); W,D,H=4.4,6.2,3.1; X=-.55
    wall=mat('#b9d3c2',.85); fl=tiles('#caa273','#b98d5c','#7d5b38',1.1,.15,.5,.35,False,.02)
    room(W,D,H,wall,fl); world('#fff0dc',.25)
    wx=wood('#b97f4b','#94602f',2.2,.35,'X'); brass=mat('#d9a441',.2,1); white=mat('#f6f1e7',.4); blk=mat('#1f2226',.35)
    box((0,-D-.05,H/2),(W+.4,.1,H),mat('#e2b48c',.85),0)            # mur derriere la camera
    # mobilier derriere, vu dans le miroir : fenetre, rideaux, tableau, lampadaire
    wy=-D+.02
    for wxp in(1.55,):
        box((wxp,wy,1.75),(1.0,.03,1.3),mat('#bfe4f7',1,emit=1.3),0)
        for dx in(-.5,0,.5): box((wxp+dx,wy+.03,1.75),(.05,.06,1.36),white,.004)
        for z in(1.08,1.78,2.42): box((wxp,wy+.034,z),(1.08,.06,.052),white,.004)
        for sx in(-1,1):
            for k in range(5): cyl((wxp+sx*(.45+k*.06),wy+.1,1.5),.036,2.2,mat('#d9614c',.85))
    frame_y=-D
    # cadre sur le mur du fond oppose
    for (cx,cz,w,h,c,c2) in((.35,1.95,.42,.55,'#2a7f78','#e9c46a'),(-.25,1.8,.34,.42,'#e76f51','#264653')):
        box((cx,-D+.015,cz),(w,.03,h),brass,.004); box((cx,-D+.032,cz),(w-.05,.004,h-.05),white,0); box((cx,-D+.036,cz),(w-.13,.004,h-.13),mat(c,.7),0); ball((cx+.03,-D+.04,cz+.03),.07,mat(c2,.7),(1,.05,1))
    # mur du miroir : lambris
    for i in range(23): box((-W/2+.1+i*.2,-.012,.5),(.185,.024,1.0),mat('#7fa893',.6),.006)
    box((0,-.025,1.02),(W,.05,.045),mat('#8fb8a3',.5),.008)
    # console
    ty=-.27; box((X,ty,.82),(1.75,.46,.05),wx,.01); box((X,ty,.69),(1.6,.4,.2),wx,.006)
    for i in(-1,0,1): box((X+i*.53,ty-.205,.69),(.5,.02,.15),wood('#c98d55','#a96c37',2.2,.35,'X',key=4),.006); ball((X+i*.53,ty-.23,.69),.02,brass)
    for x in(-.74,.74):
        for y in(-.15,.15): cyl((X+x,ty+y,.3),.016,.6,wx,.028)
    box((X,ty,.2),(1.5,.36,.03),wx,.006)
    # paniers sous la console
    for i,c in enumerate(('#d9b27c','#c79a60')): lathe([(0,0),(.17,0),(.2,.12),(.19,.27),(.175,.27),(.18,.12),(0,.02)],(X-.38+i*.72,ty,.215),mat(c,.9)); 
    for k in range(3): cyl((X+.34,ty+(k-1)*.03,.46+.0*k),.04,.3,mat(['#e9d8b4','#d9614c','#2a7f78'][k],.9),rot=(0,math.pi/2,.2*k))
    # miroir rectangulaire
    mx,mz,mw,mh=X,1.68,1.42,1.3
    box((mx,-.02,mz),(mw,.03,mh),mat('#f4f7f8',.0,1),0,name='mirror')
    for sx in(-1,1): box((mx+sx*mw/2,-.035,mz),(.06,.07,mh+.06),brass,.012)
    for sz in(-1,1): box((mx,-.036,mz+sz*mh/2),(mw+.062,.07,.062),brass,.012)
    # objets : plante (cible) au milieu droite, bougies, vase, livres, montre
    tz=.845; y0=-.37
    P=plant((X+.12,-.42,tz),mat('#5f9a45',.5),mat('#f2efe8',.35,coat=.3),19,.52,.085,4,.075,.17,name='plant')
    vm=mat('#3d6fb0',.18,coat=.6); vx=X-.58; lathe([(0,0),(.05,0),(.085,.07),(.08,.15),(.04,.22),(.05,.26),(.041,.26),(0,.1)],(vx,y0+.04,tz),vm)
    rnd=random.Random(2)
    for i in range(6):
        a=i*1.05; e=(vx+.13*math.cos(a),y0+.04+.07*math.sin(a),tz+.44+.07*rnd.random()); tube([(vx,y0+.04,tz+.2),(vx+.02*math.cos(a),y0+.04,tz+.33),e],.004,mat('#5f9a45',.6)); c=mat(['#e9c46a','#e76f51','#f6f1e7'][i%3],.6)
        ball(e,.03,mat('#7a4a1f',.8),(1,1,.7))
        for k in range(8): b=k*math.pi/4; ball((e[0]+.045*math.cos(b),e[1],e[2]+.045*math.sin(b)),.022,c,(1,.4,1))
    for i,(c,r) in enumerate((('#2a7f78',.1),('#d9614c',-.1))): box((X-.3,y0-.02,tz+.018+i*.034),(.24,.17,.032),mat(c,.5),.005,(0,0,r))
    ball((X-.3,y0-.02,tz+.085),.035,mat('#e9c46a',.3,coat=.4),(1.2,1,.9)) 
    # applique + tapis + pouf
    cyl((X,-1.9,.006),1.0,.012,mat('#e9d8b4',.95)); cyl((X,-1.9,.009),.9,.012,mat('#d9614c',.95)); cyl((X,-1.9,.012),.8,.012,mat('#e9d8b4',.95))
    cyl((X+.22,-1.35,.2),.27,.36,mat('#e0a53a',.85),b=.05)
    for sx in(-1,1):
        ax=mx+sx*.93; cyl((ax,-.02,1.85),.05,.03,brass,rot=(math.pi/2,0,0)); tube([(ax,-.03,1.85),(ax,-.12,1.83),(ax,-.13,1.9)],.01,brass); lathe([(.045,0),(.075,-.13),(.07,-.13),(.04,0)],(ax,-.13,2.07),mat('#fff1d6',.7,emit=1.6)); point((ax,-.13,1.98),3)
    area((0,-2.8,3.05),(X,-.3,1.2),1.8,75,'#fff0dd'); area((1.6,-5.6,2.2),(-.6,-.3,1.2),1.1,50,'#ffeccc')
    area((X,-.07,1.75),(X,-1.5,.9),.9,9,'#fff0dd')
    def side(y,z,w,h,c,c2,c3):
        box((-W/2+.015,y,z),(.03,w,h),brass,.004); box((-W/2+.032,y,z),(.004,w-.05,h-.05),white,0); box((-W/2+.036,y,z),(.004,w-.16,h-.16),mat(c,.7),0); ball((-W/2+.038,y+.08,z+.1),.1,mat(c2,.7),(.03,1,1)); box((-W/2+.04,y,z-h/2+.17),(.004,w-.16,.18),mat(c3,.7),0)
    side(-2.35,1.95,.75,.95,'#e9b872','#d9614c','#2a7f78'); side(-3.5,1.95,.75,.95,'#6fa8c0','#f6f1e7','#264653')
    camera((X+2.35,-4.35,1.72),(X+.02,-.1,1.40),40)
    bpy.context.view_layer.update(); Q=[]
    for o in P:
        for c in o.bound_box:
            v=o.matrix_world@Vector(c)
            if v.z>1.0: Q.append(proj((v.x,-.07-v.y,v.z)))
    P[0]['refl']=[min(q[0] for q in Q),max(q[0] for q in Q),min(q[1] for q in Q),max(q[1] for q in Q)]
    return P
