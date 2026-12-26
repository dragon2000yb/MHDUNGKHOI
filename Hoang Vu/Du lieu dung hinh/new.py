import glob, rhino3dm as r, numpy as np, cv2, pymupdf as fitz
from PIL import Image,ImageDraw, ImageFont
tmp='C:/Users/drago/AppData/Local/Temp/HV_trial_2712/'
pdf=fitz.open(glob.glob('C:/Users/drago/Documents/Zalo Received Files/M?T TIEN A HOANG VU.pdf')[0])
m=r.File3dm.Read('Hoang_Vu_Thu_03.3dm')
objs=list(m.Objects)
imgs=[cv2.imdecode(np.frombuffer(pdf.extract_image(p.get_images()[0][0])['image'],np.uint8),0) for p in pdf]
from scipy.interpolate import BSpline
import json
res=[]
# extract horizontal extrema from the saved model tessellation
for i,key in enumerate(['Trong Phai','Ngoai Phai']):
 h=[8300,7870][i]
 z=np.arange(0,h-600,20)
 edges=[]
 for obj in objs:
  if not obj.Attributes.Name.startswith(key): continue
  for face in obj.Geometry.Faces:
   mesh=face.GetMesh(r.MeshType.Render)
   v=np.array([(p.X,p.Y,p.Z) for p in mesh.Vertices])
   t=np.array([(a.A,a.B,a.C,a.D) for a in mesh.Faces],int)
   if not len(t):continue
   edges.append(np.stack((v[t],v[np.roll(t,1,axis=1)]),axis=2).reshape(-1,2,3))
 e=np.concatenate(edges)
 e.sort(axis=0) if False else None
 a,b=e[:,0],e[:,1]
 traces=[]
 for height in z:
  sel=((a[:,2]<=height)&(b[:,2]>=height)|(b[:,2]<=height)&(a[:,2]>=height))&(abs(b[:,2]-a[:,2])>.001)
  p,q=a[sel],b[sel]
  pts=p+(q-p)*((height-p[:,2])/(q[:,2]-p[:,2]))[:,None]
  traces.append([pts[:,0].min(),pts[:,0].max(),pts[:,1].min(),pts[:,1].max()])
 L,R,F,B=np.array(traces).T
 slope=np.sqrt(1550**2-1500**2)/1500 if i else 0.
 u=np.array([1,slope])/np.hypot(1,slope)
 v=np.array([u[1],-u[0]])
 width=[285.,285.][i]
 x0=[1560.,2480.][i]
 y0=slope*(x0-1900)
 d0=[196.,180.][i]
 thickness=(B-F-width*u[1])/u[0]
 x=(L+R-width*u[0]-thickness*v[0])/2
 y=B-width*u[1]
 target=np.column_stack((x,y,F))
 knots,cp,u,w=json.load(open(tmp+'soft.json'))[i]
 xx,yy,ff=BSpline([0]+knots+[h],np.array(cp)[:,1:],5)(z).T
 print(np.round(np.max(np.abs(np.array([xx-L,xx+w*u[0]+(yy-ff)*u[1]/u[0]-R,ff-F,yy+w*u[1]-B])),axis=1)))
