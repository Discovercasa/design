# Surveying an existing site from Google captures (2026-12-01)

How to measure an existing building and its surroundings without plans, with numbers you can trust, and turn them into
a site sketch that matches the references. First used on Apartamentos Senhora da Hora (stage 1); tools in
`ferramentas/apartamentos/` (`levantamento.py`, `sitio_blender.py`, `pagina_esboco.py`).

**Privacy (public repo):** the captures, the site's coordinates and the measured data stay in the project's git-ignored
folders (`referencias/`, `dados/`, `modelos/`). Work in a local frame: E = east, N = north, U = up, metres, origin at a
corner of the building. Google imagery is reference only — never textures, never published.

## 1. Scale first: the satellite (Google Maps, satellite layer)
- Open `https://www.google.com/maps/@<lat>,<lon>,<z>z/data=!3m1!1e3` in the browser pane at a 1024 x 576 viewport; the
  screenshot is saved at 800 px wide. Metres per screenshot pixel = `levantamento.escala_satelite(lat, z)`
  (z19: 0.288 m/px, z20: 0.144 m/px at 41°N). Check: Maps rewrites `NNz` as `MMm` = the viewport's height in metres.
- Measure roof outlines by scanning pixel rows/columns (bright roof vs dark gap), not by eye. A roof's size is true;
  its position leans a little away from nadir (tall buildings: ~1-2 m).
- **Do not trust a client's volumetry or a hand-drawn site plan for scale.** The Senhora da Hora volumetry page drew the
  building 37.2 x 18.9 m; the satellite gives 33.6 x 18.3 m (11 % longer along one axis, 3 % across: the aerial it was
  traced on was stretched). An anisotropic correction of the page (0.968 E, 0.90 N) then fitted every neighbour within
  ~3 m — check the fit with an overlay before reusing anything from such a page.
- The Google Earth scale bar and "Camera: NNN m" are not reliable for measuring.

## 1b. Roads and footprints: the road map (Google Maps, basemap=roadmap)
- `https://www.google.com/maps/@?api=1&map_action=map&center=<lat>,<lon>&zoom=19&basemap=roadmap` — the same scale as the
  satellite at the same zoom, so the captures stack (`sitio.json` "mapas", one per 89 m of latitude at z19).
- Roads are a flat blue-grey (sRGB ~169,185,200), building footprints light grey (~232,233,237) on ~247 grey: roads come
  out by colour (`sitio_blender.py`: closing to erase the street names written on them, opening r = 4 px — narrower is
  a footpath), then loops → simplified polygons with holes → triangles draped on the terrain; sidewalks = a 1,4 m ring
  around the roads; lawns from the satellite (light green). The Maps interface rectangles are masked out.
- **Check every building against the map's footprints** (overlay the outlines): on Senhora da Hora it removed two
  buildings that did not exist and moved four; the sketch tool warns when a building stands on a road.
- With the browser pane hidden, the satellite layer may render black (the road map still works): capture the
  satellite while the pane is visible.
- The user's own top-view check (sketch vs Google Earth, problems circled) caught what the side-by-side comparisons
  hid: always include a plain top view of the sketch next to the map.

## 2. Facades: Street View thumbnails, back-projected
- Find a panorama near a point: `https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=<lat>,<lon>&heading=<h>`
  (the URL resolves to `@<lat>,<lon>,...!1s<panoid>!2e`, sometimes after ~30 s). The panorama's position, converted
  to the local frame (1° lat = 111 130 m; 1° lon = 111 320 cos(lat) m), is good to ~2-3 m.
- Zoomed views: `https://streetviewpixels-pa.clients6.google.com/v1/thumbnail?cb_client=maps_sv.tactile&w=1024&h=576&pitch=<p>&panoid=<id>&yaw=<y>&thumbfov=<f>`
  — `pitch` negative looks UP, `thumbfov` is the horizontal field of view (50 = a sharp facade view).
- Every pixel is a ray: `levantamento.sv_no_plano(u, v, yaw, pitch, fov, camera, e0=<facade plane>)` gives (N, U) on the
  facade. Window rows and edges from 2-4 views give the grid to ~0.3 m. Calibrate the camera with known features: the
  building's ends (length from the satellite) fix the distance, a window row fixes the height.
- Watch: at large angles off the perpendicular, a 2° heading error moves a point ~2 m — measure near the perpendicular;
  a feature on another plane (recessed bay, balcony front, ground floor) must be back-projected onto ITS plane (a wrong
  plane shows as an inconsistent floor height — that is how the east ground floor was found to be in the same plane).
- Floors: count rows and measure the pitch (Senhora da Hora: 2.9 m; the volumetry page said 2.85).

## 3. Google Earth 3D views: solve the camera, then compare
- The web URL `@<lat>,<lon>,<A>a,<D>d,<F>y,<H>h,<T>t,0r` is a look-at camera: D = distance along the view ray, H =
  heading, T = tilt from vertical, F = vertical field of view over the **whole** screenshot (the toolbar overlays it).
- Solve the look-at point in the local frame from 6-8 known points (roof corners) with `levantamento.ge_camara`; the
  solved focal must agree with F (f = (height/2)/tan(F/2)) — if it doesn't, a dimension is wrong (that is how the
  stretched volumetry page showed up). Add window rows to fit the floor pitch.
- Render the sketch from the same camera (`sitio_blender.py`: cameras `ge`, `sv`, `orto` in sitio.json) and compare side
  by side and as a 50 % overlay (`sobreposicao_<camera>.jpg`): misplaced volumes jump out.

## 4. The sketch (stage 1 of a big project)
- `sitio.json` holds everything measured: terrain levels, the building (outline, levels, facade grids per facade:
  windows, spandrel panels, balconies, ledges, parapet), apartments, neighbours (outline, floors, material colour,
  roof), roads, parking, green, trees, cameras with their reference captures.
- Trees: read the canopy from the satellite (`--arvores_satelite`: dark-green pixels, crowns 5 m apart, none on a
  building); heights from the Google Earth views (zones of tall trees).
- Automatic checks: no neighbour intersects the building or another neighbour; apartments inside the building; no tree
  inside a building.
- Deliver a self-contained page (3D + the comparisons with a slider) and one comparison sheet; ask the open questions
  (what the references cannot settle) before modelling interiors.

## 5. Next: open data (proposed 2026-12-11, not tested)
Because hand-traced Google captures are not accurate enough (user 2026-12-11: «our accuracy is not perfect»), try open data
that gives heights and positions directly:
- **Portugal's DGT national LiDAR**: surface model (MDS) and terrain model (MDT) at 50 cm, CC-BY 4.0, about 10 cm vertical
  accuracy, 1 km² tiles, downloaded from the DGT data centre. MDS minus MDT gives the height of every building and tree.
- **OpenStreetMap**: footprints, roads, lamp posts and trees where mapped (ODbL, attribution required).
- **Google Photorealistic 3D Tiles** (also what the paid «Concept Studio OSM» plugin imports): reference only. Google's
  Map Tiles API policies forbid exporting, caching or deriving content, so not for published client pages.
- **Pilot site (user 2026-12-11)**: Senhora da Hora, **after the page review** with the user («para já vamos ver a página e
  depois avançamos com melhorar Senhora da Hora»).
- **Tool to evaluate: segment-geospatial («SamGeo»)** (user 2026-12-11 asked whether it can help). MIT licence, Python, uses
  Meta's Segment Anything models (SAM / SAM 2 / SAM 3 / HQ-SAM), text prompts («building», «tree», «road», «swimming
  pool»), outputs vector polygons (GeoJSON / GeoPackage); also a QGIS plugin. Assessment: useful for the **2-D half** of the
  surroundings (footprints, tree crowns, roads, pools, lawns) from an open orthophoto (DGT), with heights from the DGT
  LiDAR; it cannot see lamp posts from above and gives no heights. Costs: heavy install (PyTorch + CUDA, model weights
  ~0.2 to several GB) → **needs the user's OK before installing** (no new dependencies without asking); best in its own
  environment or on the render station (RTX 2060); its built-in map-tile downloader typically pulls Google satellite tiles,
  which we must not use: feed it DGT orthophotos. Status: **proposed, not installed, not tested**.
