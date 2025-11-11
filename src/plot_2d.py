# src/plot_2d.py
import pandas as pd
import matplotlib.pyplot as plt
import os

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "outputs")
os.makedirs(OUT_DIR, exist_ok=True)

def plot(csv_path):
    df = pd.read_csv(csv_path)
    x = df["x"].values
    Mz = df["Mz"].values
    Vz = df["Vz"].values

    # BMD
    fig, ax = plt.subplots(figsize=(10,4))
    ax.plot(x, Mz, '-o', linewidth=2)
    ax.axhline(0, color='k', linewidth=0.7)
    ax.set_xlabel("Longitudinal position x (m)")
    ax.set_ylabel("Mz (units as in dataset)")
    ax.set_title("Bending Moment Diagram (central girder)")
    ax.grid(True, linestyle='--', alpha=0.5)
    fig.tight_layout()
    bmd_path = os.path.join(OUT_DIR, "central_bmd.png")
    fig.savefig(bmd_path, dpi=300)
    print("Saved", bmd_path)

    # SFD
    fig2, ax2 = plt.subplots(figsize=(10,4))
    ax2.plot(x, Vz, '-s', linewidth=2)
    ax2.axhline(0, color='k', linewidth=0.7)
    ax2.set_xlabel("Longitudinal position x (m)")
    ax2.set_ylabel("Vz (units as in dataset)")
    ax2.set_title("Shear Force Diagram (central girder)")
    ax2.grid(True, linestyle='--', alpha=0.5)
    fig2.tight_layout()
    sfd_path = os.path.join(OUT_DIR, "central_sfd.png")
    fig2.savefig(sfd_path, dpi=300)
    print("Saved", sfd_path)
    plt.show()

if __name__ == "__main__":
    import sys
    csvp = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__),"..","outputs","central_girder_extracted.csv")
    plot(csvp)
