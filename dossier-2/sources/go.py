"""Rendu des images dans r/ : python go.py a  (environ 45 min sur 4 coeurs)"""
from lib import *
import s1,s2,s3,s4,json,sys
B={}
CR=(.5,.86,.17,.665)            # zone de la porte
ANG=[46*(i/44)**.75 for i in range(45)]+[46+i for i in range(1,27)]
def go(n,c=None,spp=48): render(f'r/{n}.png',spp,c); print('DONE',n,flush=True)
if __name__=='__main__' and sys.argv[1] in('a','b'):
    K=s1.build(); go('s1a'); B['s1']=bounds(K,.035)
    for o in K:o.hide_render=True
    go('s1b',B['s1'],64)
    T=s2.build(); go('s2a'); B['s2']=bounds(T,.02)
    T[0].data.materials[0]=mat('#ff7a12',.5); go('s2b',B['s2'],64)
    P=s3.build(); go('s3a'); q=P[0]['refl']; B['s3']=(q[0]-.03,q[1]+.03,q[2]-.02,q[3]+.02)
    for o in P:o.visible_glossy=False
    go('s3b',B['s3'],64); json.dump(B,open('r/b.json','w'))
    if sys.argv[1]=='a': s4.build(0); go('s4a')
    s4.build(72,True); go('eyes',CR,32)
    for i in range(0 if sys.argv[1]=='a' else 45,71): s4.build(ANG[i]); go('d%02d'%i,CR,24)
