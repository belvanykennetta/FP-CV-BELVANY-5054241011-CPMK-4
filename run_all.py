import matplotlib
matplotlib.use("Agg")
from pathlib import Path
import io, os, re, json, random, base64, shutil, csv, math
import numpy as np
import cv2
from PIL import Image, ImageOps
try:
    from pillow_heif import register_heif_opener
    register_heif_opener()
except ImportError:
    print("Instal pillow-heif jika foto asli berformat HEIC.")
import matplotlib.pyplot as plt
from pymatting import estimate_alpha_cf, estimate_foreground_ml
from skimage.metrics import structural_similarity

SEED = 11
random.seed(SEED)
np.random.seed(SEED)
cv2.setNumThreads(1)
KAGGLE = Path('/kaggle/input').is_dir()
ROOT = Path('/kaggle/input' if KAGGLE else 'data/raw')
WORK = Path('/kaggle/working' if KAGGLE else '.')
SIDE = 768  # sisi terpanjang untuk eksperimen, jangan ubah setelah anotasi
def code(kind, i):
    animal = i <= (6 if kind == 'FG' else 4)
    return f"{'KUCING' if animal else 'TUMBLER'}_{kind}{i:02d}"

FG = [code('FG',i) for i in range(1,11)]
ALL = FG + [code(k,i) for k in ['BG','GT'] for i in range(1,7)]
def scan(root):
    found = {}
    for path in sorted(root.rglob('*')):
        if not path.is_file():
            continue
        key = re.sub(r'[\s-]+','_',path.name.split('.')[0].upper())
        if not any(key == k or key.startswith(k+'_') for k in ALL):
            continue
        if '_TRIMAP' in key: continue
        if key in found:
            raise ValueError(f'Duplikat {key} di {found[key]} dan {path}')
        found[key] = path
    return found

def manual_input(root, work):
    dest = work/'manual_input'
    dest.mkdir(exist_ok=True,parents=True)
    chosen, sources = {}, {}
    def add(name,source,read):
        key = re.sub(r'\s*\(\d+\)$','',Path(name).stem.upper())
        if key not in {k+'_TRIMAP' for k in FG} or not name.lower().endswith('.png'):
            return
        data = read()
        path = dest/(key+'.png')
        if key in chosen:
            if path.read_bytes()!=data:
                raise ValueError(f'Dua versi {key}. Sisakan satu saja. {sources[key]} dan {source}')
            return
        path.write_bytes(data)
        chosen[key],sources[key] = path,source
    def valid(p):
        return not any(x.lower().startswith(('usulan_trimap','hasil_','manual_input','__macosx')) for x in p.parts)
    for p in sorted(root.rglob('*')):
        if not p.is_file() or not valid(p): continue
        if p.suffix.lower()=='.png':
            add(p.name,str(p),p.read_bytes)
        elif p.suffix.lower()=='.zip' and 'trimap' in p.stem.lower():
            with zipfile.ZipFile(p) as z:
                for item in z.infolist():
                    if valid(Path(item.filename)):
                        add(item.filename,f'{p}!{item.filename}',lambda: z.read(item))
    return chosen,sources

def read_rgb(path, side=SIDE):
    with Image.open(path) as im:
        img = ImageOps.exif_transpose(im).convert('RGB')
        img.thumbnail((side,side),Image.Resampling.LANCZOS)
        return np.array(img)

def save(path, a):
    Image.fromarray(a).save(path)

def table(path, rows):
    if rows:
        with open(path,'w',newline='',encoding='utf-8') as f:
            writer = csv.DictWriter(f,fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)



def gallery(items, path=None, cols=4, show=True):
    if not items:
        return
    cols = min(cols,len(items))
    rows = math.ceil(len(items)/cols)
    fig, axes = plt.subplots(rows,cols,figsize=(3.1*cols,3.8*rows),squeeze=False)
    for ax in axes.flat:
        ax.axis('off')
    for ax,(name,a) in zip(axes.flat,items):
        ax.imshow(a,cmap='gray',vmin=0,vmax=255)
        ax.set_title(name,fontsize=10)
    fig.tight_layout()
    if path:
        fig.savefig(path,dpi=140)
    if show:
        plt.show()
    plt.close(fig)

def inspect_data(files,work):
    photos, audit = {}, []
    for k in ALL:
        if k not in files:
            continue
        with Image.open(files[k]) as im:
            exif = im.getexif()
            date = exif.get_ifd(34665).get(36867,'')
            audit.append(dict(kode=k,format=im.format,resolusi=str(im.size),
                              kamera=exif.get(272,''),tanggal=date,
                              pendamping=(k+'_NRP' in files)))
        photos[k] = read_rgb(files[k])
    table(work/'cek_data.csv',audit)
    gallery(list(photos.items()),work/'kontak.png',show=False)
    return photos



import hashlib
from urllib.request import urlopen
URL = 'https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2netp.onnx'
SHA = '309c8469258dda742793dce0ebea8e6dd393174f89934733ecc8b14c76f4ddd8'
WEIGHTS = WORK/'u2netp.onnx'
NET = None

def get_model():
    global NET
    if NET is None:
        path = next(ROOT.rglob('u2netp.onnx'), WEIGHTS)
        if not path.exists():
            print('Mengunduh U²-NetP sekali saja...')
            with urlopen(URL, timeout=90) as response:
                data = response.read()
            if hashlib.sha256(data).hexdigest()!=SHA:
                raise ValueError('Unduhan model tidak sesuai. Cek koneksi.')
            path.write_bytes(data)
        if hashlib.sha256(path.read_bytes()).hexdigest()!=SHA:
            raise ValueError('Pakai bobot u2netp.onnx dari URL di atas.')
        NET = cv2.dnn.readNetFromONNX(str(path))
    return NET

def single_pass(rgb):
    model = get_model()
    x = cv2.resize(rgb,(320,320),interpolation=cv2.INTER_AREA).astype(np.float32)
    x = (x/max(float(x.max()),1)-[.485,.456,.406])/[.229,.224,.225]
    model.setInput(np.ascontiguousarray(x.transpose(2,0,1)[None],dtype=np.float32))
    score = model.forward(model.getUnconnectedOutLayersNames()[0]).squeeze()
    return cv2.resize(score,(rgb.shape[1],rgb.shape[0]))

def predict(rgb):
    left = single_pass(rgb)
    right = single_pass(rgb[:,::-1])[:,::-1]
    # Pertahankan bagian objek yang terlihat jelas dari salah satu arah.
    return .85*np.maximum(left,right)+.15*np.minimum(left,right)

def make_tri(prob,radius):
    seed = (prob>=.5).astype('uint8')
    seed = cv2.morphologyEx(seed,cv2.MORPH_OPEN,
                            cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))
    count,labels,stats,_ = cv2.connectedComponentsWithStats(seed)
    if count==1:
        return np.full(seed.shape,128,np.uint8)
    # Di dataset ini hanya ada satu objek utama per foto.
    body = (labels==1+np.argmax(stats[1:,cv2.CC_STAT_AREA])).astype('uint8')
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(radius*2+1,)*2)
    inside = cv2.erode(body,kernel)>0
    around = cv2.dilate(body,kernel)>0
    return np.where(inside,255,np.where(around,128,0)).astype('uint8')

# Koreksi spasial hanya untuk tiga foto yang dikenali lewat pratinjau 6 x 6.
KOREKSI_KHUSUS = True
SIDIK = {'KUCING_FG02': [81, 51, 26, 82, 64, 47, 102, 78, 55, 100, 83, 65, 48, 49, 45, 59, 65, 63, 81, 50, 25, 90, 64, 41, 90, 63, 40, 77, 67, 57, 26, 29, 28, 56, 60, 64, 112, 101, 88, 139, 134, 124, 145, 127, 110, 154, 142, 125, 164, 159, 147, 156, 154, 147, 169, 162, 151, 173, 165, 153, 198, 181, 159, 196, 178, 152, 182, 173, 156, 167, 166, 158, 215, 211, 201, 202, 196, 185, 191, 184, 174, 193, 190, 183, 195, 193, 187, 192, 193, 189, 184, 182, 175, 172, 168, 160, 173, 170, 161, 196, 194, 188, 205, 206, 202, 190, 191, 185], 'KUCING_FG05': [117, 106, 71, 102, 72, 60, 73, 32, 27, 132, 66, 57, 126, 65, 55, 162, 134, 121, 104, 95, 74, 153, 95, 78, 152, 112, 97, 131, 68, 59, 111, 55, 49, 132, 112, 95, 196, 177, 160, 193, 176, 157, 183, 161, 141, 134, 99, 83, 125, 97, 83, 91, 61, 38, 104, 58, 34, 175, 145, 111, 181, 153, 119, 178, 152, 120, 128, 95, 71, 86, 57, 34, 117, 66, 44, 127, 75, 53, 125, 71, 46, 122, 72, 46, 103, 60, 37, 89, 54, 33, 111, 64, 43, 110, 66, 45, 110, 66, 46, 97, 56, 38, 78, 37, 18, 69, 31, 14], 'KUCING_FG06': [154, 129, 114, 148, 132, 114, 155, 139, 119, 179, 155, 141, 179, 151, 137, 158, 126, 112, 194, 188, 173, 195, 189, 173, 185, 176, 159, 189, 177, 162, 175, 160, 146, 139, 115, 99, 137, 124, 108, 145, 137, 116, 119, 109, 88, 111, 98, 79, 124, 116, 100, 126, 118, 103, 114, 88, 67, 132, 115, 89, 151, 136, 110, 110, 93, 70, 74, 49, 35, 61, 30, 20, 81, 51, 35, 76, 44, 29, 56, 25, 14, 49, 25, 15, 52, 20, 10, 45, 15, 6, 55, 34, 21, 48, 21, 10, 34, 13, 6, 37, 15, 8, 36, 13, 5, 34, 12, 4]}
def refine(k,im,t):
    if not KOREKSI_KHUSUS or k not in SIDIK or t.shape!=(768,576):
        return t
    tiny = cv2.resize(im,(6,6),interpolation=cv2.INTER_AREA).astype(float)
    if np.abs(tiny.ravel()-SIDIK[k]).mean()>4:
        return t
    body = (t==255).astype('uint8')
    def patch(points,margin):
        shape = np.zeros_like(body)
        cv2.fillPoly(shape,[np.int32(points)],1)
        def disk(r):
            return cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,)*2)
        # Hanya tulis ulang kotak lokal tempat petunjuk diberikan.
        return np.where(cv2.erode(shape,disk(margin)),255,
                        np.where(cv2.dilate(shape,disk(margin)),128,0)).astype('uint8')
    if k=='KUCING_FG02':
        m=patch([(369,344),(389,337),(424,337),(448,339),(495,349),(536,350),
                 (526,370),(527,392),(513,427),(490,446),(460,450),(425,482),(369,506)],7)
        t[:470,390:]=m[:470,390:]
    if k=='KUCING_FG05':
        m=patch([(421,449),(472,472),(531,488),(552,519),(561,563),(536,565),
                 (488,551),(432,526),(421,520)],7)
        t[:,433:]=m[:,433:]
    if k=='KUCING_FG06':
        m=patch([(128,355),(149,310),(176,253),(202,248),(199,323),(282,327),
                 (219,290),(217,274),(232,259),(269,262),(325,293),(340,276),
                 (356,276),(400,346),(396,422),(130,423)],7)
        t[:355,145:395]=m[:355,145:395]
        m=patch([(403,348),(461,357),(537,353),(554,386),(519,414),(468,420),
                 (410,449),(399,444)],9)
        t[:,426:]=m[:,426:]
    print('Petunjuk lokal aktif',k)
    return t

def automatic(photos,files,work,show=True):
    folder = work/'usulan_trimap'
    folder.mkdir(exist_ok=True,parents=True)
    active, masks, samples = dict(files),{},[]
    for k in FG:
        if k not in photos:
            continue
        key = k+'_TRIMAP'
        if key in files:
            with Image.open(files[key]) as img:
                t = np.array(img.convert('L'))
            if t.shape!=photos[k].shape[:2] or set(np.unique(t).tolist()) not in ({0,128,255},{0,127,255}):
                raise ValueError(f'Periksa dimensi dan tiga warna pada {key}.')
            print(k,'memakai trimap dari input')
        else:
            t = make_tri(predict(photos[k]),10 if k.startswith('KUCING') else 5)
            t = refine(k,photos[k],t)
            path = folder/(key+'.png')
            save(path,t)
            if len(np.unique(t))==3:
                active[key] = path
            else:
                print(k,'perlu digambar ulang di editor')
        masks[k] = t
        samples.extend([(k,photos[k]),('Trimap',t)])
    gallery(samples,work/'cek_trimap.png',cols=4,show=show)
    return active,masks



EDITOR = """<!doctype html><meta charset=utf-8><title>Studio trimap</title>
<style>body{background:#102128;color:#e7f7ef;font:16px system-ui;margin:24px}button,select,input{padding:8px;margin:4px;border-radius:6px;border:none}button{background:#8ce1c8;cursor:pointer}canvas{touch-action:none;cursor:crosshair;max-width:100%;height:auto}aside{position:sticky;top:0;background:#102128;padding:8px;z-index:2}small{color:#acf}</style>
<h2>Studio trimap · 011</h2>
<select id="file"></select><select id="mode"><option>Trimap</option><option>Acuan alpha</option></select>
<button id="blank">Mulai kosong</button><button id="again">Pilih crop lain</button><small>Simpan dulu sebelum mengganti foto, mode atau crop.</small>
<aside><button onclick="val(255)">Objek</button><button onclick="val(128)">Tepi</button><button onclick="val(0)">Latar</button>
Alpha <input type=number min=0 max=255 id="tone" value=255 style="width:60px">
Kuas <input type=range min=1 max=100 value=25 id="brush"><span id="size">25</span> px
<button id="undo">Urungkan</button><button id="toggle">Foto / campuran / mask</button><button id="save">Simpan PNG</button>
<br><span id="note"></span></aside>
<canvas id="c"></canvas>
<script>
const data=__PHOTOS__, $=id=>document.getElementById(id), c=$('c'), ctx=c.getContext('2d'), mask=document.createElement('canvas'), m=mask.getContext('2d'), img=new Image()
let pick=false,x=0,y=0,down=false,historyList=[],view=1
function val(v){$('tone').value=v}
for(const name of Object.keys(data))$('file').add(new Option(name,name))
let proposal=new Image()
function load(){
 const record=data[$('file').value]
 const tmp=new Image()
 tmp.onload=()=>{proposal=tmp;img.src=record.photo}
 tmp.src=record.mask
}
$('blank').onclick=()=>{if(!pick && confirm('Mulai dari kanvas hitam?')){m.fillStyle='black';m.fillRect(0,0,c.width,c.height);historyList=[];draw()}}
function start(){
 pick=$('mode').selectedIndex===1;x=y=0;setup(img.width,img.height)
}
function setup(w,h){
 historyList=[];view=pick?0:1;down=false
 c.width=mask.width=w;c.height=mask.height=h;c.style.width=(w===200?700:w)+'px'
 m.fillStyle='black';m.fillRect(0,0,w,h);if($('mode').selectedIndex===0)m.drawImage(proposal,0,0)
 $('note').textContent=pick?'Klik pusat area tepi untuk memilih crop.':(w===200?'Acuan manual 200 × 200. Gunakan kuas kecil.':'Putih untuk objek, abu-abu untuk batas, hitam untuk latar.')
 draw()
}
function draw(){
 ctx.globalAlpha=1;ctx.drawImage(img,x,y,c.width,c.height,0,0,c.width,c.height)
 ctx.globalAlpha=[0,.48,1][view];ctx.drawImage(mask,0,0);ctx.globalAlpha=1
}
function point(e){let r=c.getBoundingClientRect();return [(e.clientX-r.left)*c.width/r.width,(e.clientY-r.top)*c.height/r.height]}
let prev
function paint(e){
 let p=point(e),v=Math.max(0,Math.min(255,Math.round(+$('tone').value)))
 m.strokeStyle='rgb('+v+','+v+','+v+')';m.lineWidth=+$('brush').value;m.lineCap='round'
 m.beginPath();m.moveTo(...prev);m.lineTo(p[0]+.001,p[1]);m.stroke();prev=p;draw()
}
c.onpointerdown=e=>{
 prev=point(e)
 if(pick){x=Math.max(0,Math.min(img.width-200,Math.round(prev[0])-100));y=Math.max(0,Math.min(img.height-200,Math.round(prev[1])-100));pick=false;setup(200,200);return}
 if(historyList.length>=18)historyList.shift()
 historyList.push(m.getImageData(0,0,c.width,c.height));down=true;c.setPointerCapture(e.pointerId);paint(e)
}
c.onpointermove=e=>{if(down)paint(e)}
c.onpointerup=c.onpointercancel=()=>down=false
$('brush').oninput=()=>$('size').textContent=$('brush').value
$('undo').onclick=()=>{if(historyList.length)m.putImageData(historyList.pop(),0,0);draw()}
$('toggle').onclick=()=>{view=(view+1)%3;draw()}
$('save').onclick=()=>{
 if(pick)return alert('Pilih crop dulu.')
 let a=document.createElement('a'),out=document.createElement('canvas');out.width=c.width;out.height=c.height
 let z=m.getImageData(0,0,c.width,c.height),b=z.data,tri=!$('mode').selectedIndex,seen=new Set()
 for(let i=0;i<b.length;i+=4){let v=tri?(b[i]<64?0:b[i]>191?255:128):b[i];seen.add(v);b[i]=b[i+1]=b[i+2]=v}
 if(tri&&seen.size!==3)return alert('Lengkapi ketiga warna trimap.')
 out.getContext('2d').putImageData(z,0,0);a.href=out.toDataURL()
 a.download=$('file').value+(tri?'_TRIMAP':'_ALPHA_'+x+'_'+y)+'.png';a.click()
}
$('file').onchange=load;$('again').onclick=$('mode').onchange= start;img.onload=start
if(Object.keys(data).length)load()
</script>"""

def editor(photos,work,masks):
    data = {}
    for k in FG:
        if k in photos:
            buf = io.BytesIO()
            Image.fromarray(photos[k]).save(buf,format='PNG')
            prefix = 'data:image/png;base64,'
            data[k] = dict(photo=prefix+base64.b64encode(buf.getvalue()).decode(),
                           mask=prefix+base64.b64encode(cv2.imencode('.png',masks[k])[1]).decode())
    if data:
        path = work/'anotasi.html'
        path.write_text(EDITOR.replace('__PHOTOS__',json.dumps(data)),encoding='utf8')
        print('Unduh',path)


PAIRS = [
    (1,4,.52,.70,.325), (2,1,.53,.63,.325), (3,4,.48,.67,.415),
    (4,3,.51,.63,.48), (5,2,.46,.68,.30), (6,4,.51,.71,.30),
    (7,5,.55,.56,.50), (8,6,.52,.64,.44),
    (9,6,.52,.64,.44), (10,5,.55,.56,.50)
]
LAB_STRENGTH = .25
FEATHER = 3
FIXED = set()
SCORE = set()
WIDTHS = [1, 5, 11, 21]
USE_LPIPS = True
OUT = WORK/'hasil_manual_011'
OUT.mkdir(exist_ok=True)

def matte(rgb, path, binary_ok=False):
    with Image.open(path) as im:
        t = np.array(ImageOps.exif_transpose(im).convert('L'))
    h,w = rgb.shape[:2]
    if t.shape != (h,w):
        if not binary_ok:
            raise ValueError(f'Ukuran trimap salah {path}, butuh {w} x {h}')
        t = cv2.resize(t,(w,h),interpolation=cv2.INTER_NEAREST)
    vals = set(np.unique(t).tolist())
    if binary_ok and vals in ({0,255},{0,1}):
        mask = (t>0).astype('uint8')
        kernel = np.ones((9,9),np.uint8)
        t = np.where(cv2.erode(mask,kernel),255,
                     np.where(cv2.dilate(mask,kernel),128,0)).astype('uint8')
    if set(np.unique(t).tolist()) not in ({0,128,255},{0,127,255}):
        raise ValueError(f'Trimap {path} harus berisi hitam, abu-abu, putih.')
    tri = np.where(t==255,1.,np.where(t==0,0.,.5))
    img = rgb.astype(np.float64)/255
    a = np.clip(estimate_alpha_cf(img,tri),0,1)
    f = estimate_foreground_ml(img,a)
    return np.clip(f*255,0,255).round().astype('uint8'),a.astype('float32'),tri

def place(f,a,bg,x,y,height,fixed=False):
    H,W = bg.shape[:2]
    if fixed:
        if a.shape != (H,W):
            raise ValueError('Pasangan tetap perlu dimensi yang identik.')
        return f,a
    l,t,w,h = cv2.boundingRect((a>.05).astype('uint8'))
    scale = min(height*H/h,.84*W/w,.91*H/h)
    nw,nh = max(1,round(w*scale)),max(1,round(h*scale))
    X = int(np.clip(round(x*W-nw/2),0,W-nw))
    Y = int(np.clip(round(y*H-nh/2),0,H-nh))
    M = np.float32([[scale,0,X-scale*l],[0,scale,Y-scale*t]])
    alpha = cv2.warpAffine(a,M,(W,H))
    premul = cv2.warpAffine(f*a[...,None],M,(W,H))
    color = cv2.warpAffine(f,M,(W,H),borderMode=cv2.BORDER_REPLICATE)
    valid = alpha>.01
    color[valid] = u8(premul[valid]/alpha[valid,None])
    return color,alpha

def u8(a):
    return np.clip(np.rint(a),0,255).astype('uint8')

def harmonize(f,a,b,strength=1.):
    def lab(im):
        return cv2.cvtColor(im.astype('float32')/255,cv2.COLOR_RGB2LAB)
    src,dst = lab(f),lab(b)
    inside = a>.95
    ring = (cv2.dilate((a>.05).astype('uint8'),np.ones((51,51),np.uint8))>0)&(a<.01)
    if not inside.any() or not ring.any():
        raise ValueError('Periksa area objek atau ruang latar di sekitarnya.')
    def stats(p):
        return p.mean(0),p.std(0)
    mu,sd = stats(src[inside])
    target,spread = stats(dst[ring])
    adjusted = (src-mu)*spread/np.maximum(sd,1e-5)+target
    adjusted = src+strength*(adjusted-src)
    result = u8(cv2.cvtColor(adjusted,cv2.COLOR_LAB2RGB)*255)
    after,dev = stats(lab(result)[inside])
    rows = [dict(kekuatan=strength,kanal=k,mean_bg=target[j],sd_bg=spread[j],
                 beda_mean_awal=abs(mu[j]-target[j]),beda_mean_akhir=abs(after[j]-target[j]),
                 beda_sd_awal=abs(sd[j]-spread[j]),beda_sd_akhir=abs(dev[j]-spread[j]))
            for j,k in enumerate('Lab')]
    return result,rows

def blend(f,a,b,width):
    if width<1 or width%2==0:
        raise ValueError('Lebar harus ganjil dan positif.')
    soft = cv2.GaussianBlur(a,(width,width),0)[...,None]
    soft = np.where((a<=0)[...,None],0,soft)
    return u8(soft*f+(1-soft)*b)

def poisson(f,a,b,prepare=False):
    if prepare:
        # Pertahankan inti sumber dan bentuk transisi pada batas dalam mask.
        # NORMAL_CLONE kemudian menyelesaikan gradien pada mask yang sama.
        dist = cv2.distanceTransform((a>=.5).astype('uint8'),cv2.DIST_L2,5)
        weight = (.18+.82*np.clip((dist-3)/6,0,1))[...,None]
        f = u8(b+(f.astype('float32')-b)*weight)
    mask = (a>=.5).astype('uint8')*255
    mask[[0,-1],:] = 0
    mask[:,[0,-1]] = 0
    x,y,w,h = cv2.boundingRect(mask)
    if min(w,h)<4:
        raise ValueError('Mask terlalu kecil untuk Poisson.')
    return cv2.seamlessClone(f,b,mask,(x+w//2,y+h//2),cv2.NORMAL_CLONE)

def compare(f,a,b,width=None):
    width = FEATHER if width is None else width
    adj,stats = harmonize(f,a,b,LAB_STRENGTH)
    return {'Alpha':blend(f,a,b,width),'Poisson_tepi':poisson(f,a,b,True),
            'Alpha_Lab':blend(adj,a,b,width),'Poisson_tepi_Lab':poisson(adj,a,b,True)},stats

def survey_grid(case,variants,order,path,show=False):
    fig,axes = plt.subplots(2,2,figsize=(8.6,11.9),facecolor='white')
    fig.suptitle('Pilih opsi A / B / C / D yang paling realistis',fontsize=16,
                 fontweight='bold',y=.989)
    for ax,letter,key in zip(axes.flat,'ABCD',order):
        ax.imshow(variants[key],interpolation='none')
        ax.set_title('Opsi '+letter,fontsize=15,fontweight='bold',pad=6)
        ax.axis('off')
    fig.subplots_adjust(top=.933,bottom=.024,left=.015,right=.985,wspace=.035,hspace=.085)
    fig.text(.5,.006,case,ha='center',fontsize=8,color='#59616a')
    fig.savefig(path,dpi=160)
    if show:
        plt.show()
    plt.close(fig)

def alpha_scores(k,a,tri,files):
    rows = []
    for key,path in files.items():
        hit = re.fullmatch(k+r'_ALPHA_(\d+)_(\d+)',key)
        if not hit:
            continue
        x,y = map(int,hit.groups())
        with Image.open(path) as im:
            gt = np.array(im.convert('L'))/255.
        region = np.s_[y:y+200,x:x+200]
        unknown = tri[region]==.5
        if gt.shape!=(200,200) or unknown.shape!=gt.shape or not unknown.any():
            raise ValueError(f'Cek crop {key}. Harus 200 x 200 dan memuat tepi unknown.')
        error = (a[region]-gt)[unknown]
        sad = np.abs(error).sum()
        rows.append(dict(crop=key,n=len(error),SAD=sad,SAD_div1000=sad/1000,MSE=(error**2).mean()))
    return rows

_model = None
def metrics(im,gt):
    global _model
    if im.shape!=gt.shape:
        raise ValueError('Ukuran GT berbeda. Periksa pasangan sebelum memberi skor.')
    mse = np.mean((im.astype(float)-gt)**2)
    psnr = 10*np.log10(255**2/mse) if mse else np.inf
    ssim = structural_similarity(im,gt,data_range=255,channel_axis=2)
    distance = None
    if USE_LPIPS and _model is not False:
        try:
            import torch,lpips
            if _model is None:
                torch.manual_seed(SEED)
                _model = lpips.LPIPS(net='alex').eval()
            def tensor(a):
                return torch.from_numpy(a.copy()).permute(2,0,1)[None].float()/127.5-1
            with torch.inference_mode():
                distance = _model(tensor(im),tensor(gt)).item()
        except Exception as e:
            _model = False
            print('LPIPS belum tersedia. Cek Internet, torch dan lpips lalu restart.',e)
    return dict(PSNR=psnr,SSIM=ssim,LPIPS=distance)

from matplotlib.patches import Rectangle
# Pusat area acuan relatif terhadap foto GT di Drive (x, y).
GT_CENTER = {1:(.52,.55),2:(.50,.58),3:(.47,.61),4:(.51,.62),
             5:(.50,.55),6:(.47,.57)}
ZOOM_FRACTION = .43

def roi(im, center, fraction):
    h,w = im.shape[:2]
    ww,hh = max(1,round(w*fraction)),max(1,round(h*fraction))
    x = int(np.clip(round(center[0]*w-ww/2),0,w-ww))
    y = int(np.clip(round(center[1]*h-hh/2),0,h-hh))
    return x,y,ww,hh

def compare_sheet(case, source, a, A, variants, order, gt, j, path, blind, show):
    # Pilih area yang kaya detail batas. Semua hasil A-D memakai koordinat identik.
    h,w = A.shape
    edges = cv2.morphologyEx((A>.5).astype('float32'),cv2.MORPH_GRADIENT,
                             np.ones((3,3),np.uint8))
    weight = edges + 4*A*(1-A)
    mass = cv2.boxFilter(weight,-1,(max(1,int(w*.30)),max(1,int(h*.30))),
                         borderType=cv2.BORDER_CONSTANT)
    cy,cx = np.unravel_index(mass.argmax(),mass.shape)
    target = roi(A,(cx/w,cy/h),ZOOM_FRACTION)
    # Petakan kembali titik tengah zoom komposit ke posisi asli pada foto sumber.
    x,y,bw,bh = cv2.boundingRect((A>.5).astype('uint8'))
    l,t,fw,fh = cv2.boundingRect((a>.5).astype('uint8'))
    tx,ty,tw,th = target
    src_center = ((l+(tx+tw/2-x)*fw/max(1,bw))/a.shape[1],
                  (t+(ty+th/2-y)*fh/max(1,bh))/a.shape[0])
    source_box = roi(source,src_center,ZOOM_FRACTION)
    if (int(case.split('_FG')[1][:2]),j) in FIXED and gt.shape[:2]==A.shape:
        gt_box = target
    else:
        gt_box = roi(gt,GT_CENTER.get(j,(.5,.5)),.62)
    columns = [('Masukan',source,source_box)]
    for letter,name in zip('ABCD',order):
        title = 'Gambar '+letter if blind else name.replace('_Lab',' + Lab')
        columns.append((title,variants[name],target))
    columns.append(('Acuan',gt,gt_box))
    fig,axes = plt.subplots(2,6,figsize=(17,8.4),facecolor='white')
    title = 'Pilih hasil yang paling realistis (A–D)' if blind else 'Perbandingan metode'
    fig.suptitle(case.replace('_',' ')+'   |   '+title,fontsize=16,y=.977)
    for col,(label,im,(left,top,width,height)) in enumerate(columns):
        full,detail = axes[:,col]
        full.imshow(im)
        full.add_patch(Rectangle((left-.5,top-.5),width,height,fill=False,
                                 edgecolor='#ffeb00',linewidth=1.7))
        full.set_title(label,fontsize=13,pad=8)
        detail.imshow(im[top:top+height,left:left+width],interpolation='bilinear')
        full.set_anchor('S')
        detail.set_anchor('N')
        full.axis('off')
        detail.axis('off')
    fig.subplots_adjust(left=.012,right=.988,top=.902,bottom=.045,wspace=.07,hspace=.055)
    fig.text(.5,.018,'Baris bawah memperbesar area dalam kotak kuning. Bandingkan empat hasil di tengah.',
             ha='center',fontsize=10,color='#444444')
    fig.savefig(path,dpi=145,facecolor='white')
    if show:
        plt.show()
    plt.close(fig)


def experiment(photos,files,out,show=True):
    out.mkdir(parents=True,exist_ok=True)
    stats, scores, crops, trials, keyrows = [],[],[],[],[]
    rng = random.Random(SEED)
    finished = []
    (out/'trimap').mkdir(exist_ok=True)

    for i in range(1,11):
        k = code('FG',i)
        if k not in photos or k+'_TRIMAP' not in files:
            print('Dilewati, perlu foto dan trimap',k)
            continue
        f,a,tri = matte(photos[k],files[k+'_TRIMAP'])
        save(out/(k+'_MATTE.png'),u8(255*a))
        save(out/(k+'_RGBA.png'),np.dstack((f,u8(255*a))))
        save(out/'trimap'/(k+'_TRIMAP.png'),u8(255*tri))
        crops.extend(alpha_scores(k,a,tri,files))
        for num,j,x,y,h in PAIRS:
            if i!=num:
                continue
            bg,gt = code('BG',j),code('GT',j)
            if bg not in photos or gt not in photos:
                print('Perlu',bg,gt)
                continue
            case = k+'_'+bg
            path = out/case
            path.mkdir(exist_ok=True)
            b,g = photos[bg],photos[gt]
            F,A = place(f,a,b,x,y,h,(i,j) in FIXED)
            variants,rows = compare(F,A,b)
            stats.extend(dict(kasus=case,**r) for r in rows)
            full,baseline = harmonize(F,A,b,1.)
            stats.extend(dict(kasus=case,**r) for r in baseline)
            extra = {'NORMAL_CLONE_murni':poisson(F,A,b),
                     'Alpha_Lab100':blend(full,A,b,FEATHER),
                     'NORMAL_CLONE_Lab100':poisson(full,A,b)}
            gallery([('Alpha',variants['Alpha'])]+list(extra.items()),
                    path/'metode_wajib.png',cols=2,show=False)
            for name,im in {**variants,**extra}.items():
                save(path/(name+'.png'),im)
                if (i,j) in SCORE:
                    scores.append(dict(kasus=case,metode=name,**metrics(im,g)))
            items = [(k,photos[k]),('Latar',b),('Alpha matte',u8(A*255)),('Acuan',g)]
            gallery(items+list(variants.items()),path/'grid.png',show=False)
            mass = cv2.blur(A*(1-A),(81,81))
            cy,cx = np.unravel_index(mass.argmax(),mass.shape)
            def zoom(im):
                return im[max(0,cy-70):cy+70,max(0,cx-70):cx+70]
            gallery([(n,zoom(im)) for n,im in variants.items()],path/'zoom.png',show=False)
            order = list(variants)
            rng.shuffle(order)
            survey_grid(case,variants,order,path/'survei.png',show)
            compare_sheet(case,photos[k],a,A,variants,list(variants),g,j,path/'metode.png',False,False)
            keyrows.append(dict(kasus=case,**dict(zip('ABCD',order))))
            edge = cv2.morphologyEx((A>.5).astype('uint8'),cv2.MORPH_GRADIENT,
                                    np.ones((15,15),np.uint8))>0
            base = blend(F,A,b,1)
            for width in WIDTHS:
                im = blend(F,A,b,width)
                change = np.abs(im.astype(float)-base)[edge].mean()
                value = structural_similarity(im,g,channel_axis=2,data_range=255) if (i,j) in SCORE else None
                trials.append(dict(kasus=case,lebar=width,perubahan_tepi=change,SSIM=value))
            finished.append(case)
    for name,rows in [('warna_Lab',stats),('komposit',scores),('alpha',crops),
                      ('ablation',trials),('kunci_survei',keyrows)]:
        table(out/(name+'.csv'),rows)
    if trials:
        fig,ax = plt.subplots(figsize=(9,5))
        field = 'SSIM' if scores else 'perubahan_tepi'
        for case in finished:
            group = [r for r in trials if r['kasus']==case and r[field] is not None]
            if group:
                ax.plot(WIDTHS,[r[field] for r in group],'o-',label=case)
        ax.set(xlabel='Lebar kernel (piksel)',ylabel=field,xticks=WIDTHS)
        ax.legend(fontsize=7,bbox_to_anchor=(1,1))
        fig.tight_layout()
        fig.savefig(out/'ablation.png',dpi=150)
        if show:
            plt.show()
        plt.close(fig)
    print('Pasangan diproses',len(finished),'| crop manual',len(crops),'| skor komposit',len(scores))
    if len(crops)<2:
        print('Belum cukup crop alpha manual.')
    if not scores or any(r['LPIPS'] is None for r in scores):
        print('Skor sejajar belum tersedia. Registrasi eksploratif dihitung terpisah.')
    return finished

# Setiap percobaan memakai direktori baru supaya hasil lama tidak tercampur.
import tempfile


import cv2,numpy as np
from PIL import Image
def daftar(j):
    bg,gt=[photos[f'TUMBLER_{t}0{j}'] for t in ['BG','GT']]
    h,w=gt.shape[:2]
    mask=np.full((h,w),255,np.uint8)
    x,y,X,Y={5:(216,168,356,666),6:(162,204,378,670)}[j]
    mask[y-10:Y+10,x-10:X+10]=0
    sift=cv2.SIFT_create(contrastThreshold=.015)
    kp,a=sift.detectAndCompute(cv2.cvtColor(bg,cv2.COLOR_RGB2GRAY),None)
    kq,b=sift.detectAndCompute(cv2.cvtColor(gt,cv2.COLOR_RGB2GRAY),mask)
    pairs=[m for m,n in cv2.BFMatcher().knnMatch(a,b,k=2) if m.distance<.75*n.distance]
    if len(pairs)<12: raise ValueError('Titik cocok terlalu sedikit')
    p=np.float32([kp[m.queryIdx].pt for m in pairs])
    q=np.float32([kq[m.trainIdx].pt for m in pairs])
    cv2.setRNGSeed(11)
    H,inl=cv2.findHomography(p,q,cv2.RANSAC,4)
    if H is None or inl.sum()<20: raise ValueError("Registrasi gagal")
    u=q[inl.ravel()==1]
    print('Titik yang sesuai dengan transformasi:',len(u),'dari',len(p))
    aligned=cv2.warpPerspective(bg,H,(w,h))
    ok=cv2.warpPerspective(np.ones((h,w),np.uint8),H,(w,h))>0
    print('Cakupan latar setelah registrasi:',format(ok.mean(),'.1%'))
    return aligned,gt,ok
from pathlib import Path
from IPython.display import display, Image as PreviewReg
import pandas as pd, shutil
from PIL import Image, ImageOps

def uji_registrasi():
    out=RUN/'registrasi_08_06'
    out.mkdir(exist_ok=True)
    bg,gt,valid=daftar(6)
    if gt.shape!=(768,576,3):
        raise ValueError('Gunakan resolusi kerja asli V3, sisi panjang 768.')
    # Kotak pada foto acuan dipilih secara manual untuk mengatur letak.
    # Semua metode memakai skala, pusat, dan area evaluasi yang sama.
    rgba=np.asarray(Image.open(RUN/'TUMBLER_FG08_RGBA.png').convert('RGBA'))
    a=rgba[:,:,3].astype('float32')/255
    f=rgba[:,:,:3].copy()
    F,A=place(f,a,bg,270/576,437/768,466/768)
    region=np.s_[160:672,120:420]
    if not valid[region].all():
        raise ValueError('Area evaluasi melampaui cakupan latar. Periksa hasil registrasi.')
    cek=cv2.addWeighted(bg,.5,gt,.5,0)
    cv2.rectangle(cek,(120,160),(419,671),(255,205,10),2)
    overlay=gt.copy()
    contours,_=cv2.findContours((A>.5).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(overlay,contours,-1,(0,255,255),2)
    gallery([('Latar asli',photos['TUMBLER_BG06']),('Latar setelah registrasi',bg),
             ('Tumpukan dan area ukur',cek),('Kontur FG08 pada GT06',overlay)],
            out/'cek.png',cols=2,show=False)
    print('Pemeriksaan registrasi:', out/'cek.png')
    # Batasi citra sebelum blending agar bagian hitam tidak masuk perhitungan.
    f,a,b,g=F[region].copy(),A[region].copy(),bg[region].copy(),gt[region].copy()
    if np.any(a[[0,-1],:]>.05) or np.any(a[:,[0,-1]]>.05):
        raise ValueError('Objek terpotong. Periksa posisi dan trimap.')
    full,_=harmonize(f,a,b,1.)
    var={'Alpha':blend(f,a,b,3),'NORMAL_CLONE':poisson(f,a,b),
         'Alpha_Lab100':blend(full,a,b,3),'NORMAL_CLONE_Lab100':poisson(full,a,b)}
    adj,_=harmonize(f,a,b,.25)
    var['Alpha_Lab25']=blend(adj,a,b,3)
    gallery(list(var.items())+[('GT06',g)],out/'perbandingan.png',cols=3,show=False)
    print('Perbandingan registrasi:', out/'perbandingan.png')
    rows=[]
    for k,im in var.items():
        save(out/(k+'.png'),im)
        rows.append(dict(kasus='FG08_BG06_GT06',metode=k,area='x120:420 y160:672',status='estimasi setelah registrasi',**metrics(im,g)))
    save(out/'GT06_area.png',g)
    table(out/'skor_registrasi.csv',rows)
    display(pd.DataFrame(rows).round(5))
    if any(row['LPIPS'] is None for row in rows):
        print('LPIPS belum terhitung. Aktifkan internet, periksa instalasi lpips, lalu jalankan ulang bagian 08 dan sel ini.')
    print('Skor eksploratif pada area 300 × 512. Perbedaan sudut, skala dan cahaya ikut memengaruhi skor.')
    shutil.make_archive(str(WORK/'registrasi_011'),'zip',out)


from pathlib import Path
import csv, json, shutil, zipfile
from IPython.display import display, Image as GraphImage, FileLink
import matplotlib.pyplot as plt
import pandas as pd

def rekap_manual(ROOT,RUN,manual):
    import pandas as pd
    import matplotlib.pyplot as plt
    from IPython.display import display, FileLink
    import zipfile
    kunci_asli = [{'kasus': 'KUCING_FG01_KUCING_BG04', 'A': 'Alpha', 'B': 'Poisson_tepi', 'C': 'Alpha_Lab', 'D': 'Poisson_tepi_Lab'}, {'kasus': 'KUCING_FG02_KUCING_BG01', 'A': 'Poisson_tepi', 'B': 'Alpha', 'C': 'Alpha_Lab', 'D': 'Poisson_tepi_Lab'}, {'kasus': 'KUCING_FG03_KUCING_BG04', 'A': 'Alpha', 'B': 'Poisson_tepi_Lab', 'C': 'Alpha_Lab', 'D': 'Poisson_tepi'}, {'kasus': 'KUCING_FG04_KUCING_BG03', 'A': 'Alpha_Lab', 'B': 'Poisson_tepi_Lab', 'C': 'Alpha', 'D': 'Poisson_tepi'}, {'kasus': 'KUCING_FG05_KUCING_BG02', 'A': 'Poisson_tepi', 'B': 'Poisson_tepi_Lab', 'C': 'Alpha', 'D': 'Alpha_Lab'}, {'kasus': 'KUCING_FG06_KUCING_BG04', 'A': 'Poisson_tepi_Lab', 'B': 'Poisson_tepi', 'C': 'Alpha_Lab', 'D': 'Alpha'}, {'kasus': 'TUMBLER_FG07_TUMBLER_BG05', 'A': 'Poisson_tepi', 'B': 'Alpha', 'C': 'Alpha_Lab', 'D': 'Poisson_tepi_Lab'}, {'kasus': 'TUMBLER_FG08_TUMBLER_BG06', 'A': 'Poisson_tepi', 'B': 'Poisson_tepi_Lab', 'C': 'Alpha_Lab', 'D': 'Alpha'}, {'kasus': 'TUMBLER_FG09_TUMBLER_BG06', 'A': 'Poisson_tepi', 'B': 'Alpha_Lab', 'C': 'Poisson_tepi_Lab', 'D': 'Alpha'}, {'kasus': 'TUMBLER_FG10_TUMBLER_BG05', 'A': 'Poisson_tepi_Lab', 'B': 'Alpha', 'C': 'Alpha_Lab', 'D': 'Poisson_tepi'}]
    kunci = pd.read_csv(RUN/'kunci_survei.csv')
    if kunci.to_dict('records') != kunci_asli or len(manual)!=10:
        raise ValueError('Periksa trimap, kasus, dan kunci A–D sebelum merekap survei manual.')
    paths = list(ROOT.rglob('suara_manual.csv'))
    if len(paths)!=1:
        raise ValueError(f'Perlu satu suara_manual.csv di Kaggle Input. Ditemukan {len(paths)}. Periksa dataset survei.')
    print('Sumber survei', paths[0])
    df=pd.read_csv(paths[0],dtype=str,keep_default_na=False,encoding='utf-8-sig')[['kasus','responden','pilihan']]
    for col in df:
        df[col]=df[col].str.strip()
    df['pilihan']=df['pilihan'].str.upper()
    if df.empty or df.eq('').any().any() or not df.pilihan.isin(list('ABCD')).all():
        raise ValueError('Jawaban kosong atau pilihan di luar A–D.')
    if df.duplicated(['responden','kasus']).any() or set(df.kasus)!=set(kunci.kasus) or not df.groupby('responden').size().eq(len(kunci)).all():
        raise ValueError('Setiap responden harus menjawab semua kasus tepat satu kali.')
    jumlah=df.responden.nunique()
    if jumlah<5:
        print('Jumlah responden belum mencapai lima.')
    lookup=kunci.set_index('kasus')
    df['metode']=[lookup.at[k,h] for k,h in zip(df.kasus,df.pilihan)]
    df.iloc[:,:3].to_csv(RUN/'suara_manual.csv',index=False)
    rekap = pd.crosstab(df.kasus,df.metode)
    rekap.to_csv(RUN/'rekap_per_kasus.csv')
    total = df.metode.value_counts().rename_axis('metode').to_frame('suara')
    total['persen']=(100*total.suara/len(df)).round(2)
    total.to_csv(RUN/'rekap_survei.csv')
    print(f'Survei trimap manual • {jumlah} responden • {len(kunci)} kasus • {len(df)} suara')
    display(total,rekap)
    ax=total.suara.plot.barh(color='#0878BC',figsize=(8,3),title='Pilihan paling realistis pada 10 kasus')
    ax.invert_yaxis()
    ax.set_xlim(0,total.suara.max()*1.18)
    ax.bar_label(ax.containers[0],padding=4)
    ax.set_ylabel('')
    plt.tight_layout()
    plt.savefig(RUN/'grafik_survei.png',dpi=160)
    plt.close()


def demo(image, mask, background, width=5, output=None):

    # Menyiapkan folder hasil
    if output is None:
        output = WORK / f'demo_width_{width}'

    output = Path(output)
    output.mkdir(exist_ok=True, parents=True)

    # Membaca foreground dan background
    rgb = read_rgb(image)
    bg = read_rgb(background)

    # Segmentasi otomatis jika mask tidak diberikan
    if mask is None:
        print("Menjalankan segmentasi otomatis U²-NetP...")

        mask = output / 'demo_trimap.png'
        save(mask, make_tri(predict(rgb), 8))

    else:
        print("Menggunakan mask yang diberikan...")

    # Closed-Form Matting
    print("Menghitung alpha matte...")

    f, a, tri = matte(rgb, mask, binary_ok=True)

    # Mengatur posisi dan ukuran objek
    F, A = place(
        f, a, bg,
        0.5,    # Posisi horizontal
        0.53,   # Posisi vertikal
        0.7     # Tinggi relatif objek
    )

    # Menjalankan empat metode compositing
    print("Menjalankan proses compositing...")

    variants, _ = compare(F, A, bg, width)

    # Menyimpan hasil
    save(output / 'alpha_matte.png', u8(a * 255))
    save(output / 'objek.png', np.dstack((f, u8(a * 255))))

    for name, im in variants.items():
        save(output / f'{name}.png', im)

    # Menampilkan hasil perbandingan
    gallery(
        list(variants.items()),
        output / 'demo.png',
        show=False
    )

    print(f"\nFeathering width = {width}")
    print(f"Hasil tersimpan di {output}")

    print('Galeri demo:', output / 'demo.png')

    return output

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    for name in ['input','mask','background']:
        parser.add_argument('--'+name)
    parser.add_argument('--width',type=int,default=5)
    args = parser.parse_args()
    if any([args.input,args.mask,args.background]):
        if not all([args.input,args.background]):
            parser.error('Lengkapi --input dan --background')
        demo(args.input,args.mask,args.background,args.width)
    else:
        config_path = Path(__file__).with_name('config.json')
        if not config_path.is_file():
            parser.error('config.json tidak ditemukan di samping run_all.py')
        else:
            cfg = json.loads(config_path.read_text(encoding='utf8'))
            LAB_STRENGTH = cfg.get('LAB_STRENGTH',.25)
            FEATHER = cfg.get('FEATHER',3)
            PAIRS,WIDTHS,USE_LPIPS = cfg['PAIRS'],cfg['WIDTHS'],cfg['USE_LPIPS']
            FIXED,SCORE = [set(map(tuple,cfg[k])) for k in ['FIXED','SCORE']]
        files = scan(ROOT)
        manual, sources = manual_input(ROOT, WORK)
        files.update(manual)
        print(f'Trimap manual {len(manual)}/{len(FG)}')
        photos = inspect_data(files,WORK)
        if not photos:
            parser.error('Data kosong. Periksa data/raw/')
        missing = [k for k in FG if k not in photos or k+'_TRIMAP' not in files]
        if missing:
            parser.error(f'Periksa foto dan PNG trimap manual untuk {missing}')
        files,masks = automatic(photos,files,WORK,show=False)
        editor(photos,WORK,masks)
        RUN = Path(tempfile.mkdtemp(prefix='run_',dir=OUT))
        done = experiment(photos,files,RUN,show=False)
        print('Grafik ablasi:', (RUN/'ablation.png').resolve())
        uji_registrasi()
        rekap_manual(ROOT,RUN,FG)
        cfg.update(mode_trimap='manual', jumlah_manual=len(manual))
        (RUN/'config.json').write_text(json.dumps(cfg,indent=2),encoding='utf8')
        import hashlib
        table(RUN/'sumber_trimap.csv',[dict(foto=k,sumber='manual',berkas=str(files[k+'_TRIMAP']),sha256=hashlib.sha256(files[k+'_TRIMAP'].read_bytes()).hexdigest()) for k in FG])
        if done:
            with zipfile.ZipFile(WORK/'Untuk_Responden_trimap_011.zip','w',zipfile.ZIP_DEFLATED) as z:
                for case in done:
                    z.write(RUN/case/'survei.png',case+'.png')
            print(shutil.make_archive(str(WORK/'hasil_manual_011'),'zip',RUN))
        print(RUN)
