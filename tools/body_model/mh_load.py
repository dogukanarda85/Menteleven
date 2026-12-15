"""MakeHuman base.obj -> gövde mesh'i (JSON) + eklem merkezleri."""
import json
import numpy as np

path = "./makehuman-src/makehuman/data/3dobjs/base.obj"
V = []
groups = {}
cur = None
for line in open(path):
    if line.startswith("v "):
        V.append([float(x) for x in line.split()[1:4]])
    elif line.startswith("g "):
        cur = line.split()[1]
        groups.setdefault(cur, [])
    elif line.startswith("f "):
        idx = [int(t.split("/")[0]) - 1 for t in line.split()[1:]]
        groups[cur].append(idx)
V = np.array(V)

# Atletik genç erkek: MakeHuman makro hedefleri (ırk ortalaması + kas oranı yüksek)
T = "./makehuman-src/makehuman/data/targets/macrodetails/"
def apply(name, w):
    for line in open(T + name):
        if line.strip() and not line.startswith("#"):
            i, dx, dy, dz = line.split()
            V[int(i)] += w * np.array([float(dx), float(dy), float(dz)])
for race in ("african", "asian", "caucasian"):
    apply(f"{race}-male-young.target", 1 / 3)
apply("universal-male-young-averagemuscle-averageweight.target", 0.35)
apply("universal-male-young-maxmuscle-averageweight.target", 0.65)
body = groups["body"]
used = sorted({i for f in body for i in f})
remap = {o: n for n, o in enumerate(used)}
verts = V[used]
faces = [[remap[i] for i in f] for f in body]
joints = {}
for g, fs in groups.items():
    if g.startswith("joint-"):
        ids = sorted({i for f in fs for i in f})
        joints[g[6:]] = V[ids].mean(0).tolist()
print("body verts", len(verts), "faces", len(faces), "quads", sum(len(f) == 4 for f in faces))
print("bbox min", verts.min(0).round(2), "max", verts.max(0).round(2))
for k in ["head", "neck", "l-clavicle", "r-clavicle", "l-shoulder", "r-shoulder", "l-elbow", "r-elbow", "l-hand", "r-hand",
          "l-upperleg", "r-upperleg", "l-knee", "r-knee", "l-ankle", "r-ankle", "pelvis", "spine-1", "spine-3", "l-toe-1-1"]:
    if k in joints:
        print(k, np.round(joints[k], 2))
json.dump({"verts": verts.round(4).tolist(), "faces": faces, "joints": joints}, open("./work/body.json", "w"))
