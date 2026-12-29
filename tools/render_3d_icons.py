#!/usr/bin/env python3
"""Render repo GLB models to transparent 512x512 WebP "3D icons".

Offline: headless Chromium + vendored Three.js (tools/vendor/three, MIT).
No CDN, no npm install. Needs Chromium (see render_game.py) + Pillow.

  python3 tools/render_3d_icons.py            # sab 102 models
  python3 tools/render_3d_icons.py dog bus    # sirf naam me ye shabd wale

Output: assets/3d-renders/<category>/3d-render-<category>-<name>.webp
Games inhe emoji ki jagah hero visual ki tarah use karte hain.
"""
import base64, glob, io, os, sys, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render_game import Browser, ROOT

PAGE = """<!doctype html><meta charset=utf-8>
<style>html,body{margin:0;background:transparent}canvas{display:block}</style>
<script type="importmap">{"imports":{"three":"./vendor/three/three.module.min.js",
"three/addons/":"./vendor/three/addons/"}}</script>
<script type="module">
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const renderer=new THREE.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});
renderer.setSize(512,512);renderer.setPixelRatio(2);
renderer.outputColorSpace=THREE.SRGBColorSpace;
renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.12;
renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);
const scene=new THREE.Scene();
scene.add(new THREE.HemisphereLight(0xffffff,0x8fb7ff,1.15));
const key=new THREE.DirectionalLight(0xffffff,2.4);
key.position.set(4,7,5);key.castShadow=true;
key.shadow.mapSize.set(1024,1024);key.shadow.radius=6;
key.shadow.camera.left=-4;key.shadow.camera.right=4;
key.shadow.camera.top=4;key.shadow.camera.bottom=-4;
scene.add(key);
const fill=new THREE.DirectionalLight(0xdfeaff,0.8);fill.position.set(-5,3,-4);scene.add(fill);
const ground=new THREE.Mesh(new THREE.PlaneGeometry(30,30),
  new THREE.ShadowMaterial({opacity:0.22}));
ground.rotation.x=-Math.PI/2;ground.receiveShadow=true;scene.add(ground);
const camera=new THREE.PerspectiveCamera(34,1,0.01,200);
const loader=new GLTFLoader();let current=null;
window.renderModel=async(url,yaw)=>{
  if(current){scene.remove(current);current=null;}
  const gltf=await loader.loadAsync(url);const obj=gltf.scene;current=obj;
  obj.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=false;
    if(o.material){o.material=o.material.clone();
      if('roughness' in o.material)o.material.roughness=Math.min(0.85,o.material.roughness??0.7);}}});
  const box=new THREE.Box3().setFromObject(obj);
  const size=box.getSize(new THREE.Vector3()),ctr=box.getCenter(new THREE.Vector3());
  const maxDim=Math.max(size.x,size.y,size.z)||1;
  obj.position.sub(ctr);obj.position.y+=size.y/2;
  const wrap=new THREE.Group();wrap.add(obj);wrap.rotation.y=yaw||0;
  wrap.scale.setScalar(3.55/maxDim);scene.add(wrap);current=wrap;
  ground.position.y=0;
  const d=8.2;camera.position.set(d*0.62,d*0.46,d*0.86);
  camera.lookAt(0,1.35,0);
  renderer.render(scene,camera);
  return renderer.domElement.toDataURL('image/png');
};
window.__ready=true;
</script>"""

# Kuch models ka munh dusri taraf hota hai — yaw ghuma kar sahi 3/4 view.
YAW = {"bus":0.0,"school-bus":0.0,"car":0.0,"taxi":0.0,"police-car":0.0,
       "race-car":0.0,"ambulance":0.0,"fire-truck":0.0,"truck":0.0,"van":0.0,
       "train-engine":0.0,"bullet-train":0.0,"airplane":0.0,"spaceship":0.0}

def main():
    only = [a.lower() for a in sys.argv[1:]]
    models = sorted(glob.glob(os.path.join(ROOT,"assets","3d","*","*.glb")))
    if only:
        models = [m for m in models if any(o in os.path.basename(m) for o in only)]
    page_path = os.path.join(ROOT,"tools",".render3d.html")
    with open(page_path,"w") as f: f.write(PAGE)
    br = Browser(extra_args=["--allow-file-access-from-files","--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--in-process-gpu"]); done=[]; failed=[]
    try:
        # 512x512 viewport
        br.call("Emulation.setDeviceMetricsOverride",
                {"width":512,"height":512,"deviceScaleFactor":1,"mobile":False},session=True)
        br.call("Page.navigate",{"url":"file://"+urllib.parse.quote(page_path)},session=True)
        import time
        for _ in range(100):
            time.sleep(0.1)
            try:
                if br.evaluate("!!window.__ready"): break
            except Exception: pass
        from PIL import Image
        for m in models:
            cat = os.path.basename(os.path.dirname(m))
            name = os.path.basename(m)[len("3d-"+cat+"-"):-4]
            out_dir = os.path.join(ROOT,"assets","3d-renders",cat)
            os.makedirs(out_dir,exist_ok=True)
            out = os.path.join(out_dir,f"3d-render-{cat}-{name}.webp")
            url = "file://"+urllib.parse.quote(m)
            yaw = YAW.get(name,0.0)
            try:
                r = br.call("Runtime.evaluate",
                    {"expression":f"window.renderModel({url!r},{yaw})",
                     "awaitPromise":True,"returnByValue":True},session=True)
                if r.get("exceptionDetails"): raise RuntimeError(str(r["exceptionDetails"].get("exception",{}).get("description",r["exceptionDetails"]))[:500])
                data = r["result"]["value"].split(",",1)[1]
                im = Image.open(io.BytesIO(base64.b64decode(data))).convert("RGBA")
                bb=im.getchannel('A').getbbox()
                if bb:
                    pad=18; bb=(max(0,bb[0]-pad),max(0,bb[1]-pad),min(1024,bb[2]+pad),min(1024,bb[3]+pad))
                    im=im.crop(bb); im.thumbnail((512,512),Image.LANCZOS)
                    canvas=Image.new('RGBA',(512,512),(0,0,0,0))
                    canvas.paste(im,((512-im.width)//2,(512-im.height)//2),im); im=canvas
                im.save(out,"WEBP",quality=88,method=4)
                done.append(out); print(os.path.relpath(out,ROOT),os.path.getsize(out)//1024,"KB")
            except Exception as e:
                failed.append((m,str(e)[:200])); print("FAIL",m,e)
    finally:
        br.close()
        try: os.remove(page_path)
        except OSError: pass
    total=sum(os.path.getsize(d) for d in done)
    print(f"DONE {len(done)} renders, {total/1e6:.1f} MB, failed {len(failed)}")
    for m,e in failed: print(" failed:",m,e)
    return 1 if failed else 0

if __name__=="__main__":
    sys.exit(main())
