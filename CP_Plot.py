import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import matplotlib.patches as mpatches
from matplotlib.lines import Line2D
import string
import matplotlib as mpl



mpl.rcParams['xtick.labelsize'] = 14
mpl.rcParams['xtick.major.pad'] = 10



def plot_fbm_estimation_results_no_marks(bar_lengths, error_bars, third_moments, 
                                          f1=None, f2=None, colour1='black', colour2='black', 
                                          xlabel='Av. est. error',          # new x-axis label
                                          label_offset=0.05,  # inches from label-column right edge
                                          dpi=600, 
                                          header_coords=None,
                                          mod_label_coords=None,
                                          layer_headers=None, 
                                          layer_mod_labels=None,
                                          x_spacing=0.3,      # inches gap between columns
                                          custom_xlims=None,
                                          num_xticks=5,
                                          label_font_size=25,
                                          legend_font_size=22,
                                          plot_width=5,       # inches per data subplot
                                          label_width=7.0     # inches for label column
                                         ):
   

    # ——— Defaults (REORDERED to match new row order) ———
    # New row order: 0=old row1 (error_bars), 1=old row2 (third_moments), 2=old row0 (bar_lengths)
    if layer_headers is None:
        layer_headers = [
            ("height",        "measurement",       "errors"),     # was row 1
            ("x-axis",       "displacement",""),              # was row 2
            ("z-scale",      "resolution",  ""),              # was row 0
        ]
    if isinstance(layer_headers, dict):
        layer_headers = [layer_headers.get(i, ("", "", "")) for i in range(3)]
    
    if layer_mod_labels is None:
        layer_mod_labels = [
            [(r"I=0.022 ($\tau = 40$)","", ""), ("I=0.022","", ""), ("I=0.00125","", "")],                  # was row 1
            [(r"$p_{nd}=20\%$", "", ""), (r"$p_{nd}=50\%$", "", ""), (r"$p_{nd}=90\%$", "", "")],  # was row 2
            [("32bit",   "", ""), ("16bit", "", ""), ("8bit",  "", "")],                    # was row 0
        ]
    if isinstance(layer_mod_labels, dict):
        layer_mod_labels = [layer_mod_labels.get(i, [("", "", "")] * 3) for i in range(3)]
    
    L_values       = sorted(bar_lengths.keys())
    groups         = ['H = 0.1, 0.2',
                      'H = 0.3, 0.4, 0.5, 0.6, 0.7',
                      'H = 0.8, 0.9']
    n_mods         = 3
    
    bar_height     = 0.25
    offsets        = [-bar_height, 0, bar_height]
    default_colors = ['skyblue', 'salmon', 'lightgreen']
    exceed_color   = 'lightgrey'

    # — Figure + grid setup —
    nrows       = 3
    n_data      = len(L_values)
    ncols       = 1 + n_data
    fig_h       = 24
    fig_w       = label_width + n_data*(plot_width + x_spacing)
    width_ratios = [label_width] + [plot_width]*n_data

    gs = gridspec.GridSpec(nrows, ncols,
                           width_ratios=width_ratios,
                           wspace=x_spacing/plot_width,
                           hspace=0.3)
    fig = plt.figure(figsize=(fig_w, fig_h), dpi=dpi)

    # — Left label column —
    for row in range(nrows):
        ax_lbl = fig.add_subplot(gs[row, 0])
        ax_lbl.axis('off')
        ax_lbl.set_ylim(-0.5, n_mods - 0.5)

        # header text
        if header_coords is not None:
            hc_x, hc_y = header_coords
        else:
            hc_x, hc_y = label_offset, n_mods - 0.3
        h0, h1, h2 = layer_headers[row]
        ax_lbl.text(hc_x, hc_y, f"{h0}\n{h1}\n{h2}",
                    fontweight='bold', va='top', ha='left',
                    fontsize=label_font_size, fontfamily='monospace')

        # module labels
        if mod_label_coords is not None:
            coords = mod_label_coords
        else:
            coords = [(label_offset, n_mods - 1.4 - i*0.93) for i in range(n_mods)]
        for (mx, my), txt in zip(coords, layer_mod_labels[row]):
            ax_lbl.text(mx, my,
                        f"{txt[0]:>7}    {txt[1]:>10}    {txt[2]:>5}",
                        va='center', ha='left',
                        fontsize=label_font_size, fontfamily='monospace')

    # — Data axes creation —
    data_axes = []
    for row in range(nrows):
        row_axes = []
        for j, L in enumerate(L_values):
            ax = fig.add_subplot(gs[row, j+1])
            row_axes.append(ax)
        data_axes.append(row_axes)

    y_pos = np.arange(n_mods)[::-1]

    def plot_row(ax, mat, pct, L, ridx):
        # x-limits
        if custom_xlims and ridx in custom_xlims and L in custom_xlims[ridx]:
            xmin, xmax = custom_xlims[ridx][L]
        else:
            p = np.percentile(mat, pct)
            xmin, xmax = 0, 1.1 * p
        ax.set_xlim(xmin, xmax)
        if num_xticks > 1:
            ax.set_xticks(np.linspace(xmin, xmax, num_xticks))

        # single solid bars
        for gi, (off, col) in enumerate(zip(offsets, default_colors)):
            for mi, y in enumerate(y_pos):
                v = mat[mi, gi]
                face = exceed_color if v > xmax else col
                lbl = groups[gi] if (mi == 0 and L == L_values[0]) else None
                ax.barh(y + off, v, height=bar_height, color=face, label=lbl)

        ax.set_yticks(y_pos)
        ax.set_yticklabels([])
        ax.set_xlabel(xlabel, fontsize=label_font_size)

    # — Plot each row (REORDERED) —
    # New row 0 = old row 1 (error_bars)
    for ax, L in zip(data_axes[0], L_values):
        plot_row(ax, np.array(error_bars[L]), 80, L, 0)
        ax.set_title(f"L = {L}", fontsize=label_font_size)
        if f1: ax.axvline(f1, linestyle='--', color=colour1)
        if f2: ax.axvline(f2, linestyle='--', color=colour2)

    # New row 1 = old row 2 (third_moments)
    for ax, L in zip(data_axes[1], L_values):
        plot_row(ax, np.array(third_moments[L]), 80, L, 1)
        ax.set_title(f"L = {L}", fontsize=label_font_size)
        if f1: ax.axvline(f1, linestyle='--', color=colour1)
        if f2: ax.axvline(f2, linestyle='--', color=colour2)

    # New row 2 = old row 0 (bar_lengths)
    for ax, L in zip(data_axes[2], L_values):
        plot_row(ax, np.array(bar_lengths[L]), 100, L, 2)
        ax.set_title(f"L = {L}", fontsize=label_font_size)
        if f1: ax.axvline(f1, linestyle='--', color=colour1)
        if f2: ax.axvline(f2, linestyle='--', color=colour2)

    # — Subplot lettering —
    flat_axes = [ax for row in data_axes for ax in row]
    letters   = [f"{ltr})" for ltr in string.ascii_lowercase[:len(flat_axes)]]
    for ax, lbl in zip(flat_axes, letters):
        ax.text(-0.08, 1.02, lbl,
                transform=ax.transAxes,
                fontsize=label_font_size, fontweight='bold',
                va='bottom', ha='left')

    # ————— Legend —————
    blue_handle  = mpatches.Patch(facecolor=default_colors[0], label=groups[0])
    red_handle   = mpatches.Patch(facecolor=default_colors[1], label=groups[1])
    green_handle = mpatches.Patch(facecolor=default_colors[2], label=groups[2])

    exceed_handle = mpatches.Patch(facecolor=exceed_color,
                                   edgecolor='black',
                                   label='Exceeds scale range')

    line_handles = []
    if f1:
        line_handles.append(Line2D([0], [0], color=colour1, linestyle='--',
                                   label='0.025 error bound'))
    if f2:
        line_handles.append(Line2D([0], [0], color=colour2, linestyle='--',
                                   label='0.005 error bound'))

    # Column-major ordering for ncol=2 so the grid looks like:
    # row1: green | blue
    # row2: red   | ...
    all_handles = [
        green_handle,   # col1 row1
        red_handle,     # col1 row2
        blue_handle,    # col2 row1
        exceed_handle,
        *line_handles
    ]

    # center legend under middle data plot
    mid_col = len(L_values) // 2
    ref_ax = data_axes[nrows//2][mid_col]
    bbox = ref_ax.get_position()
    center_x = bbox.x0 + bbox.width/2

    fig.legend(
        all_handles, [h.get_label() for h in all_handles],
        loc='lower center', ncol=2,
        bbox_to_anchor=(center_x, -0.02),
        prop={'size': legend_font_size}
    )

    plt.tight_layout(rect=[0, 0.05, 1, 0.95])
    plt.show()
    
    
# ------------------------------
# YOUR DATA (unchanged)
# ------------------------------
white_noise_bars = {(0, 100, 0): 0.013967188157071292, (0, 100, 1): 0.010161019097825352, (0, 100, 2): 0.01665417336302688, (0, 500, 0): 0.0030160269973997234, (0, 500, 1): 0.0025440631115601353, (0, 500, 2): 0.007557879920005561, (0, 2000, 0): 0.001035387111734315, (0, 2000, 1): 0.0006782236763480665, (0, 2000, 2): 0.0027264905742299117, (1, 100, 0): 0.016633661087040882, (1, 100, 1): 0.013195553678796823, (1, 100, 2): 0.01585304815189381, (1, 500, 0): 0.003136234196678092, (1, 500, 1): 0.0022963862804702417, (1, 500, 2): 0.007556905272696923, (1, 2000, 0): 0.001211716054051279, (1, 2000, 1): 0.0007740264580695655, (1, 2000, 2): 0.0032095964977562064}

bit_bars_lengths = {
    100: [
        [0.011115019632950196, 0.010290331326487878, 0.02011506814198516],
        [0.01455747042287052,  0.010696532082651977, 0.01499794412958877],
        [0.013107929151150777, 0.010364266896256857, 0.016999869336394857],
    ],
    500: [
        [0.0018607655660374672, 0.0010646422041108439, 0.06304375619895752],
        [0.0017906442999967437, 0.001654270146887571,  0.0065296082240929865],
        [0.002355521035172642,  0.0022051044381542484, 0.006531465496886879],
    ],
    2000: [
        [0.0005392224914006066, 0.02667510690051389,   0.0215029677392935],
        [0.0010731633439555882, 0.0008968093229165808, 0.0037197534530791776],
        [0.0008522098688252266, 0.00081775859321781,   0.002083002076364804],
    ],
}

displacement_bars = {
    100: [
        [0.00835276158673609,  0.010196563939175007, 0.01784164910080477],
        [0.012272595564497307, 0.00983782442634501,  0.017166593340235403],
        [0.011789590677722922, 0.010200274580958124, 0.01645864593083135],
    ],
    500: [
        [0.004468413173473101,  0.00392939947615778,   0.007937174273239922],
        [0.0008440481021774748, 0.0023911363570190414, 0.008235414987781464],
        [0.003392969990702391,  0.0023019381253520654, 0.006655087939142157],
    ],
    2000: [
        [0.003741756620970843,   0.0029717423777856355, 0.005937131044829402],
        [0.00045671379175388216, 0.0009069209271347356, 0.003625685905716991],
        [0.00022070362647794162, 0.0009279775323055572, 0.0037270105960773847],
    ],
}

white_noise_bars = {
    100: [
        [0.014363328325857433, 0.00941641424488604, 0.016429460626753323],  # case 0 (bottom)
        [0.02550347817477036, 0.5933774371836089, 0.8847380374160123],  # case 1 (middle)
        [1, 1, 1],  # case 2 (top)
        
    ],
    500: [
        [0.0026920790660494853, 0.0031436682047930042, 0.007089705744364405],  # case 0 (bottom)
        [0.01575673095804425, 0.5822431868978057, 0.8775731113973473],     # case 1 (middle)
        [0.017693920424045384, 0.06135123446753077, 0.10698463561217986],  # case 2 (top)
        
    ],
    2000: [
        [0.0009396553352401388, 0.0006212131034805668, 0.003408848716689672],  # case 0 (bottom)
        [0.013178583516488124, 0.5804242898371983, 0.876268488318031],       # case 1 (middle)
        [0.0065634431933126736, 0.030169533276717897, 0.06836067417610336],  # case 2 (top)
        
        
    ],
}



# error bounds
f1 = 0.025
f2 = 0.005

custom_xlims = {i: {100: (0, 0.07), 500: (0, 0.07), 2000: (0, 0.07)} for i in range(3)}

plot_fbm_estimation_results_no_marks(
    bit_bars_lengths, white_noise_bars, displacement_bars ,
    f1=f1, f2=f2,
    colour1='red', colour2='darkgreen',
    label_offset=-0.3, dpi=500,
    header_coords=(0.6,3),
    mod_label_coords=[(0.6,0),(0.6,1),(0.6,2)],
    x_spacing=1.4,
    custom_xlims=custom_xlims
)
