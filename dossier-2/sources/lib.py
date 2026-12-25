import bpy, math, random
from mathutils import Vector
import bmesh
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.engine='CYCLES'; c=s.cycles
    c.device='CPU'; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'
    c.use_adaptive_sampling=True; c.adaptive_threshold=.03
    c.max_bounces=7; c.diffuse_bounces=4; c.glossy_bounces=4; c.sample_clamp_indirect=6
    c.caustics_reflective=False; c.caustics_refractive=False
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'
    s.render.image_settings.file_format='PNG'
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True
    return s
def srgb(h):
    h=h.lstrip('#'); v=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple(x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in v)+(1,)
_m={}
def mat(col,rough=.5,metal=0,trans=0,emit=0,coat=0,key=None):
    k=(col,rough,metal,trans,emit,coat,key)
    if k in _m:
        try: _m[k].name; return _m[k]
        except ReferenceError: pass
    m=bpy.data.materials.new('m'); m.use_nodes=True
    b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); i=b.inputs
    i['Base Color'].default_value=srgb(col); i['Roughness'].default_value=rough; i['Metallic'].default_value=metal
    i['Transmission Weight'].default_value=trans; i['Coat Weight'].default_value=coat
    if emit: i['Emission Color'].default_value=srgb(col); i['Emission Strength'].default_value=emit
    _m[k]=m; return m
def bsdf(m): return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def wood(c1,c2,scale=3,rough=.42,axis='X',key=0):
    m=mat(c1,rough,key=('w',c2,scale,axis,key)); nt=m.node_tree; b=bsdf(m)
    if any(n.type=='TEX_NOISE' for n in nt.nodes): return m
    tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping')
    s=[14,14,14]; s['XYZ'.index(axis)]=.9; mp.inputs['Scale'].default_value=s
    n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=6; n.inputs['Distortion'].default_value=.6
    r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.32; r.color_ramp.elements[1].position=.68
    r.color_ramp.elements[0].color=srgb(c1); r.color_ramp.elements[1].color=srgb(c2)
    L=nt.links.new; L(tc.outputs['Object'],mp.inputs[0]); L(mp.outputs[0],n.inputs['Vector']); L(n.outputs[0],r.inputs[0]); L(r.outputs[0],b.inputs['Base Color'])
    return m
def tiles(c1,c2,grout,w,h,off=0,rough=.25,vert=False,mort=.012):
    m=mat(c1,rough,key=('t',c2,w,h,off,vert)); nt=m.node_tree; b=bsdf(m)
    g=nt.nodes.new('ShaderNodeNewGeometry'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); cb=nt.nodes.new('ShaderNodeCombineXYZ')
    br=nt.nodes.new('ShaderNodeTexBrick'); br.offset=off; br.inputs['Scale'].default_value=1
    br.inputs['Brick Width'].default_value=w; br.inputs['Row Height'].default_value=h; br.inputs['Mortar Size'].default_value=mort*h*2
    br.inputs['Color1'].default_value=srgb(c1); br.inputs['Color2'].default_value=srgb(c2); br.inputs['Mortar'].default_value=srgb(grout)
    L=nt.links.new; L(g.outputs['Position'],sx.inputs[0])
    if vert: L(sx.outputs['X'],cb.inputs[0]); L(sx.outputs['Z'],cb.inputs[1])
    else: L(sx.outputs['Y'],cb.inputs[0]); L(sx.outputs['X'],cb.inputs[1])
    L(cb.outputs[0],br.inputs['Vector']); L(br.outputs['Color'],b.inputs['Base Color']); return m
def checker(c1,c2,s,rough=.2):
    m=mat(c1,rough,key=('c',c2,s)); nt=m.node_tree; b=bsdf(m)
    g=nt.nodes.new('ShaderNodeNewGeometry'); ch=nt.nodes.new('ShaderNodeTexChecker'); ch.inputs['Scale'].default_value=1/s
    mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Location'].default_value=(.01,.01,.5*s)
    ch.inputs['Color1'].default_value=srgb(c1); ch.inputs['Color2'].default_value=srgb(c2)
    L=nt.links.new; L(g.outputs['Position'],mp.inputs[0]); L(mp.outputs[0],ch.inputs[0]); L(ch.outputs[0],b.inputs['Base Color']); return m
def _add(me,loc,m,rot=(0,0,0),bev=0,name='o',seg=3,smooth=True):
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=rot
    me.materials.append(m)
    if smooth:
        me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(38))
    if bev:
        b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=seg; b.limit_method='ANGLE'; b.harden_normals=True
    return o
def box(loc,size,m,bev=.006,rot=(0,0,0),name='o'):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=size,verts=bm.verts)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return _add(me,loc,m,rot,bev,name)
def lathe(pts,loc,m,rot=(0,0,0),n=48,name='o',scale=None):
    bm=bmesh.new(); rings=[]
    for r,z in pts:
        rings.append([bm.verts.new((max(r,1e-5)*math.cos(2*math.pi*i/n),max(r,1e-5)*math.sin(2*math.pi*i/n),z)) for i in range(n)])
    for a,b in zip(rings,rings[1:]):
        for i in range(n): bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=_add(me,loc,m,rot,0,name)
    if scale: o.scale=scale
    return o
def cyl(loc,r,h,m,r2=None,rot=(0,0,0),name='o',b=None):
    r2=r if r2 is None else r2; b=min(.006,r*.3,h*.3) if b is None else b
    return lathe([(0,-h/2),(r-b,-h/2),(r-b*.3,-h/2+b*.3),(r,-h/2+b),(r2,h/2-b),(r2-b*.3,h/2-b*.3),(r2-b,h/2),(0,h/2)],loc,m,rot,name=name)
def ball(loc,r,m,scale=(1,1,1),name='o'):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=40,v_segments=20,radius=r)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=_add(me,loc,m,(0,0,0),0,name); o.scale=scale; return o
def tube(pts,r,m,name='o',cyc=False):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=6; c.use_fill_caps=True; c.resolution_u=10
    s=c.splines.new('NURBS'); s.points.add(len(pts)-1); s.use_endpoint_u=not cyc; s.use_cyclic_u=cyc; s.order_u=min(4,len(pts))
    for p,q in zip(s.points,pts): p.co=(*q,1)
    o=bpy.data.objects.new(name,c); bpy.context.collection.objects.link(o); c.materials.append(m); return o
def area(loc,to,size,power,col='#ffffff',sy=None):
    l=bpy.data.lights.new('a','AREA'); l.energy=power; l.size=size; l.color=srgb(col)[:3]
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=bpy.data.objects.new('a',l); bpy.context.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; o.visible_glossy=False; return o
def point(loc,power,col='#ffd9a0',r=.05):
    l=bpy.data.lights.new('p','POINT'); l.energy=power; l.shadow_soft_size=r; l.color=srgb(col)[:3]
    o=bpy.data.objects.new('p',l); bpy.context.collection.objects.link(o); o.location=loc; o.visible_glossy=False; o.visible_camera=False; return o
def sun(d,power,col='#fff0d8',ang=1.5):
    l=bpy.data.lights.new('s','SUN'); l.energy=power; l.angle=math.radians(ang); l.color=srgb(col)[:3]
    o=bpy.data.objects.new('s',l); bpy.context.collection.objects.link(o); o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler(); return o
def world(col,st):
    b=next(n for n in bpy.context.scene.world.node_tree.nodes if n.type=='BACKGROUND'); b.inputs[0].default_value=srgb(col); b.inputs[1].default_value=st
def camera(loc,to,lens,w=1296,h=2304):
    s=bpy.context.scene; c=bpy.data.cameras.new('c'); c.sensor_fit='VERTICAL'; c.sensor_height=36; c.lens=lens
    o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); s.camera=o; s.render.resolution_x=w; s.render.resolution_y=h; return o
def plant(loc,m1,pot,n=16,L=.4,r0=.09,seed=1,w=.05,ph=.16,name='plant'):
    "touffe de feuilles arquees"
    rnd=random.Random(seed); obs=[lathe([(0,0),(r0*.75,0),(r0,ph),(r0*.9,ph),(r0*.85,ph*.85),(0,ph*.85)],loc,pot,name=name)]
    bm=bmesh.new()
    for i in range(n):
        a=2*math.pi*i/n*2.4+rnd.random(); l=L*(.65+.5*rnd.random()); out=.25+.75*rnd.random(); prev=None
        for k in range(9):
            t=k/8; rad=l*out*t*(.5+.5*t)*.8; z=ph*.85+l*(t*1.15-.55*out*t*t); ww=w*math.sin(math.pi*min(1,t*.93+.07))**.7/2+.001
            c=Vector((rad*math.cos(a),rad*math.sin(a),z)); s=Vector((-math.sin(a),math.cos(a),0))*ww
            q=(bm.verts.new(c-s+Vector((0,0,ww*.4))),bm.verts.new(c),bm.verts.new(c+s+Vector((0,0,ww*.4))))
            if prev: bm.faces.new((prev[0],prev[1],q[1],q[0])); bm.faces.new((prev[1],prev[2],q[2],q[1]))
            prev=q
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); obs.append(_add(me,loc,m1,name=name)); return obs
def frame(cx,cz,w,h,art,fm,y=0,mt='#f4efe6'):
    box((cx,y-.015,cz),(w,.03,h),fm,.004); box((cx,y-.031,cz),(w-.05,.004,h-.05),mat(mt,.8),0); art(cx,y-.036,cz,w-.13,h-.13)
def room(W,D,H,wall,floor,ceil='#f3eee4',skirt='#f5f1e8',side=None):
    side=side or wall
    box((0,.05,H/2),(W+.4,.1,H),wall,0,name='back'); box((-W/2-.05,-D/2,H/2),(.1,D,H),side,0,name='left'); box((W/2+.05,-D/2,H/2),(.1,D,H),side,0,name='right')
    box((0,-D/2,-.05),(W+.4,D+.4,.1),floor,0); box((0,-D/2,H+.05),(W+.4,D+.4,.1),mat(ceil,.9),0)
    k=mat(skirt,.4)
    box((-W/2+.01,-D/2,.06),(.02,D,.12),k); box((W/2-.01,-D/2,.06),(.02,D,.12),k); return k
def render(path,spp=96,crop=None,pct=100):
    s=bpy.context.scene; r=s.render; s.cycles.samples=spp; r.resolution_percentage=pct; r.filepath=path
    r.use_border=bool(crop); r.use_crop_to_border=False
    if crop: r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=crop
    bpy.ops.render.render(write_still=True)
def proj(p):
    from bpy_extras.object_utils import world_to_camera_view as f
    bpy.context.view_layer.update(); v=f(bpy.context.scene,bpy.context.scene.camera,Vector(p)); return v.x,v.y
def bounds(objs,pad=.03):
    bpy.context.view_layer.update(); P=[proj(o.matrix_world@Vector(c)) for o in objs for c in o.bound_box]
    return(max(0,min(p[0] for p in P)-pad),min(1,max(p[0] for p in P)+pad),max(0,min(p[1] for p in P)-pad*.6),min(1,max(p[1] for p in P)+pad*.6))
