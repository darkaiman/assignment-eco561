import cv2, json, numpy as np
cap=cv2.VideoCapture('hf/doc/assets/video/speakers.mp4')
fc=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml')
out=[]
t=0.0
while t<584:
    cap.set(cv2.CAP_PROP_POS_MSEC,t*1000); ok,fr=cap.read()
    if not ok: break
    g=cv2.cvtColor(fr,cv2.COLOR_BGR2GRAY)
    fs=fc.detectMultiScale(g,1.1,5,minSize=(40,40))
    if len(fs):
        x,y,w,h=max(fs,key=lambda f:f[2]*f[3])
        out.append([t,(x+w/2)/720,(y+h/2)/1280,h/1280])
    else: out.append([t,None,None,None])
    t+=1.0
json.dump(out,open('build/faces.json','w'))
ok=[o for o in out if o[1] is not None]
print(len(out),len(ok))
for a,b in [(0,149.6),(149.6,293.9),(293.9,434.2),(434.2,584)]:
    v=np.array([o[1:] for o in ok if a<=o[0]<b])
    print(a,b,len(v),np.round(np.median(v,axis=0),3),np.round(v.min(axis=0),3),np.round(v.max(axis=0),3))
