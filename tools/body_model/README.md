# 3D vücut modeli (sakatlık haritası)

`assets/body-map-mesh.jpg` (ön/arka görünüm) ve `assets/body-turntable.jpg` (dönen model) bu klasördeki betiklerle üretilir.

**Model:** [MakeHuman](https://github.com/makehumancommunity/makehuman) temel mesh'i ve makro hedefleri
(genç, atletik erkek). MakeHuman varlıkları **CC0 1.0** lisanslıdır; ticari kullanım dahil serbesttir.

## Akış
1. `git clone --depth 1 --filter=blob:none --sparse https://github.com/makehumancommunity/makehuman makehuman-src`
   ve `base.obj` ile `data/targets/macrodetails` klasörünü sparse checkout ile alın.
2. `python mh_load.py` → `work/body.json` (atletik gövde + eklem noktaları)
3. `python zones3d.py` → 30 sakatlık bölgesinin 3D yüzey noktaları
4. Bu klasörü bir HTTP sunucusuyla açın (`npm install three@0.170.0`) ve `python render_views.py` ile ön/arka render alın.
5. `python compose_bodymap.py` → `assets/body-map-mesh.jpg` + bölge yüzdeleri (`ui/components.py` içindeki `ZONE_POSITIONS`)
6. `python turntable.py` → 72 karelik dönen model ve ikon yörüngeleri; kareler `assets/body-turntable.jpg` içinde 12x6 ızgaraya dizilir (`ui/theme.css` içindeki `tt-z*` keyframes)
