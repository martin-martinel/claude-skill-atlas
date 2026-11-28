# Photoreal look-dev recipes (Cycles, Blender 5.3)

All values in metres. Full working scene: `../examples/whiskey_still_life.py` (idempotent: clears the scene, rebuilds everything, sets camera/render). Look shader nodes up by type when editing someone else's file; in your own fresh materials `nodes["Principled BSDF"]` is fine.

## Glassware by lathe
```python
def lathe(name, prof, steps=160):            # prof: (r, z) list from axis back to axis
    bm = bmesh.new(); vs = [bm.verts.new((r, 0, z)) for r, z in prof]
    es = [bm.edges.new((vs[i], vs[i+1])) for i in range(len(vs)-1)]
    bmesh.ops.spin(bm, geom=vs+es, axis=(0,0,1), cent=(0,0,0), angle=math.radians(360), steps=steps)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
```
Dense profiles (30 points per wall, arcs for rim and base fillets) beat subsurf: exact thickness, crisp rim. Tumbler: Ø 8.4 cm, 9.2 cm tall, 1.45 cm solid base, 2.5 mm walls.
Crystal: Principled, Transmission 1, Roughness 0, IOR 1.52.

## Liquid in glass
- Liquid profile follows the inner wall **+0.3 mm into the glass** (shared interface reads correctly), small meniscus ring rising 1.2 mm at the wall.
- Ice resting in it: boolean DIFFERENCE (Exact) with a 0.995-scaled hidden copy of the ice.
- Colour = Principled (Transmission 1, IOR 1.36, white base) + **Volume Absorption** into the Volume output. Absorption per channel ≈ (1 − colour) × density × path length. Work backwards from the transmittance you want through a typical path L:
  `colour_c = 1 + ln(T_c) / (density × L)`.
  Whiskey, L ≈ 0.07 m, target T ≈ (0.75, 0.35, 0.05), density 60 → colour (0.93, 0.75, 0.29). Guessing (0.95, 0.42, 0.08) at density 28 rendered pink, and at 140 red.
- A liquid only glows if something bright is behind it: a small area light card behind the glass at liquid height, `visible_camera = visible_glossy = False`, TRACK_TO the camera, low power (≈2 W). If it is too big it reads as a white wall through the glass.

## Ice
Principled Transmission 1, IOR 1.31, Roughness 0.04, Noise (scale 180) → Bump 0.06; Volume Scatter density ≈ 0.6, anisotropy 0.6 (6 was milky).

## Condensation droplets (Geometry Nodes)
On an empty mesh object: Object Info(glass, Relative) → Distribute Points on Faces (density 90 000 /m², Selection = radius > outer wall − ε AND 5 mm < z < liquid line + 4 mm AND Noise(scale 90) > 0.47) → Instance on Points (Ico Sphere r 1 mm, subdiv 3; Rotation = Distribute's Rotation; Scale = (s, s, 0.42 s) with s = rand(0.25..1.15)^2.2) → Realize → Shade Smooth → Set Material (water IOR 1.33). ~190 droplets on a tumbler. In 5.3 the Distribute node has no "Density Factor" socket — gate by the selection instead; look up Random Value Min/Max sockets by name + type.

## Black marble (procedural)
Object coords → Mapping (scale 3, rot 28°) → mix with Noise(scale 2.2, detail 12) colour at 0.55 → Wave (scale 2.8, distortion 5.5, detail 10) → ColorRamp EASE: black (0.010) at 0.955, vein (0.24) at 0.995 → multiply by fine Noise(scale 60) at 0.35. Roughness 0.08–0.22 from the fine noise, Coat 0.4 / 0.03. Bright, wide veins look like spilled paint — keep them thin and dim.

## Product lighting (dark, moody)
| Light | Where | Notes |
|---|---|---|
| Back/rim softbox | behind-right, above (0.35, 0.55, 0.32), 0.5×0.9 m, 55 W, warm | TRACK_TO subject; draws the glass silhouette |
| Strip | left, 6 cm × 70 cm, 14 W, cool | one long specular line on the glass |
| Front fill | 1.2 m area, 6 W | just lifts shadows |
| Backlight card | behind liquid, see above | makes liquid glow |
| Black flags | planes left/right of the subject, camera-invisible | dark edge lines on glass |
World: near-black warm (0.012, 0.01, 0.008). Backdrop plane 3 m behind, albedo 0.012.

## Camera & bokeh
85 mm, f/2.8, 7 blades rotated 12°, focus object = hero. Camera ~0.8 m away at table height + 14 cm, aim slightly left of the subject so it sits on the right third. Bokeh: ~35 ico spheres r 1.2 cm × 0.35–0.9, emission 7, orange→amber by Object Info Random, 2.4–3.1 m behind, `visible_shadow = False`.

## Render
Cycles GPU (Metal), 400 samples, adaptive threshold 0.008, OIDN denoise, bounces 24 (transmission 24, glossy 12, volume 4), caustics on, filter glossy 1.0, clamp indirect 8, AgX Medium High Contrast. 1080p ≈ 2 min on the M4. 16-bit PNG.

## Outdoor grass + HDRI (from the dog animation)
- World: `<Blender>/Contents/Resources/5.3/datafiles/studiolights/world/forest.exr` via Environment Texture; rotate the Mapping Z to hide buildings (300° worked).
- Lawn: GN scatter of a 5-vert blade mesh (5 cm, tapered, slight lean) at 5 200/m² over an 11 × 13 m patch, random rotation ±0.35 rad tilt, scale 0.5–1.6, colour by Object Info Random. Ground under it: dark green, **Specular IOR Level 0** (otherwise a light band shows at the horizon).
- Dog-level camera 50 mm f/2, DOF on an empty that follows the subject.
