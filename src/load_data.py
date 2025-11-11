# src/load_data.py
import xarray as xr
import numpy as np

def inspect_nc(path):
    ds = xr.open_dataset(path)
    print(ds)
    print("\nCoordinates:", ds.coords)
    # If components are supplied as a coordinate (common pattern):
    if "Component" in ds.coords:
        comps = list(ds["Component"].values)
        print("\nComponents (index: name):")
        for i, c in enumerate(comps):
            print(i, c)
    else:
        print("No 'Component' coordinate found. Inspect ds.data_vars keys:", ds.data_vars.keys())
    return ds

if __name__ == "__main__":
    ds = inspect_nc("D:/Tensorflow Working/xarray-pyplot-screening/data/screening_task.nc")
