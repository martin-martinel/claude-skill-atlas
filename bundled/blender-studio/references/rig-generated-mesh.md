# Rigging a dense AI-generated mesh (quadruped example)

Proven on a Tripo-generated French bulldog: 753k verts / 1.47M tris, ~1 m long along X (head +X), Z up, ground at z = -0.392. Heat weighting is too slow/fragile at this density, so weights are computed in numpy.

## 1. Landmarks
```python
import numpy as np
co = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
co = co @ np.array(ob.matrix_world)[:3, :3].T + np.array(ob.matrix_world)[:3, 3]
x, y, z = co.T
# x-slices (zmin/zmax/ymin/ymax every 5 cm) show body, neck, head
# low verts (z < ground+0.14) split by sign(x), sign(y) -> 4 paw centres
# tail: min-x verts near y=0 at upper z; ears: z > head-top, by sign(y)
```
Save `co` to `.npy` so later scripts don't re-import the GLB.

## 2. Weights
```python
def ss(a, b, v):                      # vectorised smoothstep, works for a > b too
    t = np.clip((v-a)/(b-a), 0, 1); return t*t*(3-2*t)
W = {}
legs = {'FL': (cx, cy, z0, z1, r, z_knee), ...}   # leg column centre, fade band, radius, joint height
legtot = 0
for k, (cx, cy, z0, z1, r, zk) in legs.items():
    L = ss(z0, z1, z) * (1 - ss(r*0.75, r, np.hypot(x-cx, y-cy)))
    lo = ss(zk+0.02, zk-0.03, z)
    W[k+'_up'], W[k+'_lo'] = L*(1-lo), L*lo; legtot = legtot + L
legtot = np.clip(legtot, 0, 1)
T = (1-ss(0.03, 0.055, dist_to_tail_point)) * ss(-0.37, -0.40, x) * (1-legtot); W['tail'] = T
rest = (1-legtot)*(1-T)
headW = ss(0.21, 0.30, x)*ss(-0.13, -0.03, z)        # head after neck, above jaw line
earL = ss(0.27, 0.31, z)*ss(0.03, 0.06, y)*ss(0.2, 0.24, x)   # earR mirrors y
W['earL'] = rest*headW*earL; W['head'] = rest*headW*(1-earL-earR).clip(0, 1)
hip = 1-ss(-0.22, 0.0, x); W['hips'] = rest*(1-headW)*hip; W['chest'] = rest*(1-headW)*(1-hip)
assert np.allclose(sum(W.values()), 1, atol=1e-4)
```
Write fast (quantized batches):
```python
for name, w in W.items():
    vg = ob.vertex_groups.new(name=name); q = np.round(w*40).astype(int)
    for lvl in range(1, 41):
        idx = np.nonzero(q == lvl)[0]
        if len(idx): vg.add(idx.tolist(), lvl/40, 'REPLACE')
```

## 3. Bones
Hierarchy: root → body → {hips → (tail, hind legs), chest → (head → ears, front legs)}. Leg chain `X_up` → `X_lo` (connected), feet bones `X_foot` unparented at the paw for IK targets. Set `roll = 0` everywhere, then **print local axes**:
- vertical leg bones: local Z = world +Y → positive local-Z rotation swings the foot backward.
- body/head bones pointing +X: local X = world −Y → positive local-X rotation = nose **up**.
- hips bone pointing −X: positive local-X raises the rump.

## 4. IK
```python
c = pb['FL_lo'].constraints.new('IK'); c.target = rig; c.subtarget = 'FL_foot'; c.chain_count = 2
for bn in ('FL_lo', 'FL_up'): pb[bn].lock_ik_x = pb[bn].lock_ik_y = True
```
Give straight legs a slight rest bend (move the joint 1 cm toward −X) so they fold the right way. Animate foot bones in world space by converting: `b.location = R_rest.inverted() @ (world - rest_head)`; no `view_layer.update()` per bone (it re-evaluates the 1.5M-tri mesh — very slow).

## 5. Procedural motion that read well (4 s, 30 fps)
- 0–1 s excitement: hips yaw ±14° at 2.6 Hz (butt wiggle), tail ±48° at 4.5 Hz, head tilt 16° toward camera, alternating front-paw taps (2 cm).
- 1–2 s play bow: body pitch −16°, body z −7 cm, hips +8° (rump up), front paws reach +7 cm, head counter-pitches up.
- 2–4 s bounding: period 0.62 s, front feet stance 0–42 % of the cycle, hind offset 42 %; plant position = root x at mid-stance; swing lifts 6–7.5 cm with sin; body z bob 6 cm, pitch ±11°, ears flap on landing.
- Ramp travel speed in over 0.35 s and blend feet from standing over 0.15 s to avoid pops.
