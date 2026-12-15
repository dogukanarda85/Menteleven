"""Sakatlık bölgelerini 3D yüzey noktalarına bağlar (eklem gruplarından)."""
import json
import numpy as np

d = json.load(open("./work/body.json"))
V = np.array(d["verts"]); J = {k: np.array(v) for k, v in d["joints"].items()}

# vertex normalleri
F = d["faces"]
N = np.zeros_like(V)
for f in F:
    a, b, c = V[f[0]], V[f[1]], V[f[2]]
    n = np.cross(b - a, c - a)
    for i in f:
        N[i] += n
N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9


def lerp(a, b, t):
    return J[a] + (J[b] - J[a]) * t


def surface(p, side, r=0.45, ywin=None):
    """(x,y) yakınındaki en öndeki (front) / en arkadaki (back) yüzey noktası."""
    dxy = np.linalg.norm(V[:, :2] - p[:2], axis=1)
    cand = np.where(dxy < r)[0]
    if ywin is not None:
        cand = cand[np.abs(V[cand, 1] - p[1]) < ywin]
    if len(cand) == 0:
        cand = np.argsort(dxy)[:30]
    i = cand[np.argmax(V[cand, 2])] if side == "front" else cand[np.argmin(V[cand, 2])]
    return i


def mid(*names):
    return np.mean([J[n] for n in names], axis=0)


# Model: +x = oyuncunun SOLU ("l-" eklemleri), y yukarı, z öne.
Z = {}
for tr, s in (("Sağ", "r"), ("Sol", "l")):
    Z[f"{tr} omuz"] = (J[f"{s}-shoulder"] * np.array([1.12, 1, 1]) + np.array([0, .2, 0]), "front")
    Z[f"{tr} üst kol"] = (lerp(f"{s}-shoulder", f"{s}-elbow", .5), "front")
    Z[f"{tr} dirsek"] = (J[f"{s}-elbow"], "front")
    Z[f"{tr} ön kol / bilek"] = (lerp(f"{s}-elbow", f"{s}-hand", .62), "front")
    Z[f"{tr} kalça / kasık"] = (lerp(f"{s}-upper-leg", f"{s}-knee", .12) * np.array([.8, 1, 1]), "front")
    Z[f"{tr} uyluk / adduktor"] = (lerp(f"{s}-upper-leg", f"{s}-knee", .5), "front")
    Z[f"{tr} diz"] = (J[f"{s}-knee"], "front")
    Z[f"{tr} baldır"] = (lerp(f"{s}-knee", f"{s}-ankle", .38), "front")
    Z[f"{tr} ayak bileği"] = (J[f"{s}-ankle"] + np.array([0, .25, 0]), "front", .2)
    Z[f"{tr} ayak / parmak"] = (J[f"{s}-toe-2-2"], "front", .5)
    Z[f"{tr} hamstring"] = (lerp(f"{s}-upper-leg", f"{s}-knee", .45), "back")
    Z[f"{tr} aşil"] = (J[f"{s}-ankle"] + np.array([0, .7, 0]), "back")
Z["Baş / Yüz"] = (J["head"] + np.array([0, -.1, 0]), "front")
Z["Boyun"] = (J["neck"] + np.array([0, -.45, 0]), "front", .2)
Z["Göğüs / Kaburga"] = (np.array([0, 4.6, 0]), "front", .2, .12)
Z["Karın"] = (np.array([0, 2.7, 0]), "front")
Z["Sırt"] = (np.array([0, 4.6, 0]), "back")
Z["Bel"] = (np.array([0, 2.4, 0]), "back")

out = {}
for k, v in Z.items():
    p, side = v[0], v[1]
    i = surface(p, side, r=v[3] if len(v) > 3 else .45, ywin=v[2] if len(v) > 2 else None)
    out[k] = {"side": side, "p": V[i].round(4).tolist(), "n": N[i].round(4).tolist()}
json.dump(out, open("./work/zones3d.json", "w"), ensure_ascii=False, indent=1)
print(len(out), "bölge")
print("upper-leg", J["l-upper-leg"].round(2))
