# BlenderScript

Blender scripts by ConsulenteIdealistas. MIT License.

## gradient_effects.py

Gradient light effects for illustration-style renders: a smooth colour
gradient with alpha fading, no hard edges.

- `radial_disc` — flat circle/ellipse of light (e.g. a cold corner on a floor).
  Ellipse stretch, long-axis rotation and gradient steepness (`power`) adjustable.
- `sphere_glow` — soft glowing sphere with fresnel-faded silhouette.
- `fan_cone` — fan/cone of light from a source toward a target
  (e.g. warm air from an air conditioner). Layer 2–3 cones for depth.

Colour presets: `COLD_STOPS` (deep blue → pale blue), `WARM_STOPS`
(orange → red), `HEAT_STOPS`, `COOL_STOPS`, `DAWN_STOPS`.
Custom stops are `(position, (r, g, b))` lists.

```python
import sys
sys.path.append('/path/to/BlenderScript')
from gradient_effects import radial_disc, fan_cone, COLD_STOPS, WARM_STOPS

radial_disc('cold_corner', (-1.6, 1.34, 0.075), 1.22, COLD_STOPS)
fan_cone('warm_air', (2.25, 1.98, 1.80), (1.45, 0.15, 0.55),
         radius=0.95, depth=2.35, stops=WARM_STOPS)
```

## 家/家具/materials.py

Procedural room/furniture materials (wood grain, fabric, wall, rug, glass,
lamp shade, leaves): `room_palette()` returns the whole diorama palette.
See [家/家具/README.md](家/家具/README.md).

## 大気/影/sun_shadow.py

Sun light placed by azimuth and elevation angles, following the ERFA
approach: `set_sun(azimuth_deg=..., elevation_deg=...)` creates (or
replaces) a SUN light; `energy` and `angle_deg` (apparent size, softens
shadow edges) are adjustable. Shadows fall in both Cycles and Eevee.

## 動物

Animal scripts, organised by the seven taxonomic ranks
(kingdom / phylum / class / order / family / genus / species):
`動物/<界>/<門>/<綱>/<目>/<科>/<属>/<種>/`.

See [動物/README.md](動物/README.md).
