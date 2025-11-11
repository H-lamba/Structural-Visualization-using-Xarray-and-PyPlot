# src/extract_central.py
import xarray as xr
import numpy as np
import pandas as pd
import importlib.util
import os, sys

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "outputs")
os.makedirs(OUT_DIR, exist_ok=True)

# load element.py and node.py (they must define `members` and `nodes` dictionaries)
def import_mapping(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

elem_mod = import_mapping(os.path.join(DATA_DIR, "element.py"), "element_mod")
node_mod = import_mapping(os.path.join(DATA_DIR, "node.py"), "node_mod")
members = getattr(elem_mod, "members")
nodes = getattr(node_mod, "nodes")

# central girder element list (from task)
central_elems = [15,24,33,42,51,60,69,78,83]

def main(nc_path):
    ds = xr.open_dataset(nc_path)
    # find indices of Mz_i/Mz_j/Vz_i/Vz_j in Component coord
    comps = [str(c).lower() for c in ds["Component"].values]
    print("Components found:", comps)
    # default heuristics - adjust if names differ
    def find_index(key):
        for i, c in enumerate(comps):
            if key in c:
                return i
        return None

    mz_i_idx = find_index("mz_i")
    mz_j_idx = find_index("mz_j")
    vz_i_idx = find_index("vz_i") or find_index("vz") and None  # try vz_i first
    vz_j_idx = find_index("vz_j")

    # fallback: if vy used as vertical shear, check vy
    if vz_i_idx is None and find_index("vy_i") is not None:
        vz_i_idx = find_index("vy_i")
    if vz_j_idx is None and find_index("vy_j") is not None:
        vz_j_idx = find_index("vy_j")

    if mz_i_idx is None or mz_j_idx is None or vz_i_idx is None or vz_j_idx is None:
        raise ValueError("Couldn't locate Mz_i/Mz_j/Vz_i/Vz_j component indices automatically. Inspect dataset and update indices in script.")

    # element coordinate values
    element_coords = ds["Element"].values

    x_positions = []
    Mz_values = []
    Vz_values = []
    rows = []

    for e in central_elems:
        if e not in members:
            raise KeyError(f"Element {e} not in element mapping.")
        ni, nj = members[e]
        xi = nodes[ni][0]; xj = nodes[nj][0]

        # find element index (position in dataset)
        try:
            pos = int(np.where(element_coords == e)[0][0])
        except Exception:
            pos = e - 1  # fallback if elements are 1..N and in order

        Mi = float(ds["forces"].values[pos, mz_i_idx])
        Mj = float(ds["forces"].values[pos, mz_j_idx])
        Vi = float(ds["forces"].values[pos, vz_i_idx])
        Vj = float(ds["forces"].values[pos, vz_j_idx])

        # append start; average if shared with previous
        if len(x_positions) == 0 or abs(x_positions[-1] - xi) > 1e-9:
            x_positions.append(xi)
            Mz_values.append(Mi)
            Vz_values.append(Vi)
            rows.append({"element": e, "node": ni, "x": xi, "Mz": Mi, "Vz": Vi, "which": "i"})
        else:
            prev_idx = len(Mz_values) - 1
            avg_M = 0.5 * (Mz_values[prev_idx] + Mi)
            Mz_values[prev_idx] = avg_M
            Mz_values.append(Mj)  # append end after averaging start
            avg_V = 0.5 * (Vz_values[prev_idx] + Vi)
            Vz_values[prev_idx] = avg_V
            Vz_values.append(Vj)
            rows.append({"element": e, "node": ni, "x": xi, "Mz": avg_M, "Vz": avg_V, "which": "i_avg"})
            rows.append({"element": e, "node": nj, "x": xj, "Mz": Mj, "Vz": Vj, "which": "j"})
            continue

        # append end node
        x_positions.append(xj)
        Mz_values.append(Mj)
        Vz_values.append(Vj)
        rows.append({"element": e, "node": nj, "x": xj, "Mz": Mj, "Vz": Vj, "which": "j"})

    # dedupe consecutive duplicate x if any
    xs = np.array(x_positions)
    keep = [0]
    for i in range(1, xs.size):
        if abs(xs[i] - xs[keep[-1]]) > 1e-9:
            keep.append(i)
    xs = xs[keep]
    Mz = np.array(Mz_values)[keep]
    Vz = np.array(Vz_values)[keep]

    df = pd.DataFrame({"x": xs, "Mz": Mz, "Vz": Vz})
    out_csv = os.path.join(OUT_DIR, "central_girder_extracted.csv")
    df.to_csv(out_csv, index=False)
    print("Saved", out_csv)
    return df

if __name__ == "__main__":
    df = main(os.path.join(DATA_DIR, "screening_task.nc"))
    print(df.head())
