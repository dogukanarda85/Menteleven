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
print("\n".join(errors) or f"Tamam: {len(LOCALES)} dil, {len(ref)} anahtar")
sys.exit(1 if errors else 0)
