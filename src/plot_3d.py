# src/plot_3d.py
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import numpy as np
import importlib.util, os
import pandas as pd

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "outputs")
os.makedirs(OUT_DIR, exist_ok=True)

# import element/node modules
def import_mod(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

elem_mod = import_mod(os.path.join(DATA_DIR, "element.py"), "element_mod")
node_mod = import_mod(os.path.join(DATA_DIR, "node.py"), "node_mod")
members = elem_mod.members
nodes = node_mod.nodes

def plot_3d_moments(csv_path, vertical_exag=0.5):
    df = pd.read_csv(csv_path)
    # We'll plot element centerlines and vertical bars at midpoints
    fig = plt.figure(figsize=(12,8))
    ax = fig.add_subplot(111, projection='3d')

    # plot all elements (frame)
    for e, (ni, nj) in members.items():
        x1, y1, z1 = nodes[ni]
        x2, y2, z2 = nodes[nj]
        ax.plot([x1,x2], [y1,y2], [z1,z2], color='gray', linewidth=1, alpha=0.6)

    # for simplicity, use central girder x/v data to extrude moment
    # but ideally compute per-element average Mz from dataset and map to element midpoints
    for idx, row in df.iterrows():
        xm = float(row['x'])
        # find corresponding nodes (approx) by x coordinate lookup in nodes dict
        # here we'll place vertical bars at (x, y=0) for quick visualization
        y = 0.0
        z = 0.0
        height = float(row['Mz'])*vertical_exag
        ax.plot([xm, xm], [y, y], [z, z+height], linewidth=4)
    ax.set_xlabel("X")
    ax.set_ylabel("Y")
    ax.set_zlabel("Z")
    plt.title("3D - vertical extrusions proportional to Mz (central girder)")
    out = os.path.join(OUT_DIR, "3d_moments_central.png")
    fig.savefig(out, dpi=300)
    print("Saved", out)
    plt.show()

if __name__ == "__main__":
    plot_3d_moments(os.path.join(os.path.dirname(__file__), "..", "outputs", "central_girder_extracted.csv"))
