from pathlib import Path

import numpy as np
from scipy.ndimage import map_coordinates

root = Path(__file__).resolve().parents[2]
out = root / 'thaw-viewer/assets/terrain'
out.mkdir(parents=True, exist_ok=True)
scan = np.load(root / 'tools/viewer/source/mountainside_relief_256.npy')

def smooth(a, b, v):
    t = np.clip((v-a)/(b-a), 0, 1)
    return t*t*(3-2*t)

def sample_scan(u, v):
    u = np.abs(np.mod(u, 2)-1)*(scan.shape[1]-1)
    v = np.abs(np.mod(v, 2)-1)*(scan.shape[0]-1)
    return map_coordinates(scan, [v, u], order=1, mode='nearest')

xs = np.arange(-360,421,3,dtype=np.float32)
zs = np.arange(-380,302,3,dtype=np.float32)
x,z = np.meshgrid(xs,zs)
# One continuous escarpment beyond the east and north camera bounds. The
# contour follows the Rime/Glass route at a safe distance rather than making
# an oval island around either site.
axis = 90 + 0.12*(x-120) + 8*np.sin(x*.020+0.4) + 3*np.sin(x*.057-0.9)
d = z-axis
east = smooth(-35,115,x)
wall = 37*smooth(-23,17,d)
fracture = sample_scan((x+41)/115+z*.0009,(z+36)/98-x*.0012)-.68
detail = sample_scan((x+89)/42,(z-17)/57)-.68
relief = (fracture*17 + detail*6)*smooth(-12,29,d)
field = east*np.maximum(0,wall+relief)
# A low, long moraine holds the near side of the valley without an isolated
# crescent in the camera. It extends beyond the map rather than ending at a
# visible radial boundary.
south = (6.0 + 2.5*np.sin(x*.032+z*.017))*smooth(25,-55,z)*smooth(25,145,x)
field += np.maximum(0,south)
# All public road tread and station contact stay on their accepted heights.
routes = [((0,0),(90,30)),((90,30),(180,30))]
dist = np.full_like(field,1e6)
for (ax,az),(bx,bz) in routes:
    dx=bx-ax;dz=bz-az
    t=np.clip(((x-ax)*dx+(z-az)*dz)/(dx*dx+dz*dz),0,1)
    dist=np.minimum(dist,np.hypot(x-(ax+t*dx),z-(az+t*dz)))
mask = smooth(15,42,dist)*smooth(48,76,np.hypot(x,z))
field *= mask
field = field.astype('<f4')
field.tofile(out/'rime_field_v1_f32.bin')
print(field.shape,field.max(),np.percentile(field,[50,90,99]),np.count_nonzero(field))
for p in [(0,0),(90,30),(135,30),(180,30),(180,90),(230,140),(150,-30)]:
    ix=round((p[0]+360)/3);iz=round((p[1]+380)/3)
    print(p,field[iz,ix])
