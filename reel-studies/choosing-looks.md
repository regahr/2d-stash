# Choosing looks: desert, nature, miniature

From studies 15 (desert), 17 (nature) and 18 (miniature). Pick the scene list first, add the general looks, and check the clashes.


## 1. From desert, good for any scene
- Procedural noise: sand, stone, any surface gets its own pattern
- Normal mapping: cracks and small bumps without real shape
- Roughness map: rust dull, chrome shiny
- Ambient occlusion: gaps and corners go darker
- Soft shadows: things sit on the ground
- Subsurface scattering: light through thin things (the flag)
- Emissive + bloom: fire and lamps glow
- Volumetric fog: air you can see (dust)

## 2. From nature, good for any scene
- Procedural textures: rock, moss, snow by code
- Instancing: one tuft copied thousands of times
- Soft shadows, subsurface scattering (flowers), volumetric fog (mist), emissive + bloom (windows)
- Planar reflection: still water as a mirror (any scene with water)

## 3. From miniature, good for any scene
- Procedural noise: every tile its own shade
- Bump mapping: same idea as normal mapping
- Instance scattering: same idea as instancing (moss)
- Roughness variation: oily here, dull there
- Practical lights: lamps and windows really light the scene
- Bloom + colour grade: the last colour touch

## 4. Only desert
- Fresnel rim light: bright edges against a low sun
- Water caustics: light ripples on rocks under shallow water
- Filmic tone mapping: keeps a harsh sun and fire from burning white

## 5. Only nature
- Displacement: real mountain shapes, not bumps
- Alpha-cut foliage: needles and leaves on every branch
- Animated normals: the water surface moves

## 6. Only miniature
- Depth of field (strong): blur front and back, makes it look tiny
- Softbox key light: one soft studio lamp, not the sun
- Water refraction: you see into the water, bent
- Volumetric steam: one puff with depth, not a whole sky

## 7. Where they disagree
- **Big vs tiny.** Strong blur front and back makes anything look like a tabletop model. The valley wants mountains to feel huge. Never in the same shot.
- **Sun vs studio lamp.** Desert and nature light with the sun, hard and far. Miniature lights with a close soft lamp. Mixing them gives two kinds of shadow, so pick one light world.
- **Two last colour touches.** Desert balances colour to look natural. Miniature pushes it (teal shadows, amber lights). One per film.
- **Real shape vs fake bumps.** Displacement changes the outline but is slow to render. Bumps are cheap, but the outline stays smooth. Real shape for big things seen at the edge, bumps for small things up close.
- **Fog plus blur.** Thick dust or mist plus strong blur washes the picture out twice. Use one at a time.

For our hiking game: nature leads, and the tabletop blur only if we decide it's a toy world.
