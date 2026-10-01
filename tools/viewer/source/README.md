# Viewer source data

`mountainside_relief_256.npy` is a 256 by 256 sampled relief from Poly Haven
[Mountainside](https://polyhaven.com/a/mountainside), licensed [CC0 1.0](https://polyhaven.com/license).
Dario Barresi photographed the source and Rico Cilliers processed it. The
tracked file has SHA-256
`335e04ce1e6739c0234f46927afb20752099c9a6d5252cf8731d6224d02cf3b2`.
`tools/viewer/build_rime_field.py` samples it to create the viewer's authored
Rime field. The generated runtime field has its own row in
`thaw-viewer/assets/LICENSES.md`; this source file lives outside `assets/`.
