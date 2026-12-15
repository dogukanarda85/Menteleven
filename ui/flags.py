"""Dil seçicideki bayraklar (SVG). Emoji bayraklar Windows'ta harf olarak göründüğü için SVG kullanılır."""
import base64
import math


def _star(cx, cy, r_out, r_in, rot=-90):
    pts = []
    for i in range(10):
        r = r_out if i % 2 == 0 else r_in
        a = math.radians(rot + i * 36)
        pts.append(f"{cx + r * math.cos(a):.3f},{cy + r * math.sin(a):.3f}")
    return " ".join(pts)


FLAGS = {
    # Türkiye: ay-yıldız (oranlar resmi çizime yakın)
    "tr": ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 30 20"><rect width="30" height="20" fill="#E30A17"/>'
           '<circle cx="11.25" cy="10" r="5" fill="#fff"/><circle cx="12.5" cy="10" r="4" fill="#E30A17"/>'
           f'<polygon fill="#fff" points="{_star(17.1, 10, 2.5, 1.0, rot=180)}"/></svg>'),
    # Birleşik Krallık
    "en": ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 60 30"><clipPath id="s"><path d="M0,0 v30 h60 v-30 z"/></clipPath>'
           '<clipPath id="t"><path d="M30,15 h30 v15 z v15 h-30 z h-30 v-15 z v-15 h30 z"/></clipPath>'
           '<g clip-path="url(#s)"><path d="M0,0 v30 h60 v-30 z" fill="#012169"/>'
           '<path d="M0,0 L60,30 M60,0 L0,30" stroke="#fff" stroke-width="6"/>'
           '<path d="M0,0 L60,30 M60,0 L0,30" clip-path="url(#t)" stroke="#C8102E" stroke-width="4"/>'
           '<path d="M30,0 v30 M0,15 h60" stroke="#fff" stroke-width="10"/>'
           '<path d="M30,0 v30 M0,15 h60" stroke="#C8102E" stroke-width="6"/></g></svg>'),
    # İspanya (sade, armasız)
    "es": ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 30 20"><rect width="30" height="20" fill="#AA151B"/>'
           '<rect y="5" width="30" height="10" fill="#F1BF00"/></svg>'),
    # Fransa
    "fr": ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 30 20"><rect width="10" height="20" fill="#0055A4"/>'
           '<rect x="10" width="10" height="20" fill="#fff"/><rect x="20" width="10" height="20" fill="#EF4135"/></svg>'),
    # Almanya
    "de": ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 30 20"><rect width="30" height="7" fill="#000"/>'
           '<rect y="6.66" width="30" height="6.68" fill="#DD0000"/><rect y="13.33" width="30" height="6.67" fill="#FFCE00"/></svg>'),
}


def flag_uri(code):
    return "data:image/svg+xml;base64," + base64.b64encode(FLAGS[code].encode()).decode()


def flag_css():
    """Dil seçici butonlarına bayrak ekleyen CSS kuralları."""
    rules = []
    for code in FLAGS:
        sel = ", ".join([
            f'[class*="st-key-lp_{code}_"] button::before',
            f'[class*="st-key-lo_{code}_"] button::before',
            f'[class*="st-key-loactive_{code}_"] button::before',
        ])
        rules.append(f'{sel} {{ background-image: url("{flag_uri(code)}"); }}')
    return "\n".join(rules)
