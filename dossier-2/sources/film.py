import cv2,bisect,numpy as np,json,sys,math,subprocess,os
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
from plan import *
cv2.setNumThreads(1)
W,H,FPS=1080,1920,30
F=lambda s:ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Black.otf',s)
YEL=(255,209,51);RED=(255,77,61);GRN=(61,214,140);INK=(20,22,30)
B=json.load(open('r/b.json'))
def rd(n): return cv2.cvtColor(cv2.imread(f'r/{n}.png'),cv2.COLOR_BGR2RGB)
def px(b): return int(b[0]*1296)+2,int(b[1]*1296)-2,int((1-b[3])*2304)+2,int((1-b[2])*2304)-2
def paste(base,n,b,fe=16):
    x0,x1,y0,y1=px(b); c=rd(n); m=np.zeros((y1-y0,x1-x0),np.uint8); m[fe:-fe,fe:-fe]=255; m=cv2.blur(m,(fe*2-3,fe*2-3))[...,None]/255.
    o=base.copy(); o[y0:y1,x0:x1]=(base[y0:y1,x0:x1]*(1-m)+c[y0:y1,x0:x1]*m+.5).astype(np.uint8); return o
@lru_cache(None)
def pair(i):
    a=rd(f's{i}a'); return a,paste(a,f's{i}b',B[f's{i}'])
DB=(.5,.86,.17,.665); N=70
@lru_cache(4)
def door(k): return paste(rd('s4a'),'eyes' if k=='e' else 'd%02d'%k,DB)
s4a=lru_cache(None)(lambda:rd('s4a'))
ANG=[46*(i/44)**.75 for i in range(45)]+[46+i for i in range(1,27)]
def doorat(u):
    g=72*max(0,min(1,u))**.8; k=min(N-1,max(0,bisect.bisect_right(ANG,g)-1)); f=(g-ANG[k])/(ANG[k+1]-ANG[k]); a=door(k)
    return a if f<.02 else cv2.addWeighted(a,1-f,door(k+1),f,0)
ez=lambda u:(lambda v:v*v*(3-2*v))(max(0,min(1,u)))
def view(img,cx,cy,z):   # cx,cy fractions ; z zoom
    s=z*W/1296; w,h=W/s,H/s; x=min(max(cx*1296-w/2,0),1296-w); y=min(max(cy*2304-h/2,0),2304-h)
    M=np.float32([[s,0,-x*s],[0,s,-y*s]]); return cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),(s,x,y)
@lru_cache(300)
def text(s,size,col=(255,255,255),st=12,stc=INK):
    f=F(size)
    while f.getlength(s)>900: size-=4; f=F(size)
    b=f.getbbox(s,stroke_width=st); im=Image.new('RGBA',(b[2]-b[0]+16,b[3]-b[1]+22)); d=ImageDraw.Draw(im); o=(8-b[0],8-b[1])
    if st: d.text((o[0],o[1]+7),s,font=f,fill=stc+(150,),stroke_width=st,stroke_fill=stc+(150,)); d.text(o,s,font=f,fill=col,stroke_width=st,stroke_fill=stc)
    else: d.text(o,s,font=f,fill=col)
    return np.array(im)
@lru_cache(300)
def pill(s,size,bg,fg,padx=34,pady=18):
    f=F(size); b=f.getbbox(s); w,h=b[2]-b[0]+2*padx,size+2*pady; im=Image.new('RGBA',(w*2,h*2)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,w*2-1,h*2-1),h,fill=bg+(255,)); im=im.resize((w,h),Image.LANCZOS)
    ImageDraw.Draw(im).text((w/2,h/2),s,font=f,fill=fg,anchor='mm'); return np.array(im)
def put(fr,sp,cx,cy,sc=1,al=1):
    if sc!=1: sp=cv2.resize(sp,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA if sc<1 else cv2.INTER_LINEAR)
    h,w=sp.shape[:2]; x,y=int(round(cx-w/2)),int(round(cy-h/2)); x0,y0=max(0,x),max(0,y); x1,y1=min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0: return
    q=sp[y0-y:y1-y,x0-x:x1-x]; a=q[...,3:]*(al/255.); r=fr[y0:y1,x0:x1]; fr[y0:y1,x0:x1]=(r*(1-a)+q[...,:3]*a).astype(np.uint8)
pop=lambda t:1 if t>.22 else (.7+.42*math.sin(min(1,t/.16)*math.pi/2) if t<.16 else 1.12-.12*(t-.16)/.06)
def bar(fr,u,col,y=318):
    x0,x1=240,840; cv2.line(fr,(x0,y),(x1,y),INK,26,cv2.LINE_AA); 
    if u>.01: cv2.line(fr,(x0,y),(int(x0+(x1-x0)*u),y),col,14,cv2.LINE_AA)
AV=[[(.05,.7),(1.75,2.25)],[(.05,1.48),(2.3,2.85)],[(1.5,2.2),(2.9,3.45)],[(1.0,1.6),(2.2,2.8)]]
HO=[(-60,-40,330),(50,30,300),(-60,-60,370),(0,0,520)]
DIF=['TRÈS FACILE','FACILE','MOYEN','DIFFICILE']; DC=[GRN,YEL,(255,140,60),RED]
TG=[None]*4
def targets():
    for i in range(3): x0,x1,y0,y1=B[f's{i+1}']; TG[i]=((x0+x1)/2,1-(y0+y1)/2,(x1-x0)*1296/2,(y1-y0)*2304/2)
    TG[1]=(*TG[1][:2],70,100); TG[2]=(*TG[2][:2],150,125); TG[3]=(.665,.575,205,475)
targets()
def eyelid(fr,c):   # c 0..1 fermeture
    if c<=0: return fr
    if c>=1: return np.zeros_like(fr)
    m=np.zeros((H//4,W//4),np.uint8); ry=int((1-c)*H/4*.78); cv2.ellipse(m,(W//8,H//8),(int(W/4*.95),max(1,ry)),0,0,360,255,-1); m=cv2.blur(m,(17,17)); m=cv2.resize(m,(W,H))[...,None]/255.
    return (fr*m).astype(np.uint8)
def frame(t):
    if t<LV[0][0]:                              # intro
        k=min(3,int(t/(LV[0][0]/4))); u=(t-k*LV[0][0]/4)/(LV[0][0]/4)
        im=[lambda:pair(1)[0],lambda:pair(2)[0],lambda:pair(3)[0],lambda:s4a()][k](); fr,_=view(im,.5,.52,1.12+.07*u)
        fr=(fr*.78).astype(np.uint8)
        if u<.12 and k: fr=cv2.addWeighted(fr,u/.12,np.full_like(fr,255),1-u/.12,0)
        put(fr,pill('DOSSIER 2',64,YEL,INK,44,24),540,330); put(fr,text("TROUVE",170,st=16),540,560,pop(t+.1)); put(fr,text("L'ANOMALIE",170,YEL,16),540,735,pop(t))
        for i in range(4):
            c=DC[i] if i<=k else (110,112,120); cv2.circle(fr,(390+i*100,900),34,INK,-1,cv2.LINE_AA); cv2.circle(fr,(390+i*100,900),26,c,-1,cv2.LINE_AA); put(fr,text(str(i+1),34,INK,0),390+i*100,903)
    elif t<LV[3][3]:
        i=next(j for j in range(4) if t<LV[j][3]); a,bl,an,en=LV[i]; T=TG[i]; rv=t>=an; r=t-an
        if i<3:
            A,Z=pair(i+1); before=t<bl+.15 or(rv and any(p<=r<q for p,q in AV[i])); im=A if before else Z; z0=1+.03*min(1,(t-a)/(an-a))
        else:
            before=rv and any(p<=r<q for p,q in AV[i]); im=door(0) if before else doorat((t-DOOR[0])/(DOOR[1]-DOOR[0])); z0=1
        zz=[1.6,1.9,1.5,1.3][i]; e=ez(r/.55) if rv else 0
        cx,cy=.5+(T[0]-.5)*e,.5+(T[1]+.02-.5)*e; fr,(s,x,y)=view(im,cx,cy,z0+(zz-z0)*e)
        if rv:
            c=(int((T[0]*1296-x)*s),int((T[1]*2304-y)*s)); ax=(int((T[2]*1.12+14)*s),int((T[3]*1.1+14)*s)); g=ez((r-.3)/.4)
            if g>0:
                m=np.zeros((H//4,W//4),np.uint8); cv2.ellipse(m,(c[0]//4,c[1]//4),(ax[0]//4,ax[1]//4),0,0,360,255,-1); m=cv2.resize(cv2.blur(m,(5,5)),(W,H))[...,None]/255.
                fr=(fr*(1-.42*g*(1-m))).astype(np.uint8); cv2.ellipse(fr,c,ax[::-1],-90,0,360*g,INK,20,cv2.LINE_AA); cv2.ellipse(fr,c,ax[::-1],-90,0,360*g,YEL,11,cv2.LINE_AA)
        h=an-HINT[i]
        if not rv and t>h:
            g=ez((t-h)/.5); q=(int((T[0]*1296-x)*s)+HO[i][0],int((T[1]*2304-y)*s)+HO[i][1]); R=HO[i][2]
            m=np.zeros((H//4,W//4),np.uint8); cv2.circle(m,(q[0]//4,q[1]//4),R//4,255,-1); m=cv2.resize(cv2.blur(m,(25,25)),(W,H))[...,None]/255.
            fr=(fr*(1-.6*g*(1-m))).astype(np.uint8)
        if a>LV[0][0] and t-a<.2 or t-a<.2: fr=cv2.addWeighted(fr,(t-a)/.2,np.full_like(fr,255),1-(t-a)/.2,0)
        if bl: d=t-bl; fr=eyelid(fr,1 if .12<=d<.2 else d/.12 if 0<=d<.12 else 1-(d-.2)/.2 if .2<=d<.4 else 0)
        p1=pill(f'NIVEAU {i+1}/4',42,INK,(255,255,255),30,15); p2=pill(DIF[i],42,DC[i],INK,26,15); w=p1.shape[1]+p2.shape[1]+12
        put(fr,p1,540-w/2+p1.shape[1]/2,175); put(fr,p2,540+w/2-p2.shape[1]/2,175)
        if rv: lab,col=(('AVANT',(255,255,255)) if before else('APRÈS',YEL)) if r>.4 else('RÉPONSE',YEL)
        elif bl and t<bl+.2: lab,col='MÉMORISE',(255,255,255); 
        elif i==3: lab,col='OBSERVE BIEN',(255,255,255)
        else: lab,col='CHERCHE !',YEL
        if not rv and t>h: lab,col='INDICE : REGARDE ICI',YEL
        put(fr,text(lab,62,col,10),540,257)
        if not rv:
            if bl: u=1-(t-a)/(bl-a) if t<bl+.2 else 1-(t-bl-.2)/(an-bl-.2); bar(fr,u,(255,255,255) if t<bl+.2 else YEL if u>.35 else RED)
            else: u=1-(t-a)/(an-a); bar(fr,u,YEL if u>.3 else RED)
            if u<.5 and (bl is None or t>bl+.2):
                left=(an-t); n=math.ceil(left)
                if n<=3: put(fr,text(str(n),150,RED,14),540,430,1+.25*max(0,1-(n-left)*-0-((1-(left-n+1))/.25)) if left-n+1>.75 else 1)
    else:                                       # fin
        r=t-LV[3][3]; im=door(N); e=ez((t-EYES)/.5)
        if e>0: im=cv2.addWeighted(im,1-e,door('e'),e,0)
        z=1.02+.5*ez(r/(DUR-LV[3][3])); u=(z-1.02)/.5; fr,_=view(im,.5+.12*u,.5+.02*u,z)
        if t<EYES-.3:
            al=min(1,r/.15,(EYES-.3-t)/.3); put(fr,text('TON SCORE : ? / 4',118,YEL,15),540,270,1+.02*math.sin(r*7),al)
        if DUR-t<.1: fr=(fr*.15).astype(np.uint8)
    for a,s,b in SB:
        if a<=t<b: put(fr,text(s,92,YEL if ('NIVEAU' in s or s.endswith('!')) else (255,255,255),13),540,1470,pop(t-a))
    return fr
if __name__=='__main__':
    if sys.argv[1]=='s':
        o=[cv2.resize(frame(float(x)),(405,720),interpolation=cv2.INTER_AREA) for x in sys.argv[2:]]; n=5
        while len(o)%n:o.append(np.zeros_like(o[0]))
        cv2.imwrite('r/st.jpg',cv2.cvtColor(np.vstack([np.hstack(o[i:i+n]) for i in range(0,len(o),n)]),cv2.COLOR_RGB2BGR))
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]); ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-crf','17','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','1',sys.argv[4]],stdin=subprocess.PIPE)
        for i in range(a,b): ff.stdin.write(frame(i/FPS).tobytes())
        ff.stdin.close(); sys.exit(ff.wait())
