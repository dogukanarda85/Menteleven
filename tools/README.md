# Hologram görseli üretme (yalnızca yerelde, uygulamanın çalışması için gerekmez)

Yeni bir fotoğrafı "Menteleven Vision" hologram mesh stiline çevirmek için:

```bash
pip install "rembg[cpu]" opencv-python-headless pillow
python -c "from rembg import remove, new_session; from PIL import Image; \
remove(Image.open('foto.jpg').convert('RGB'), session=new_session('u2net_human_seg'), only_mask=True).save('maske.png')"
python tools/make_hologram.py foto.jpg maske.png hologram.jpg 1.3
```

Son parametre mesh yoğunluğudur (1.0 = normal, daha yüksek = daha sık üçgen).
Ardından `foto.jpg` ve `hologram.jpg` dosyalarını `assets/` klasörüne koyup `vision_stage()` ile kullanın.
