"""Resume just the missing plates. Python 3, Pillow and Blender, no editing or rebuilding."""
from pathlib import Path
import hashlib,sys,json,subprocess,os
from PIL import Image
src=Path(__file__).resolve().parent
root=src.parent
scene=root/'Forest_Rooms.blend'
checks=root/'Checks'
if hashlib.sha256(scene.read_bytes()).hexdigest()!=json.loads((checks/'Validation.json').read_text())['source_sha256']:
    raise ValueError('The saved scene differs from the validated checkpoint.')
for cameras,width,samples in [('04 05 15 03 06 12 01 07',1536,7),('02 08 09 10 11 13 14 16 17 18 19',1280,6)]:
    for period in ('Night','Day'):
        missing=[]
        for k in cameras.split():
            f=root/'Views'/(k+'_'+period+'.png')
            if not f.exists():
                missing.append(k)
            else:
                with Image.open(f) as im:
                    assert im.size==(width,width*5//8)
                    im.verify()
        print(period, 'remaining',missing,flush=True)
        if missing:
            subprocess.run([sys.argv[1],'-b',str(scene),'-t','8','--python-exit-code','1','-P',str(src/'render.py'),'--',period,','.join(missing),str(width),str(samples)],check=True)
