# v7: add Mabelle silver card after Sisira; gold card A shortened by one beat. Renders frames 291..396.
from PIL import Image, ImageDraw
import numpy as np
R='/home/claude/endearagency.github.io/'
L=lambda i:Image.open('tal/%05d.png'%i).convert('RGB')
X0,Y0,X1,Y1=488,87,1199,632; W,H=X1-X0,Y1-Y0
def build_hold(src,bgcol,out,oy=0):
  luna=L(408); ref=np.asarray(luna).astype(int)
  n=Image.open(R+src).convert('RGBA'); n=n.resize((W,round(n.height*W/n.width)),Image.LANCZOS)
  c=Image.new('RGBA',(W,H),bgcol+(255,)); c.alpha_composite(n,(0,oy)); card=np.asarray(c.convert('RGB')).astype(int)
  inner=ref[Y0:Y1,X0:X1]
  m=Image.new('L',(W,H),0); ImageDraw.Draw(m).rounded_rectangle((0,0,W-1,H-1),radius=12,fill=255)
  m=np.asarray(m)[...,None]/255.
  o=card*m+inner*(1-m)
  bg=np.median(inner[60:120,520:560].reshape(-1,3),0)
  pr=inner[5:55,590:711]; pm=(np.abs(pr-bg).sum(2)>18)[...,None]
  o[5:55,590:711]=np.where(pm,pr,o[5:55,590:711])
  nf=ref.copy(); nf[Y0:Y1,X0:X1]=o
  Image.fromarray(nf.astype(np.uint8)).save(out); return Image.open(out)
holds={'A':L(300),'B':L(320),'C':L(360),'N':Image.open('nergal_hold.png'),'Lu':L(408),'D':L(377),
       'S':build_hold('talent-sisira-half.webp',(0xE6,0xE8,0xF8),'sisira_hold.png'),'M':build_hold('talent-mabelle-half.webp',(0xF6,0xE3,0xEE),'mabelle_hold.png',-170)}
XB=[456,671,838,975,1083,1143,1180,1199,1206]
seq=[(276,'Z','A'),(291,'A','B'),(306,'B','C'),(321,'C','N'),(336,'N','Lu'),(352,'Lu','S'),(367,'S','M'),(382,'M','D')]
yy,xx=np.mgrid[0:720,0:1280]
for t in range(291,397):
  s,o,nw=[q for q in seq if q[0]<=t][-1]; k=t-s
  base=np.asarray(L(t)).astype(int).copy()
  hn=np.asarray(holds[nw]).astype(int); ho=np.asarray(holds[o]).astype(int)
  reg=(slice(70,650),slice(440,1280)); base[reg]=hn[reg]
  if k<len(XB):
    xl=XB[k]+0.34*(639-yy); sel=(xx>xl); sel[:Y0]=0; sel[Y1:]=0; sel[:,:X0]=0; sel[:,X1:]=0
    base[sel]=ho[sel]
    im=Image.fromarray(base.astype(np.uint8)); ImageDraw.Draw(im).line([(XB[k]+0.34*559,80),(XB[k],639)],fill=(215,40,100),width=3)
  else: im=Image.fromarray(base.astype(np.uint8))
  im.save('tout3/%05d.png'%t)
