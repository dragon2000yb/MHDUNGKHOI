import glob, rhino3dm as r, numpy as np, cv2, pymupdf as fitz
from PIL import Image,ImageDraw, ImageFont
tmp='C:/Users/drago/AppData/Local/Temp/HV_trial_2712/'
pdf=fitz.open(glob.glob('C:/Users/drago/Documents/Zalo Received Files/M?T TIEN A HOANG VU.pdf')[0])
m=r.File3dm.Read('Hoang_Vu_Thu_03.3dm')
objs=list(m.Objects)
imgs=[cv2.imdecode(np.frombuffer(pdf.extract_image(p.get_images()[0][0])['image'],np.uint8),0) for p in pdf]
import json
for a in json.load(open(tmp+'rails.json')):
 print(np.round(a[::5]).astype(int))
for o in objs:
 if o.Attributes.Name.startswith(('Trong','Ngoai','Canh','Cung','Nen')):
  print(o.Attributes.Name,o.Geometry.Faces.Count)
