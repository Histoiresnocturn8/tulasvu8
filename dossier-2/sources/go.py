from lib import *
import s1,s2,s3,s4,json,sys,os
B={}
def crop(o,p=.025): return bounds(o,p)
def go(n,c=None,spp=48): render(f'r/{n}.png',spp,c); print('DONE',n,flush=True)
if sys.argv[1]=='a':
    K=s1.build(); go('s1a'); B['s1']=crop(K,.04)
    for o in K:o.hide_render=True
    go('s1b',B['s1'],64)
    T=s2.build(); go('s2a'); B['s2']=crop(T,.02)
    T[0].data.materials[0]=mat('#e8761e',.5); go('s2b',B['s2'],64)
    P=s3.build(); go('s3a'); B['s3']=(.46,.72,.38,.52)
    for o in P:o.visible_glossy=False
    go('s3b',B['s3'],64)
    s4.build(0); go('s4a'); json.dump(B,open('r/b.json','w'))
    c=(.5,.86,.17,.665); N=44
    s4.build(46,True); go('eyes',c,32); s4.build(46); go('d%02d'%N,c,24)
    for i in range(N): s4.build(46*(i/N)**.75); go('d%02d'%i,c,24)
