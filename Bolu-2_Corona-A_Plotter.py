import numpy as np
import matplotlib.pyplot as plt


"""
This code is supplementary and is not required for any analysis or data generation
 procedure of the study.
This code can be used to visualize the (detrended) converted surfaces.

"""




def plot_surface_and_profile(
    npz_path: str,
    use_detrended: bool = False,
    row: int | None = None,
    col: int | None = None,
    show_nan_mask: bool = False,
    x_unit: str = "m",
    y_unit: str = "m",
    z_unit: str = "m",
):
    """
    Plot a gridded surface from an .npz file and optionally plot one x-profile (row)
    and/or one y-profile (column).

    Units
    -----
    For Bolu-2 and Corona-A from the Fault Morphology Database, x,y,z are in meters.
    """

    d = np.load(npz_path)

    xg = d["xg"]
    yg = d["yg"]
    Z = d["Z_detrended"] if use_detrended else d["Z_grid"]

    ny, nx = Z.shape
    surface_label = "detrended" if use_detrended else "raw"

    # Validate indices
    if row is not None and not (0 <= row < ny):
        raise ValueError(f"row must be in [0, {ny-1}], got {row}")
    if col is not None and not (0 <= col < nx):
        raise ValueError(f"col must be in [0, {nx-1}], got {col}")

    # Choose layout: surface only, surface+1 profile, or surface+2 profiles
    n_profiles = int(row is not None) + int(col is not None)
    nrows = 1 + n_profiles

    fig = plt.figure(figsize=(10, 4 + 2.8 * n_profiles), constrained_layout=True)
    gs = fig.add_gridspec(nrows=nrows, ncols=1)

    # ---- Surface panel ----
    ax0 = fig.add_subplot(gs[0, 0])

    extent = [xg[0], xg[-1], yg[0], yg[-1]]  # x_min, x_max, y_min, y_max

    if show_nan_mask:
        im = ax0.imshow(
            np.isnan(Z),
            origin="lower",
            extent=extent,
            aspect="auto",
        )
        ax0.set_title(f"{npz_path}: NaN mask ({surface_label})")
        cbar = fig.colorbar(im, ax=ax0)
        cbar.set_label("NaN (1=True)")
    else:
        im = ax0.imshow(
            Z,
            origin="lower",
            extent=extent,
            aspect="auto",
        )
        ax0.set_title(f"{npz_path}: surface ({surface_label})")
        cbar = fig.colorbar(im, ax=ax0)
        cbar.set_label(f"Height [{z_unit}]")

    ax0.set_xlabel(f"x [{x_unit}]")
    ax0.set_ylabel(f"y [{y_unit}]")

    # Draw reference lines if row/col selected
    if row is not None:
        ax0.axhline(yg[row], linewidth=1)
    if col is not None:
        ax0.axvline(xg[col], linewidth=1)

    # ---- Profile panels ----
    panel = 1

    if row is not None:
        axr = fig.add_subplot(gs[panel, 0])
        prof = Z[row, :]
        m = np.isfinite(prof)
        axr.plot(xg[m], prof[m])
        axr.set_title(f"x-profile (row={row}, y={yg[row]:.6g} {y_unit})")
        axr.set_xlabel(f"x [{x_unit}]")
        axr.set_ylabel(f"z [{z_unit}]")
        panel += 1

    if col is not None:
        axc = fig.add_subplot(gs[panel, 0])
        prof = Z[:, col]
        m = np.isfinite(prof)
        axc.plot(yg[m], prof[m])
        axc.set_title(f"y-profile (col={col}, x={xg[col]:.6g} {x_unit})")
        axc.set_xlabel(f"y [{y_unit}]")
        axc.set_ylabel(f"z [{z_unit}]")
        panel += 1

    plt.show()



"""
The Bolu-2 and Corona-A npz files should be in the same folder as the code.
"""
if __name__ == "__main__":
    for k in [10,20,30,40,50,60,70,80,90,100,110,120,130,140,150,160,200,300,400]:
    # Surface only:
        bolu2_row_number = 100 # must lie between 0 and 562 (including 0 and 562)
        bolu2_column_number = 100 # must lie between 0 and 700 (including 0 and 700)
        coronaA_row_number = 150 # must lie between 0 and 387 (including 0 and 387)
        coronaA_row_number = 250 # must lie between 0 and 536 (including 0 and 536)
        plot_surface_and_profile("bolu2_grids.npz", False, k, k)
        plot_surface_and_profile("coronaA_grids.npz", False, k,k)

   