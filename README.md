# Bayram Ziyaret Optimizer (TSP)

Adresleri koordinata çevirip (geocoding), noktalar arası mesafeleri hesaplayarak yaklaşık en kısa rotayı (TSP) bulur ve sonucu `route.html` olarak haritada gösterir.

## Kurulum

```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
```

## Çalıştırma

```bash
python main.py
```

- Adresleri tek tek gir (boş Enter ile bitir).
- Çıktı: terminalde rota + klasörde `route.html`.

