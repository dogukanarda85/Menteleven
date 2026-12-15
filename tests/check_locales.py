"""Tüm dillerin aynı anahtarlara ve aynı yapıya sahip olduğunu doğrular: python tests/check_locales.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core.locales import LOCALES  # noqa: E402


def shape(value):
    if isinstance(value, (list, tuple)):
        return (type(value).__name__, len(value), tuple(shape(v) for v in value))
    return type(value).__name__


ref = LOCALES["tr"]
errors = []
for code, loc in LOCALES.items():
    for key in ref.keys() - loc.keys():
        errors.append(f"{code}: eksik anahtar {key}")
    for key in loc.keys() - ref.keys():
        errors.append(f"{code}: fazla anahtar {key}")
    for key in ref.keys() & loc.keys():
        if shape(ref[key]) != shape(loc[key]):
            errors.append(f"{code}: yapı farklı {key}")
from core.survey_locales import SURVEY_I18N  # noqa: E402

for code in LOCALES:
    sv = SURVEY_I18N.get(code)
    if not sv:
        errors.append(f"{code}: anket çevirisi yok")
        continue
    if len(sv["categories"]) != 6 or len(sv["options"]) != 5:
        errors.append(f"{code}: anket kategori/seçenek sayısı hatalı")
    if len(sv["questions"]) != 6 or any(len(q) != 10 for q in sv["questions"]):
        errors.append(f"{code}: anket soru sayısı hatalı (6x10 olmalı)")

print("\n".join(errors) or f"Tamam: {len(LOCALES)} dil, {len(ref)} anahtar, anket 6x10 soru")
sys.exit(1 if errors else 0)
