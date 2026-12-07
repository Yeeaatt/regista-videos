import sys, json
from PIL import Image
import regista as R
def sheet(paths, out, t_frac=.92):
    ims=[]
    for p in paths:
        spec=json.load(open(p)); n=len(spec["scenes"]); durs=[5.0]*n
        offs=[sum(durs[:k]) for k in range(n)]
        for i in range(n):
            ims.append(R.frame(spec,durs,i,durs[i]*t_frac-0.3,sum(durs),offs).resize((270,480)))
    cols=10; rows=(len(ims)+cols-1)//cols
    o=Image.new("RGB",(270*cols,480*rows),(30,30,30))
    for k,im in enumerate(ims): o.paste(im,((k%cols)*270,(k//cols)*480))
    o.save(out)
sheet(sys.argv[2:], sys.argv[1])
