from film import *
fr,_=view(door(0),.62,.53,1.35); fr=np.clip(fr.astype(float)*1.15,0,255).astype(np.uint8)
put(fr,pill('DOSSIER 2',78,YEL,INK,50,28),540,420); put(fr,text('TROUVE',190,st=18),540,1290); put(fr,text("L'ANOMALIE",190,YEL,18),540,1480)
cv2.imwrite('out/miniature.jpg',cv2.cvtColor(fr,cv2.COLOR_RGB2BGR),[1,92])
