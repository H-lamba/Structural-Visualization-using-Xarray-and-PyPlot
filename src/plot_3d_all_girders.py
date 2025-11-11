# src/plot_3d_all_girders.py
import os, importlib.util, numpy as np, xarray as xr
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection, Line3DCollection
import matplotlib.cm as cm
import matplotlib.colors as colors

# CONFIG
DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "outputs")
os.makedirs(OUT_DIR, exist_ok=True)

NC_PATH = os.path.join(DATA_DIR, "screening_task.nc")
ELEMENT_PY = os.path.join(DATA_DIR, "element.py")
NODE_PY = os.path.join(DATA_DIR, "node.py")

# vertical exaggeration: multiply physical values to make extrusions visible (tune as needed)
VERT_EXAG = 0.5

# polygon width offset (half thickness of the vertical wall) - small fraction of element length
WALL_THICKNESS_RATIO = 0.02

def import_module_from_path(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

# load mappings
elem_mod = import_module_from_path(ELEMENT_PY, "elem_mod")
node_mod = import_module_from_path(NODE_PY, "node_mod")
members = getattr(elem_mod, "members")
nodes = getattr(node_mod, "nodes")

# load dataset
ds = xr.open_dataset(NC_PATH)

# find component indices by name heuristics
comp_names = [str(c).lower() for c in ds["Component"].values]
def find_index(keys):
    for k in keys:
        for i, name in enumerate(comp_names):
            if k in name:
                return i
    return None

mz_i_idx = find_index(["mz_i","mz i","mz_i "])
mz_j_idx = find_index(["mz_j","mz j","mz_j "])
# vertical shear may be named vz or vy depending on dataset
vz_i_idx = find_index(["vz_i","vz i","vz_i ","vy_i","vy i"])
vz_j_idx = find_index(["vz_j","vz j","vz_j ","vy_j","vy j"])

if None in (mz_i_idx, mz_j_idx):
    raise RuntimeError("Could not find Mz_i / Mz_j component indices. Inspect the Component list in the netCDF and update script.")

# element coordinate values array (for robust selection)
elem_coords = ds["Element"].values

# loop elements to compute midpoints and representative values
elem_ids = sorted(members.keys())
midpoints = []
M_vals = []
V_vals = []
elem_lines = []  # for frame plotting: each as ((x1,x2),(y1,y2),(z1,z2))

def element_pos_index(eid):
    # find index into ds (position of element coordinate)
    try:
        return int(np.where(elem_coords == eid)[0][0])
    except Exception:
        return eid - 1

for eid in elem_ids:
    ni, nj = members[eid]
    x1,y1,z1 = nodes[ni]
    x2,y2,z2 = nodes[nj]
    xm, ym, zm = 0.5*(x1+x2), 0.5*(y1+y2), 0.5*(z1+z2)
    pos = element_pos_index(eid)
    # get Mz_i/j and Vz_i/j robustly
    M_i = float(ds["forces"].values[pos, mz_i_idx])
    M_j = float(ds["forces"].values[pos, mz_j_idx])
    M_elem = 0.5*(M_i + M_j)
    # shear fallback: if vz indices not found, set zero
    if vz_i_idx is not None and vz_j_idx is not None:
        V_i = float(ds["forces"].values[pos, vz_i_idx])
        V_j = float(ds["forces"].values[pos, vz_j_idx])
        V_elem = 0.5*(V_i + V_j)
    else:
        V_elem = 0.0

    midpoints.append((xm, ym, zm))
    M_vals.append(M_elem)
    V_vals.append(V_elem)
    elem_lines.append(((x1,x2),(y1,y2),(z1,z2)))

M_vals = np.array(M_vals)
V_vals = np.array(V_vals)
abs_M_max = np.nanmax(np.abs(M_vals)) if M_vals.size>0 else 1.0
abs_V_max = np.nanmax(np.abs(V_vals)) if V_vals.size>0 else 1.0

# Build polygon faces along each element to visualize Mz as a vertical "wall"
polys = []
poly_colors = []
for i, eid in enumerate(elem_ids):
    ni, nj = members[eid]
    x1,y1,z1 = nodes[ni]
    x2,y2,z2 = nodes[nj]
    xm, ym, zm = midpoints[i]
    Mval = M_vals[i]

    # element length and local tangent
    tangent = np.array([x2-x1, y2-y1, z2-z1], dtype=float)
    L = np.linalg.norm(tangent)
    if L == 0:
        continue
    t_unit = tangent / L
    # get a local horizontal normal (2D): cross of tangent and vertical axis -> approximate wall normal
    vertical = np.array([0.0,0.0,1.0])
    n = np.cross(t_unit, vertical)
    n2d = n.copy()
    n2d[2] = 0.0
    nlen = np.linalg.norm(n2d)
    if nlen < 1e-8:
        # element is vertical or aligned with z; pick arbitrary normal in XY
        n2d = np.array([-t_unit[1], t_unit[0], 0.0])
        nlen = np.linalg.norm(n2d)
    n_unit = n2d / nlen

    half_w = max(L * WALL_THICKNESS_RATIO, 0.05)  # minimum thickness
    offset = n_unit * half_w

    # vertical height scaled
    h = Mval * VERT_EXAG

    # four corners of the quad (lower and upper along vertical)
    p1 = np.array([x1, y1, z1]) + offset
    p2 = np.array([x2, y2, z2]) + offset
    p3 = np.array([x2, y2, z2]) - offset
    p4 = np.array([x1, y1, z1]) - offset

    # top vertices with height h (note: keeps bottom at original z)
    top1 = p1 + np.array([0,0,h])
    top2 = p2 + np.array([0,0,h])
    top3 = p3 + np.array([0,0,h])
    top4 = p4 + np.array([0,0,h])

    # face as polygon (vertical quad)
    # connect [p1,p2,top2,top1], [p2,p3,top3,top2], ... - but simplest: single quad using average
    # we'll create one vertical quad along the element using [p1,p2,top2,top1]
    quad = [p1.tolist(), p2.tolist(), top2.tolist(), top1.tolist()]
    polys.append(quad)
    poly_colors.append(Mval)

# prepare colormap normalization and use updated colormap API
norm = colors.TwoSlopeNorm(vmin=np.nanmin(M_vals), vcenter=0.0, vmax=np.nanmax(M_vals))
cmap = plt.colormaps.get_cmap("coolwarm")

# 3D Figure setup
fig = plt.figure(figsize=(14,10))
ax = fig.add_subplot(111, projection='3d')

# Plot frame lines (elements)
for line in elem_lines:
    xs, ys, zs = line
    ax.plot(xs, ys, zs, color='gray', linewidth=0.8, alpha=0.6)# prepare colormap normalization and use updated colormap API
norm = colors.TwoSlopeNorm(vmin=np.nanmin(M_vals), vcenter=0.0, vmax=np.nanmax(M_vals))
cmap = plt.colormaps.get_cmap("coolwarm")

# 3D Figure setup
fig = plt.figure(figsize=(14,10))
ax = fig.add_subplot(111, projection='3d')


# Add polys via Poly3DCollection
poly_collection = Poly3DCollection(polys, linewidths=0.1, edgecolors='k', alpha=0.9)
# compute facecolors by mapping poly_colors through cmap using norm
facecolors = [cmap(norm(val)) for val in poly_colors]
poly_collection.set_facecolor(facecolors)
ax.add_collection3d(poly_collection)

# colorbar: build mappable
# colorbar
mappable = cm.ScalarMappable(cmap=cmap, norm=norm)
mappable.set_array(M_vals)
cbar = plt.colorbar(mappable, ax=ax, shrink=0.6, pad=0.1)
cbar.set_label("Bending Moment Mz (dataset units)")

# axis labels and limits
ax.set_xlabel("X")
ax.set_ylabel("Y")
ax.set_zlabel("Z")
ax.auto_scale_xyz(
    [min([n[0] for n in nodes.values()]), max([n[0] for n in nodes.values()])],
    [min([n[1] for n in nodes.values()]), max([n[1] for n in nodes.values()])],
    [min([n[2] for n in nodes.values()]), max([n[2] for n in nodes.values()])]
)

# Save two views
out1 = os.path.join(OUT_DIR, "3D_BMD_isometric.png")
ax.view_init(elev=30, azim=-60)
plt.title("3D Bending Moment Visualization (extruded walls)")
plt.savefig(out1, dpi=300, bbox_inches='tight')

# Plan view
ax.view_init(elev=90, azim=-90)
out2 = os.path.join(OUT_DIR, "3D_BMD_plan.png")
plt.savefig(out2, dpi=300, bbox_inches='tight')

print("Saved:", out1)
print("Saved:", out2)
plt.show()