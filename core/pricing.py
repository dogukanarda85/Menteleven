"""Fiyatlandırma modeli (tek kaynak).

Yıllık ödeme = 9 aylık ücret (3 ay bedava, %25 indirim). Yıllık tutarlar yuvarlanmış liste fiyatlarıdır.
Fiyatlar TL'dir ve ilk müşterilerle test edilecek varsayımlardır.
"""

PLANS = [
    # anahtar, aylık TL, yıllık TL (None = teklif), sporcu limiti, koyu kart
    {"key": "team", "monthly": 7490, "yearly": 67400, "athletes": 25, "dark": False},
    {"key": "academy", "monthly": 29900, "yearly": 269000, "athletes": 200, "dark": False},
    {"key": "elite", "monthly": None, "yearly": None, "athletes": None, "dark": True, "brand": True},
    {"key": "federation", "monthly": None, "yearly": None, "athletes": None, "dark": True},
]
TRIAL_DAYS = 14
FREE_MONTHS = 3


def yearly_saving(plan):
    return plan["monthly"] * 12 - plan["yearly"]


def per_month(plan, billing):
    """Ekranda gösterilecek aylık tutar: yıllıkta yıllık / 12."""
    if plan["monthly"] is None:
        return None
    return plan["monthly"] if billing == "monthly" else round(plan["yearly"] / 12)


def per_athlete(plan, billing):
    amount = per_month(plan, billing)
    return None if amount is None else round(amount / plan["athletes"] / 5) * 5


def money(value, lang):
    """₺ biçimi: tr/es/de nokta, en virgül, fr boşluk ayırıcı."""
    sep = {"en": ",", "fr": "\u202f"}.get(lang, ".")
    num = f"{value:,}".replace(",", sep)
    return f"{num} ₺" if lang == "fr" else f"₺{num}"
