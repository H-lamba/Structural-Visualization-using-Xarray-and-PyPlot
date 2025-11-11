## 🧭 Xarray + PyPlot Screening Task

### 🎯 Objective

This project demonstrates the use of **Xarray** and **Matplotlib (PyPlot)** for structural analysis data visualization.
It completes both tasks from the Osdag screening challenge:

* **Task 1 – 2D SFD & BMD for the Central Longitudinal Girder**
* **Task 2 – 3D Visualization of SFD & BMD for All Girders**

---

## 🗂️ Project Structure

```
xarray-pyplot-screening/
├─ data/
│  ├─ screening_task.nc        ← Provided Xarray dataset (forces, components, etc.)
│  ├─ element.py               ← Element → (node_i, node_j) mapping
│  └─ node.py                  ← Node → (x, y, z) coordinate mapping
│
├─ src/
│  ├─ load_data.py             ← Inspect dataset & list components
│  ├─ extract_central.py       ← Extracts central girder data (Task 1)
│  ├─ plot_2d.py               ← Plots 2D BMD & SFD (Task 1)
│  └─ plot_3d_all_girders.py   ← 3D visualization for all girders (Task 2)
│
├─ outputs/
│  ├─ central_girder_extracted.csv
│  ├─ central_bmd.png
│  ├─ central_sfd.png
│  ├─ 3D_BMD_isometric.png
│  └─ 3D_BMD_plan.png
│
├─ requirements.txt            ← Python dependencies
└─ README.md                   ← This file
```

---

## ⚙️ Environment Setup

### 🐍 1. Create a virtual environment

```bash
python -m venv .venv
# activate
# Windows
.\.venv\Scripts\Activate.ps1
```

### 📦 2. Install dependencies

```bash
pip install -r requirements.txt
```

`requirements.txt`

```
xarray
numpy
pandas
matplotlib
netcdf4
```

---

## 🚀 How to Run

### ▶ Task 1 – Central Girder (2D SFD & BMD)

1. **Inspect dataset**

   ```bash
   python src/load_data.py
   ```

   → prints dataset structure and component names (`Mz_i`, `Mz_j`, `Vz_i`, `Vz_j`).

2. **Extract central girder data**

   ```bash
   python src/extract_central.py
   ```

   → creates `outputs/central_girder_extracted.csv`

3. **Plot 2D diagrams**

   ```bash
   python src/plot_2d.py
   ```

   → saves
   • `outputs/central_bmd.png`
   • `outputs/central_sfd.png`

---

### ▶ Task 2 – All Girders (3D Visualization)

```bash
python src/plot_3d_all_girders.py
```

Generates:

* `outputs/3D_BMD_isometric.png`
* `outputs/3D_BMD_plan.png`

Each element is plotted using its node coordinates with vertical extrusions proportional to **bending moment (Mz)** magnitude and color-mapped via a two-slope normalization (blue = negative, red = positive).

---

## 📈 Features Implemented

| Feature                         | Description                                                |
| ------------------------------- | ---------------------------------------------------------- |
| ✅ Xarray integration            | Reads structural force data directly from `.nc` dataset    |
| ✅ Automatic component detection | Detects `Mz_i/j` & `Vz_i/j` indices dynamically            |
| ✅ Continuity correction         | Averages shared node values to remove discontinuities      |
| ✅ 2D BMD/SFD                    | Clear, labeled Matplotlib plots with grid & zero baselines |
| ✅ 3D Visualization              | Poly3DCollection extrusions for bending magnitudes         |
| ✅ Color Mapping                 | Two-slope “coolwarm” colormap centered at 0 moment         |
| ✅ Multiple views                | Isometric + Plan view exports                              |
| ✅ Code modularity               | Separate scripts for load / extract / plot stages          |

---

## 📊 Dataset Summary

| Component      | Meaning                                                             |
| -------------- | ------------------------------------------------------------------- |
| `Mz_i`, `Mz_j` | Bending moment about local z axis at element i/j                    |
| `Vz_i`, `Vz_j` | Vertical shear at element i/j (used instead of Vy for this dataset) |
| `Element`      | Element identifier (1 → 85)                                         |
| `forces`       | 2-D array = (Element × Component) → numeric values                  |

---

## 🧠 Engineering Notes

* Central longitudinal girder = elements `[15, 24, 33, 42, 51, 60, 69, 78, 83]`.
* Sign conventions follow dataset orientation (positive = sagging, negative = hogging).
* Shared-node continuity ensured by averaging `Mz_j(prev)` and `Mz_i(next)`.
* Vertical exaggeration (Task 2) adjustable with `VERT_EXAG` parameter in `plot_3d_all_girders.py`.

---

## 🧩 Output Samples

|           2D BMD (SFD)          |           3D BMD Visualization          |
| :-----------------------------: | :-------------------------------------: |
| ![BMD](outputs/central_bmd.png) | ![3D BMD](outputs/3D_BMD_isometric.png) |

---

## 🧾 Submission Details

* Add **`osdag-admin`** as collaborator on your GitHub repository.
* Package `src/`, `data/`, `outputs/`, `README.md`, and `requirements.txt` as
  `submission_<yourname>.zip`.
* Include a short demo video showing:

  * Running `extract_central.py`, `plot_2d.py`, and `plot_3d_all_girders.py`
  * Displaying output plots.

---

## 👤 Author

**Himanshu**
B.Tech Student | Aspiring AI/ML Engineer
📧 *<hlamba24191@gmail.com>*
📅 2025
