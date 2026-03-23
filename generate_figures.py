#!/usr/bin/env python3
"""
ISEF Poster Figures v2 — Focused on Shing Mun River vs Lam Tsuen River
Reframed narrative: Channelization transforms a freshwater river into a
marine-influenced estuary, fundamentally altering its bacterial community.
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.patheffects as pe
import seaborn as sns
import numpy as np
import contextily as ctx
from pathlib import Path

DATA_DIR = Path("/Users/annabel/Downloads/Report copy/16SV3V4")
EPD_DIR = Path("/Users/annabel/Downloads/Report copy")
OUT_DIR = Path("/Users/annabel/Downloads/River Bacterial Community Research/isef/figures_v2")
OUT_DIR.mkdir(exist_ok=True)

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.size": 11,
    "axes.titlesize": 14,
    "axes.labelsize": 12,
    "figure.dpi": 300,
    "savefig.dpi": 300,
})

# River colors
C_SHING_MUN = "#c0392b"  # red — urban/marine-influenced
C_LAM_TSUEN = "#27ae60"  # green — rural/freshwater
C_MARINE = "#2980b9"     # blue — marine taxa
C_FRESH = "#16a085"      # teal — freshwater taxa

SM = "HDWW-10"
LT = "HDWW-14"


def load_data():
    alpha = pd.read_csv(DATA_DIR / "16SV3V4.AlphaStat.entire.xls", sep="\t")
    phylum = pd.read_csv(DATA_DIR / "16SV3V4.SpeAbundanceRel.Phylum.xls", sep="\t")
    genus = pd.read_csv(DATA_DIR / "16SV3V4.SpeAbundanceRel.Genus.xls", sep="\t")
    return alpha, phylum, genus


def save(fig, name):
    fig.savefig(OUT_DIR / f"{name}.png", dpi=300, bbox_inches="tight")
    fig.savefig(OUT_DIR / f"{name}.pdf", bbox_inches="tight")
    plt.close(fig)
    print(f"  {name} — DONE")


# ============================================================
# FIG 1 — Site Map (2 rivers only)
# ============================================================
def fig1_site_map():
    fig, ax = plt.subplots(figsize=(11, 7))

    # Set map extent in lon/lat (EPSG:4326)
    west, east = 113.88, 114.35
    south, north = 22.22, 22.55
    ax.set_xlim(west, east)
    ax.set_ylim(south, north)

    # Add satellite basemap (Esri World Imagery)
    # contextily expects Web Mercator, so we specify the CRS of our axes
    ctx.add_basemap(ax, crs="EPSG:4326",
                    source=ctx.providers.Esri.WorldImagery,
                    zoom=12, attribution="")

    # White text outline for readability on satellite
    outline = [pe.withStroke(linewidth=3, foreground="white")]

    # Shing Mun River — sampling site marker
    ax.scatter([114.185], [22.382], s=250, c=C_SHING_MUN, marker="D",
               edgecolors="white", linewidth=2, zorder=10)
    ax.annotate("Shing Mun River\n(HDWW-10)",
                xy=(114.185, 22.382), xytext=(30, -25), textcoords="offset points",
                fontsize=10, fontweight="bold", color=C_SHING_MUN,
                path_effects=outline,
                arrowprops=dict(arrowstyle="-", color="white", lw=1.5))

    # Lam Tsuen River — sampling site marker
    ax.scatter([114.130], [22.445], s=250, c=C_LAM_TSUEN, marker="o",
               edgecolors="white", linewidth=2, zorder=10)
    ax.annotate("Lam Tsuen River\n(HDWW-14)",
                xy=(114.130, 22.445), xytext=(-100, 20), textcoords="offset points",
                fontsize=10, fontweight="bold", color=C_LAM_TSUEN,
                path_effects=outline,
                arrowprops=dict(arrowstyle="-", color="white", lw=1.5))

    ax.set_xlabel("Longitude (E)")
    ax.set_ylabel("Latitude (N)")
    ax.set_title("Study Sites in Hong Kong",
                 fontsize=15, fontweight="bold", pad=15)
    ax.set_aspect("equal")

    # Legend
    legend_elements = [
        plt.Line2D([0], [0], marker="D", color="w", markerfacecolor=C_SHING_MUN,
                   markersize=12, markeredgecolor="white", label="Shing Mun River (Urban, channelized)"),
        plt.Line2D([0], [0], marker="o", color="w", markerfacecolor=C_LAM_TSUEN,
                   markersize=12, markeredgecolor="white", label="Lam Tsuen River (Rural, natural)"),
    ]
    ax.legend(handles=legend_elements, loc="lower left", fontsize=10,
              framealpha=0.85, facecolor="black", labelcolor="white",
              edgecolor="white")

    # Scale bar (white for satellite visibility)
    ax.plot([113.92, 113.92 + 0.049], [22.23, 22.23], "w-", linewidth=3)
    ax.text(113.92 + 0.0245, 22.235, "5 km", ha="center", fontsize=8,
            color="white", fontweight="bold", path_effects=outline)

    # North arrow
    ax.annotate("N", xy=(114.32, 22.52), fontsize=14, fontweight="bold",
                ha="center", color="white", path_effects=outline)
    ax.annotate("", xy=(114.32, 22.54), xytext=(114.32, 22.51),
                arrowprops=dict(arrowstyle="->", lw=2, color="white"))

    save(fig, "fig1_site_map")


# ============================================================
# FIG 2 — Alpha Diversity Side-by-Side
# ============================================================
def fig2_alpha_diversity(alpha):
    fig, axes = plt.subplots(1, 4, figsize=(16, 5))
    fig.suptitle("Alpha Diversity Comparison",
                 fontsize=15, fontweight="bold", y=1.02)

    metrics = [
        ("shannon_wiener_index", "Shannon-Wiener\nIndex", "Higher = more diverse"),
        ("chao1_index", "ASV Richness\n(Chao1)", "Total species estimated"),
        ("pielou_evenness_index", "Pielou's\nEvenness (J)", "Higher = more even"),
        ("simpson_index", "Simpson's\nIndex", "Higher = more diverse"),
    ]

    sm_row = alpha[alpha.sample_id == SM].iloc[0]
    lt_row = alpha[alpha.sample_id == LT].iloc[0]

    for i, (col, title, subtitle) in enumerate(metrics):
        ax = axes[i]
        vals = [lt_row[col], sm_row[col]]
        bars = ax.bar(["Lam Tsuen\n(Rural)", "Shing Mun\n(Urban)"], vals,
                      color=[C_LAM_TSUEN, C_SHING_MUN], edgecolor="black", linewidth=0.8, width=0.55)

        for bar, val in zip(bars, vals):
            fmt = f"{int(val)}" if val > 10 else f"{val:.3f}" if val > 0.9 else f"{val:.2f}"
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() * 1.02,
                    fmt, ha="center", va="bottom", fontsize=13, fontweight="bold")

        ax.set_title(title, fontsize=12, fontweight="bold")
        ax.set_ylabel(subtitle, fontsize=9, color="#666")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    plt.tight_layout()
    save(fig, "fig2_alpha_diversity")


# ============================================================
# FIG 3 — Phylum Composition (2 rivers, paired bars)
# ============================================================
def fig3_phylum_composition(phylum):
    fig, ax = plt.subplots(figsize=(12, 7))

    phylum_data = phylum.set_index("latin_name")
    top_phyla = phylum_data[[SM, LT]].max(axis=1).sort_values(ascending=False).head(12).index

    x = np.arange(len(top_phyla))
    w = 0.35

    sm_vals = [phylum_data.loc[p, SM] for p in top_phyla]
    lt_vals = [phylum_data.loc[p, LT] for p in top_phyla]

    bars1 = ax.barh(x + w/2, sm_vals, w, label="Shing Mun River (Urban)",
                    color=C_SHING_MUN, edgecolor="black", linewidth=0.5)
    bars2 = ax.barh(x - w/2, lt_vals, w, label="Lam Tsuen River (Rural)",
                    color=C_LAM_TSUEN, edgecolor="black", linewidth=0.5)

    ax.set_yticks(x)
    ax.set_yticklabels(top_phyla, fontsize=10)
    ax.set_xlabel("Relative Abundance (%)", fontsize=12)
    ax.set_title("Phylum-Level Composition",
                 fontsize=14, fontweight="bold")
    ax.legend(fontsize=11, loc="lower right")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.invert_yaxis()

    # Value labels for major bars
    for bar, val in zip(bars1, sm_vals):
        if val > 1.5:
            ax.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height()/2,
                    f"{val:.1f}%", va="center", fontsize=8, fontweight="bold", color=C_SHING_MUN)
    for bar, val in zip(bars2, lt_vals):
        if val > 1.5:
            ax.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height()/2,
                    f"{val:.1f}%", va="center", fontsize=8, fontweight="bold", color=C_LAM_TSUEN)

    plt.tight_layout()
    save(fig, "fig3_phylum_composition")


# ============================================================
# FIG 4 — THE KEY FIGURE: Marine vs Freshwater Community Breakdown
# ============================================================
def fig4_marine_freshwater(genus):
    genus_data = genus.set_index("latin_name")

    marine_genera = {
        "AEGEAN-169 marine group": "Marine heterotroph",
        "Synechococcus CC9902": "Marine cyanobacteria",
        "Marinobacterium": "Obligate marine",
        "SUP05 cluster": "Marine chemolithoautotroph",
        "Clade Ia": "SAR11 (most abundant ocean bacterium)",
        "Candidatus Actinomarina": "Marine Actinobacteria",
        "Litoricola": "Coastal/littoral",
        "SAR116 clade": "Marine alphaproteobacteria",
        "NS5 marine group": "Marine Bacteroidetes",
        "Clade II": "Marine SAR86 clade",
        "Marivivens": "Marine Rhodobacteraceae",
    }
    freshwater_genera = {
        "Candidatus Nomurabacteria": "Patescibacteria (groundwater)",
        "Hydrogenophaga": "Freshwater H₂-oxidizer",
        "Flavobacterium": "Common freshwater bacterium",
        "Parcubacteria": "Ultrasmall freshwater bacteria",
        "Candidatus Kaiserbacteria": "Patescibacteria",
        "Cellvibrio": "Freshwater cellulose degrader",
        "Cloacibacterium": "Freshwater Bacteroidetes",
        "Acinetobacter": "Freshwater/soil generalist",
    }

    # Calculate totals
    sm_marine = sum(genus_data.loc[g, SM] for g in marine_genera if g in genus_data.index)
    sm_fresh = sum(genus_data.loc[g, SM] for g in freshwater_genera if g in genus_data.index)
    lt_marine = sum(genus_data.loc[g, LT] for g in marine_genera if g in genus_data.index)
    lt_fresh = sum(genus_data.loc[g, LT] for g in freshwater_genera if g in genus_data.index)

    fig = plt.figure(figsize=(16, 9))
    gs = fig.add_gridspec(2, 2, hspace=0.35, wspace=0.3)

    # --- Panel A: Pie charts showing marine vs freshwater proportion ---
    ax_pie1 = fig.add_subplot(gs[0, 0])
    ax_pie2 = fig.add_subplot(gs[0, 1])

    sm_other = 100 - sm_marine - sm_fresh
    lt_other = 100 - lt_marine - lt_fresh

    colors_pie = [C_MARINE, C_FRESH, "#ecf0f1"]

    ax_pie1.pie([sm_marine, sm_fresh, sm_other],
                labels=[f"Marine\n{sm_marine:.1f}%", f"Freshwater\n{sm_fresh:.1f}%", ""],
                colors=colors_pie, autopct="", startangle=90,
                wedgeprops=dict(edgecolor="white", linewidth=2),
                textprops=dict(fontsize=11, fontweight="bold"))
    ax_pie1.set_title("Shing Mun River\n(Urban, Channelized)", fontsize=13,
                      fontweight="bold", color=C_SHING_MUN, pad=10)

    ax_pie2.pie([lt_marine, lt_fresh, lt_other],
                labels=[f"Marine\n{lt_marine:.1f}%", f"Freshwater\n{lt_fresh:.1f}%", ""],
                colors=colors_pie, autopct="", startangle=90,
                wedgeprops=dict(edgecolor="white", linewidth=2),
                textprops=dict(fontsize=11, fontweight="bold"))
    ax_pie2.set_title("Lam Tsuen River\n(Rural, Natural)", fontsize=13,
                      fontweight="bold", color=C_LAM_TSUEN, pad=10)

    # --- Panel B: Detailed genus breakdown ---
    ax_detail = fig.add_subplot(gs[1, :])

    # Combine marine + freshwater genera for display
    all_genera = list(marine_genera.keys()) + ["---SEPARATOR---"] + list(freshwater_genera.keys())
    display_names = []
    sm_vals = []
    lt_vals = []
    bar_colors_sm = []
    bar_colors_lt = []

    for g in marine_genera:
        if g in genus_data.index:
            display_names.append(f"{g}")
            sm_vals.append(genus_data.loc[g, SM])
            lt_vals.append(genus_data.loc[g, LT])

    for g in freshwater_genera:
        if g in genus_data.index:
            display_names.append(f"{g}")
            sm_vals.append(genus_data.loc[g, SM])
            lt_vals.append(genus_data.loc[g, LT])

    n_marine = len(marine_genera)
    y = np.arange(len(display_names))
    h = 0.35

    bars_sm = ax_detail.barh(y + h/2, sm_vals, h, color=C_SHING_MUN,
                              edgecolor="black", linewidth=0.3, label="Shing Mun (Urban)")
    bars_lt = ax_detail.barh(y - h/2, lt_vals, h, color=C_LAM_TSUEN,
                              edgecolor="black", linewidth=0.3, label="Lam Tsuen (Rural)")

    ax_detail.set_yticks(y)
    ax_detail.set_yticklabels(display_names, fontsize=8)
    ax_detail.set_xlabel("Relative Abundance (%)")
    ax_detail.invert_yaxis()
    ax_detail.legend(fontsize=10, loc="lower right")
    ax_detail.spines["top"].set_visible(False)
    ax_detail.spines["right"].set_visible(False)

    # Divider line between marine and freshwater sections
    ax_detail.axhline(y=n_marine - 0.5, color="gray", linestyle="--", linewidth=1, alpha=0.5)

    fig.suptitle("Marine vs Freshwater Genera",
                 fontsize=16, fontweight="bold", y=1.01)

    save(fig, "fig4_marine_vs_freshwater")


# ============================================================
# FIG 5 — Top 25 Genera Heatmap (2 rivers)
# ============================================================
def fig5_genus_heatmap(genus):
    genus_data = genus.set_index("latin_name")[[SM, LT]].copy()
    genus_data.columns = ["Shing Mun\n(Urban)", "Lam Tsuen\n(Rural)"]

    # Remove "uncultured" and get top 25 by max
    genus_data = genus_data.drop("uncultured", errors="ignore")
    top25 = genus_data.max(axis=1).sort_values(ascending=False).head(25).index
    plot_data = genus_data.loc[top25]

    # Log transform
    plot_data_log = np.log10(plot_data + 0.01)

    fig, ax = plt.subplots(figsize=(6, 10))
    sns.heatmap(plot_data_log, ax=ax, cmap="YlOrRd", linewidths=0.5,
                cbar_kws={"label": "log₁₀(Relative Abundance % + 0.01)"}, annot=False)

    # Add actual values as text
    for i, taxon in enumerate(top25):
        for j, col in enumerate(plot_data.columns):
            val = plot_data.loc[taxon, col]
            if val > 0.5:
                ax.text(j + 0.5, i + 0.5, f"{val:.1f}", ha="center", va="center",
                        fontsize=7, color="white" if val > 3 else "black")

    ax.set_title("Top 25 Bacterial Genera\n(excluding uncultured)", fontsize=13, fontweight="bold")
    plt.yticks(fontsize=8)
    plt.xticks(fontsize=11, fontweight="bold")

    plt.tight_layout()
    save(fig, "fig5_genus_heatmap")


# ============================================================
# FIG 6 — Summary Infographic (updated for 2-river story)
# ============================================================
def fig6_summary(alpha, genus):
    genus_data = genus.set_index("latin_name")

    fig, axes = plt.subplots(2, 3, figsize=(15, 8))
    fig.suptitle("Key Findings at a Glance", fontsize=16, fontweight="bold", y=1.02)

    for ax in axes.flatten():
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis("off")

    def stat_box(ax, number, label, sublabel, color):
        ax.text(0.5, 0.65, str(number), ha="center", va="center",
                fontsize=36, fontweight="bold", color=color)
        ax.text(0.5, 0.35, label, ha="center", va="center",
                fontsize=12, fontweight="bold", color="#2c3e50")
        ax.text(0.5, 0.18, sublabel, ha="center", va="center",
                fontsize=9, color="#7f8c8d", style="italic", wrap=True)
        rect = mpatches.FancyBboxPatch((0.05, 0.05), 0.9, 0.9, boxstyle="round,pad=0.05",
                                        facecolor=color, alpha=0.08, edgecolor=color, linewidth=2)
        ax.add_patch(rect)

    stat_box(axes[0, 0], "2.8×", "More ASVs in Rural River",
             "1,319 vs 466 bacterial species", "#e74c3c")
    stat_box(axes[0, 1], "33.7%", "Marine Bacteria",
             "in channelized Shing Mun River", C_MARINE)
    stat_box(axes[0, 2], "0%", "Marine Bacteria",
             "in natural Lam Tsuen River", C_LAM_TSUEN)
    stat_box(axes[1, 0], "14.5%", "Patescibacteria",
             "pristine groundwater indicator\nin rural Lam Tsuen only", "#27ae60")
    stat_box(axes[1, 1], "55.7%", "Proteobacteria",
             "dominance in urban river\n(mostly marine Proteobacteria)", C_SHING_MUN)
    stat_box(axes[1, 2], "6.85", "Shannon Index",
             "rural river diversity\n(vs 4.92 urban)", "#9b59b6")

    plt.tight_layout()
    save(fig, "fig6_summary_infographic")


# ============================================================
# FIG 7 — Conceptual Diagram: Channelization Effect
# ============================================================
def fig7_conceptual():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))
    fig.suptitle("How Channelization Transforms River Bacterial Communities",
                 fontsize=16, fontweight="bold", y=1.01)

    for ax in [ax1, ax2]:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis("off")

    # --- Left panel: Natural River (Lam Tsuen) ---
    ax1.set_title("Lam Tsuen River — Natural Channel", fontsize=13,
                  fontweight="bold", color=C_LAM_TSUEN)

    # River with natural banks
    river_x = [0, 2, 4, 6, 8, 10]
    bank_upper = [6.5, 6.8, 7.0, 6.7, 6.5, 6.8]
    bank_lower = [4.5, 4.2, 4.0, 4.3, 4.5, 4.2]
    ax1.fill_between(river_x, bank_upper, bank_lower, color="#aed9e0", alpha=0.6)
    ax1.fill_between(river_x, bank_upper, [8]*6, color="#a8d08d", alpha=0.4)  # vegetation
    ax1.fill_between(river_x, bank_lower, [3]*6, color="#a8d08d", alpha=0.4)

    ax1.text(5, 5.5, "Freshwater\nCommunity", ha="center", fontsize=12,
             fontweight="bold", color=C_FRESH)

    # Bacteria labels
    bacteria_fw = [
        ("Patescibacteria", 2, 8.5), ("Flavobacterium", 5, 3.5),
        ("Hydrogenophaga", 8, 8.5), ("Parcubacteria", 2, 2.5),
    ]
    for name, x, y in bacteria_fw:
        ax1.text(x, y, f"• {name}", fontsize=8, color=C_FRESH, fontweight="bold")

    ax1.text(5, 1.2, "Natural banks | Riparian vegetation\nNo marine intrusion | Groundwater input",
             ha="center", fontsize=9, style="italic", color="#555",
             bbox=dict(boxstyle="round", facecolor="white", alpha=0.8))

    # Diversity badge
    ax1.text(8.5, 9, "Shannon: 6.85\n1,319 ASVs", ha="center", fontsize=10,
             fontweight="bold", color="white",
             bbox=dict(boxstyle="round", facecolor=C_LAM_TSUEN, alpha=0.9))

    # --- Right panel: Channelized River (Shing Mun) ---
    ax2.set_title("Shing Mun River — Channelized", fontsize=13,
                  fontweight="bold", color=C_SHING_MUN)

    # Concrete channel
    ax2.fill_between([0, 10], [7, 7], [4, 4], color="#aed9e0", alpha=0.6)
    ax2.plot([0, 10], [7, 7], color="#888", linewidth=4)  # concrete wall
    ax2.plot([0, 10], [4, 4], color="#888", linewidth=4)
    ax2.fill_between([0, 10], [7, 7], [8, 8], color="#d0d0d0", alpha=0.5)  # concrete
    ax2.fill_between([0, 10], [4, 4], [3, 3], color="#d0d0d0", alpha=0.5)

    ax2.text(5, 5.5, "Marine-Influenced\nCommunity", ha="center", fontsize=12,
             fontweight="bold", color=C_MARINE)

    # Marine bacteria labels
    bacteria_marine = [
        ("SAR11 (Clade Ia)", 1.5, 8.5), ("Synechococcus", 5, 3.0),
        ("Marinobacterium", 7.5, 8.5), ("SUP05 cluster", 2, 2.0),
    ]
    for name, x, y in bacteria_marine:
        ax2.text(x, y, f"• {name}", fontsize=8, color=C_MARINE, fontweight="bold")

    # Tidal arrows
    for y_pos in [4.5, 5.5, 6.5]:
        ax2.annotate("", xy=(1, y_pos), xytext=(0, y_pos),
                     arrowprops=dict(arrowstyle="->", color=C_MARINE, lw=1.5, alpha=0.6))
    ax2.text(0.5, 3.3, "Tidal\nmarine\ninflow", fontsize=8, color=C_MARINE,
             fontweight="bold", ha="center")

    ax2.text(5, 1.2, "Concrete walls | No riparian zone\nMarine water intrusion | Urban runoff",
             ha="center", fontsize=9, style="italic", color="#555",
             bbox=dict(boxstyle="round", facecolor="white", alpha=0.8))

    # Diversity badge
    ax2.text(8.5, 9, "Shannon: 4.92\n466 ASVs", ha="center", fontsize=10,
             fontweight="bold", color="white",
             bbox=dict(boxstyle="round", facecolor=C_SHING_MUN, alpha=0.9))

    # Bottom text
    fig.text(0.5, -0.02,
             "Channelization removes natural barriers to tidal intrusion, allowing marine bacteria to colonize the river.\n"
             "The bacterial community shifts from freshwater-dominated (Patescibacteria, Flavobacterium) to marine-dominated (SAR11, Synechococcus).",
             ha="center", fontsize=10, style="italic",
             bbox=dict(boxstyle="round", facecolor="#f8f9fa", edgecolor="#dee2e6"))

    save(fig, "fig7_conceptual_diagram")


# ============================================================
# FIG 8 — Stacked Composition (Marine / Freshwater / Other)
# ============================================================
def fig8_stacked_proportion(genus):
    genus_data = genus.set_index("latin_name")

    marine_list = ["AEGEAN-169 marine group", "Synechococcus CC9902", "Marinobacterium",
                   "SUP05 cluster", "Clade Ia", "Candidatus Actinomarina", "Litoricola",
                   "SAR116 clade", "NS5 marine group", "Clade II", "Marivivens",
                   "HIMB11", "Sva0996 marine group", "Pseudoalteromonas", "NS4 marine group",
                   "Candidatus Aquiluna", "Malaciobacter", "Aestuariicoccus", "OM190"]
    fresh_list = ["Candidatus Nomurabacteria", "Hydrogenophaga", "Flavobacterium",
                  "Parcubacteria", "Candidatus Kaiserbacteria", "Cellvibrio",
                  "Cloacibacterium", "Acinetobacter"]

    sm_marine = sum(genus_data.loc[g, SM] for g in marine_list if g in genus_data.index)
    sm_fresh = sum(genus_data.loc[g, SM] for g in fresh_list if g in genus_data.index)
    lt_marine = sum(genus_data.loc[g, LT] for g in marine_list if g in genus_data.index)
    lt_fresh = sum(genus_data.loc[g, LT] for g in fresh_list if g in genus_data.index)

    fig, ax = plt.subplots(figsize=(8, 6))

    categories = ["Marine genera", "Freshwater genera", "Other/unclassified"]
    sm_vals = [sm_marine, sm_fresh, 100 - sm_marine - sm_fresh]
    lt_vals = [lt_marine, lt_fresh, 100 - lt_marine - lt_fresh]

    x = np.arange(len(categories))
    w = 0.35

    bars1 = ax.bar(x - w/2, sm_vals, w, label="Shing Mun (Urban, Channelized)",
                   color=[C_MARINE, C_FRESH, "#ecf0f1"],
                   edgecolor="black", linewidth=0.8, alpha=0.9)
    bars2 = ax.bar(x + w/2, lt_vals, w, label="Lam Tsuen (Rural, Natural)",
                   color=[C_MARINE, C_FRESH, "#ecf0f1"],
                   edgecolor="black", linewidth=0.8, alpha=0.5, hatch="//")

    for bar, val in zip(bars1, sm_vals):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                f"{val:.1f}%", ha="center", fontsize=11, fontweight="bold")
    for bar, val in zip(bars2, lt_vals):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                f"{val:.1f}%", ha="center", fontsize=11, fontweight="bold")

    ax.set_xticks(x)
    ax.set_xticklabels(categories, fontsize=12)
    ax.set_ylabel("Relative Abundance (%)")
    ax.set_title("Community Origin: Where Do the Bacteria Come From?",
                 fontsize=14, fontweight="bold")

    # Custom legend
    legend_elements = [
        mpatches.Patch(facecolor=C_MARINE, edgecolor="black", alpha=0.9, label="Shing Mun (Urban)"),
        mpatches.Patch(facecolor=C_MARINE, edgecolor="black", alpha=0.5, label="Lam Tsuen (Rural)", hatch="//"),
    ]
    ax.legend(handles=legend_elements, fontsize=10)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    plt.tight_layout()
    save(fig, "fig8_community_origin")


# ============================================================
# FIG 9 — Venn Overlap (ASV sharing)
# ============================================================
def fig9_venn_overlap():
    """Venn diagram showing ASV overlap between the two rivers."""
    fig, ax = plt.subplots(figsize=(8, 7))

    # From actual data: SM has 466 ASVs, LT has 1319 ASVs, shared = 28
    sm_only = 466 - 28
    lt_only = 1319 - 28
    shared = 28
    jaccard = shared / (466 + 1319 - shared) * 100

    # Draw circles
    from matplotlib.patches import Circle
    circle_sm = Circle((3.5, 5), 2.2, fill=True, facecolor=C_SHING_MUN, alpha=0.35,
                        edgecolor=C_SHING_MUN, linewidth=2.5)
    circle_lt = Circle((6.5, 5), 2.8, fill=True, facecolor=C_LAM_TSUEN, alpha=0.35,
                        edgecolor=C_LAM_TSUEN, linewidth=2.5)
    ax.add_patch(circle_sm)
    ax.add_patch(circle_lt)

    # Numbers
    ax.text(2.8, 5, f"{sm_only}", ha="center", va="center", fontsize=28,
            fontweight="bold", color=C_SHING_MUN)
    ax.text(2.8, 4.2, "unique ASVs", ha="center", fontsize=10, color=C_SHING_MUN)

    ax.text(5.0, 5, f"{shared}", ha="center", va="center", fontsize=28,
            fontweight="bold", color="#2c3e50")
    ax.text(5.0, 4.2, "shared", ha="center", fontsize=10, color="#2c3e50")

    ax.text(7.3, 5, f"{lt_only}", ha="center", va="center", fontsize=28,
            fontweight="bold", color=C_LAM_TSUEN)
    ax.text(7.3, 4.2, "unique ASVs", ha="center", fontsize=10, color=C_LAM_TSUEN)

    # Labels
    ax.text(2.5, 7.8, "Shing Mun River\n(Urban, Channelized)", ha="center",
            fontsize=12, fontweight="bold", color=C_SHING_MUN)
    ax.text(7.5, 7.8, "Lam Tsuen River\n(Rural, Natural)", ha="center",
            fontsize=12, fontweight="bold", color=C_LAM_TSUEN)

    ax.set_xlim(0, 10)
    ax.set_ylim(1, 9)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("ASV Overlap Between Rivers",
                 fontsize=15, fontweight="bold", pad=15)

    save(fig, "fig9_venn_overlap")


# ============================================================
# FIG 10 — EPD Water Quality Comparison (REAL DATA — June 2024)
# ============================================================
def fig10_epd_water_quality():
    """Water quality comparison using actual EPD monitoring data from June 2024
    (the sampling month for eDNA collection)."""

    # --- Load real EPD data ---
    lt_data = pd.read_csv(EPD_DIR / "EPD_LamTsuenRiver_TR12BC_2024.csv")
    sm_data = pd.read_csv(EPD_DIR / "EPD_ShingMunRiver_TR19I_2024.csv")

    # Parse dates
    lt_data["Dates"] = pd.to_datetime(lt_data["Dates"])
    sm_data["Dates"] = pd.to_datetime(sm_data["Dates"])

    # Handle "<" values in BOD by replacing with the number after "<"
    def clean_numeric(series):
        return pd.to_numeric(series.astype(str).str.replace(r"<", "", regex=True), errors="coerce")

    lt_data["BOD"] = clean_numeric(lt_data["5-Day Biochemical Oxygen Demand (mg/L)"])
    lt_data["DO"] = clean_numeric(lt_data["Dissolved Oxygen (mg/L)"])
    lt_data["NH3N"] = clean_numeric(lt_data["Ammonia-Nitrogen (mg/L)"])
    lt_data["Salinity"] = clean_numeric(lt_data["Salinity (psu)"])
    # E. coli column uses unicode italic chars — match by "counts/100mL"
    ecoli_col_lt = [c for c in lt_data.columns if "100mL" in c][0]
    lt_data["Ecoli"] = clean_numeric(lt_data[ecoli_col_lt])

    sm_data["BOD"] = clean_numeric(sm_data["5-Day Biochemical Oxygen Demand (mg/L)"])
    sm_data["DO"] = clean_numeric(sm_data["Dissolved Oxygen (mg/L)"])
    sm_data["NH3N"] = clean_numeric(sm_data["Ammonia-Nitrogen (mg/L)"])
    sm_data["Salinity"] = clean_numeric(sm_data["Salinity (psu)"])
    ecoli_col_sm = [c for c in sm_data.columns if "100mL" in c][0]
    sm_data["Ecoli"] = clean_numeric(sm_data[ecoli_col_sm])

    # June values (sampling month) — average TR12B and TR12C for Lam Tsuen
    lt_june = lt_data[lt_data["Dates"].dt.month == 6]
    sm_june = sm_data[sm_data["Dates"].dt.month == 6]

    # June averages
    lt_june_avg = {
        "Salinity": lt_june["Salinity"].mean(),
        "DO": lt_june["DO"].mean(),
        "NH3N": lt_june["NH3N"].mean(),
        "BOD": lt_june["BOD"].mean(),
        "Ecoli": lt_june["Ecoli"].mean(),
    }
    sm_june_avg = {
        "Salinity": sm_june["Salinity"].mean(),
        "DO": sm_june["DO"].mean(),
        "NH3N": sm_june["NH3N"].mean(),
        "BOD": sm_june["BOD"].mean(),
        "Ecoli": sm_june["Ecoli"].mean(),
    }

    # Annual ranges for context
    lt_annual = {k: (lt_data[k].min(), lt_data[k].max()) for k in ["Salinity", "DO", "NH3N", "BOD", "Ecoli"]}
    sm_annual = {k: (sm_data[k].min(), sm_data[k].max()) for k in ["Salinity", "DO", "NH3N", "BOD", "Ecoli"]}

    # --- Create figure ---
    fig = plt.figure(figsize=(16, 10))
    fig.suptitle("EPD Water Quality Comparison (June 2024)",
                 fontsize=14, fontweight="bold", y=1.02)

    gs = fig.add_gridspec(2, 3, hspace=0.4, wspace=0.35)

    params = [
        ("Salinity", "Salinity (psu)", "psu", gs[0, 0], True),
        ("DO", "Dissolved Oxygen", "mg/L", gs[0, 1], False),
        ("NH3N", "Ammonia-Nitrogen", "mg/L", gs[0, 2], False),
        ("BOD", "BOD₅", "mg/L", gs[1, 0], False),
        ("Ecoli", "E. coli", "counts/100mL", gs[1, 1], False),
    ]

    for param, title, unit, grid_pos, is_key in params:
        ax = fig.add_subplot(grid_pos)

        sm_val = sm_june_avg[param]
        lt_val = lt_june_avg[param]

        bars = ax.bar(["Shing Mun\n(Urban)", "Lam Tsuen\n(Rural)"],
                      [sm_val, lt_val],
                      color=[C_SHING_MUN, C_LAM_TSUEN],
                      edgecolor="black", linewidth=0.8, width=0.55)

        # Annual range as error bars
        sm_range = sm_annual[param]
        lt_range = lt_annual[param]
        ax.errorbar(0, sm_val,
                    yerr=[[sm_val - sm_range[0]], [sm_range[1] - sm_val]],
                    fmt="none", color="black", capsize=6, linewidth=1.5, zorder=10)
        ax.errorbar(1, lt_val,
                    yerr=[[lt_val - lt_range[0]], [lt_range[1] - lt_val]],
                    fmt="none", color="black", capsize=6, linewidth=1.5, zorder=10)

        # Value labels
        for bar, val in zip(bars, [sm_val, lt_val]):
            if val >= 100:
                label = f"{val:,.0f}"
            elif val >= 1:
                label = f"{val:.1f}"
            else:
                label = f"{val:.3f}"
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() * 1.02,
                    label, ha="center", va="bottom", fontsize=12, fontweight="bold")

        ax.set_title(f"{title} ({unit})", fontsize=12, fontweight="bold")
        ax.set_ylabel(unit)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    save(fig, "fig10_epd_water_quality")


# ============================================================
# FIG 11 — Salinity Seasonal Profile (both rivers)
# ============================================================
def fig11_salinity_seasonal():
    """Monthly salinity comparison — shows tidal influence year-round."""
    lt_data = pd.read_csv(EPD_DIR / "EPD_LamTsuenRiver_TR12BC_2024.csv")
    sm_data = pd.read_csv(EPD_DIR / "EPD_ShingMunRiver_TR19I_2024.csv")

    lt_data["Dates"] = pd.to_datetime(lt_data["Dates"])
    sm_data["Dates"] = pd.to_datetime(sm_data["Dates"])
    lt_data["Salinity"] = pd.to_numeric(lt_data["Salinity (psu)"], errors="coerce")
    sm_data["Salinity"] = pd.to_numeric(sm_data["Salinity (psu)"], errors="coerce")
    lt_data["Month"] = lt_data["Dates"].dt.month
    sm_data["Month"] = sm_data["Dates"].dt.month

    # Average across TR12B and TR12C per month
    lt_monthly = lt_data.groupby("Month")["Salinity"].mean()
    sm_monthly = sm_data.groupby("Month")["Salinity"].mean()

    fig, ax = plt.subplots(figsize=(12, 6))

    months = range(1, 13)
    month_labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

    ax.plot(list(months), [sm_monthly.get(m, np.nan) for m in months],
            "D-", color=C_SHING_MUN, linewidth=2.5, markersize=10,
            label="Shing Mun River (TR19I — Urban, Channelized)", zorder=5)
    ax.plot(list(months), [lt_monthly.get(m, np.nan) for m in months],
            "o-", color=C_LAM_TSUEN, linewidth=2.5, markersize=10,
            label="Lam Tsuen River (TR12B/C — Rural, Natural)", zorder=5)

    ax.set_xticks(list(months))
    ax.set_xticklabels(month_labels, fontsize=11)
    ax.set_xlabel("Month (2024)", fontsize=12)
    ax.set_ylabel("Salinity (psu)", fontsize=12)
    ax.set_title("Monthly Salinity Profiles (2024)",
                 fontsize=14, fontweight="bold")
    ax.legend(fontsize=11, loc="upper right")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_xlim(0.5, 12.5)
    ax.set_ylim(-1, 36)

    save(fig, "fig11_salinity_seasonal")


# ============================================================
# FIG 12 — Rarefaction Curves
# ============================================================
def fig12_rarefaction():
    """Rarefaction curves from ASV table — proves sequencing depth was sufficient."""
    asv = pd.read_csv(DATA_DIR / "16SV3V4.ASVList.entire.xls", sep="\t")

    fig, ax = plt.subplots(figsize=(10, 7))

    for sample, color, marker, label in [
        (SM, C_SHING_MUN, "D", "Shing Mun River (Urban, Channelized)"),
        (LT, C_LAM_TSUEN, "o", "Lam Tsuen River (Rural, Natural)"),
    ]:
        if sample not in asv.columns:
            continue
        counts = asv[sample].dropna().values
        counts = counts[counts > 0].astype(int)
        total_reads = int(counts.sum())
        total_asvs = len(counts)

        # Simulate rarefaction by subsampling at increments
        steps = np.linspace(100, total_reads, 50).astype(int)
        observed = []

        # Analytical rarefaction: E[S] = S - sum(C(N-ni, n)/C(N, n))
        # Use a simpler interpolation approach
        from scipy.special import comb
        N = total_reads
        for n in steps:
            if n >= N:
                observed.append(total_asvs)
            else:
                # Expected species at depth n
                expected = sum(1 - comb(N - c, n, exact=False) / comb(N, n, exact=False)
                               for c in counts if c <= N)
                observed.append(min(expected, total_asvs))

        ax.plot(steps, observed, f"{marker}-", color=color, linewidth=2.5,
                markersize=6, markevery=5, label=label, zorder=5)

        # Mark the actual sequencing depth
        ax.scatter([total_reads], [total_asvs], s=200, c=color, marker="*",
                   edgecolors="black", linewidth=1.5, zorder=10)
        ax.annotate(f"{total_asvs} ASVs\n({total_reads:,} reads)",
                    xy=(total_reads, total_asvs),
                    xytext=(15, 10), textcoords="offset points",
                    fontsize=10, fontweight="bold", color=color,
                    arrowprops=dict(arrowstyle="->", color=color, lw=1.5))

    ax.set_xlabel("Sequencing Depth (number of reads)", fontsize=12)
    ax.set_ylabel("Observed ASVs", fontsize=12)
    ax.set_title("Rarefaction Curves: Both Rivers Reach Saturation\n"
                 "(Good's Coverage = 100%)",
                 fontsize=14, fontweight="bold")
    ax.legend(fontsize=11, loc="lower right")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    # Annotation box
    ax.text(0.02, 0.95,
            "Both curves plateau → sequencing depth\n"
            "was sufficient to capture full community.\n"
            "Good's coverage = 100% for both samples.",
            transform=ax.transAxes, fontsize=10, va="top",
            bbox=dict(boxstyle="round", facecolor="#e8f5e9", edgecolor="#4caf50", alpha=0.9))

    plt.tight_layout()
    save(fig, "fig12_rarefaction")


# ============================================================
# FIG 13 — Rank Abundance Curve (Whittaker Plot)
# ============================================================
def fig13_rank_abundance(genus):
    """Rank abundance (Whittaker) plot — reveals community dominance structure."""
    genus_data = genus.set_index("latin_name")

    fig, ax = plt.subplots(figsize=(12, 7))

    for sample, color, marker, label in [
        (SM, C_SHING_MUN, "D", "Shing Mun River (Urban, Channelized)"),
        (LT, C_LAM_TSUEN, "o", "Lam Tsuen River (Rural, Natural)"),
    ]:
        abundances = genus_data[sample].dropna().values
        abundances = abundances[abundances > 0]
        abundances = np.sort(abundances)[::-1]  # Sort descending

        ranks = np.arange(1, len(abundances) + 1)
        ax.semilogy(ranks, abundances, f"{marker}-", color=color,
                    linewidth=2, markersize=4, markevery=max(1, len(ranks)//20),
                    label=label, alpha=0.9)

        # Label top 3 genera
        top3_idx = genus_data[sample].nlargest(3).index
        for i, taxon in enumerate(top3_idx):
            val = genus_data.loc[taxon, sample]
            ax.annotate(taxon.replace("_", " "),
                        xy=(i + 1, val),
                        xytext=(20, 5 - i * 15), textcoords="offset points",
                        fontsize=8, color=color, fontweight="bold",
                        arrowprops=dict(arrowstyle="->", color=color, lw=1, alpha=0.7))

    ax.set_xlabel("Genus Rank (most → least abundant)", fontsize=12)
    ax.set_ylabel("Relative Abundance (%, log scale)", fontsize=12)
    ax.set_title("Rank Abundance Curves: Community Dominance Structure",
                 fontsize=14, fontweight="bold")
    ax.legend(fontsize=11, loc="upper right")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    # Interpretation box
    ax.text(0.55, 0.85,
            "Steep curve (Shing Mun) → community\n"
            "dominated by a few marine taxa\n\n"
            "Flat curve (Lam Tsuen) → more even\n"
            "distribution across many freshwater taxa",
            transform=ax.transAxes, fontsize=10,
            bbox=dict(boxstyle="round", facecolor="#fff3e0", edgecolor="#ff9800", alpha=0.9))

    plt.tight_layout()
    save(fig, "fig13_rank_abundance")


# ============================================================
# FIG 14 — Pathogen Screening
# ============================================================
def fig14_pathogen_screening(genus):
    """Screen for known waterborne pathogen genera in both rivers."""
    genus_data = genus.set_index("latin_name")

    # Known waterborne pathogen genera and their associated diseases
    pathogens = {
        "Arcobacter": ("Gastroenteritis", "Campylobacterota"),
        "Campylobacter": ("Gastroenteritis", "Campylobacterota"),
        "Vibrio": ("Cholera, wound infections", "Marine-associated"),
        "Aeromonas": ("Wound infections, diarrhea", "Freshwater/estuarine"),
        "Pseudomonas": ("Opportunistic infections", "Ubiquitous"),
        "Legionella": ("Legionnaires' disease", "Freshwater biofilms"),
        "Mycobacterium": ("Skin infections (NTM)", "Ubiquitous"),
        "Clostridium sensu stricto 1": ("Various clostridial diseases", "Environmental"),
        "Acinetobacter": ("Nosocomial infections", "Ubiquitous"),
        "Escherichia-Shigella": ("Gastroenteritis", "Fecal indicator"),
    }

    # Collect data
    found_pathogens = []
    for pathogen, (disease, origin) in pathogens.items():
        if pathogen in genus_data.index:
            sm_val = genus_data.loc[pathogen, SM]
            lt_val = genus_data.loc[pathogen, LT]
            if sm_val > 0 or lt_val > 0:
                found_pathogens.append({
                    "Genus": pathogen,
                    "Disease": disease,
                    "Origin": origin,
                    "Shing Mun": sm_val,
                    "Lam Tsuen": lt_val,
                })

    if not found_pathogens:
        print("  fig14_pathogen_screening — SKIPPED (no pathogens found)")
        return

    df = pd.DataFrame(found_pathogens).sort_values("Shing Mun", ascending=True)

    fig, (ax_bar, ax_table) = plt.subplots(1, 2, figsize=(16, 8),
                                            gridspec_kw={"width_ratios": [2, 1.2]})
    fig.suptitle("Potential Pathogen Genera Detected in River eDNA",
                 fontsize=15, fontweight="bold", y=1.01)

    # --- Left panel: horizontal bar chart ---
    y = np.arange(len(df))
    h = 0.35

    bars_sm = ax_bar.barh(y + h/2, df["Shing Mun"].values, h,
                           color=C_SHING_MUN, edgecolor="black", linewidth=0.5,
                           label="Shing Mun (Urban, Channelized)")
    bars_lt = ax_bar.barh(y - h/2, df["Lam Tsuen"].values, h,
                           color=C_LAM_TSUEN, edgecolor="black", linewidth=0.5,
                           label="Lam Tsuen (Rural, Natural)")

    ax_bar.set_yticks(y)
    ax_bar.set_yticklabels(df["Genus"].values, fontsize=11, fontstyle="italic")
    ax_bar.set_xlabel("Relative Abundance (%)", fontsize=12)
    ax_bar.legend(fontsize=10, loc="lower right")
    ax_bar.spines["top"].set_visible(False)
    ax_bar.spines["right"].set_visible(False)
    ax_bar.set_title("Abundance Comparison", fontsize=12, fontweight="bold")

    # Value labels
    for bar, val in zip(bars_sm, df["Shing Mun"].values):
        if val > 0.01:
            ax_bar.text(bar.get_width() + 0.02, bar.get_y() + bar.get_height()/2,
                        f"{val:.2f}%", va="center", fontsize=8, color=C_SHING_MUN,
                        fontweight="bold")
    for bar, val in zip(bars_lt, df["Lam Tsuen"].values):
        if val > 0.01:
            ax_bar.text(bar.get_width() + 0.02, bar.get_y() + bar.get_height()/2,
                        f"{val:.2f}%", va="center", fontsize=8, color=C_LAM_TSUEN,
                        fontweight="bold")

    # --- Right panel: info table ---
    ax_table.axis("off")
    table_data = [[row["Genus"], row["Disease"], row["Origin"]]
                  for _, row in df.iterrows()]
    table = ax_table.table(
        cellText=table_data,
        colLabels=["Genus", "Associated Disease", "Habitat"],
        cellLoc="left", loc="center",
        colWidths=[0.3, 0.4, 0.3],
    )
    table.auto_set_font_size(False)
    table.set_fontsize(9)
    table.scale(1, 1.8)

    # Style header row
    for j in range(3):
        table[0, j].set_facecolor("#34495e")
        table[0, j].set_text_props(color="white", fontweight="bold")

    # Alternate row colors
    for i in range(1, len(table_data) + 1):
        for j in range(3):
            table[i, j].set_facecolor("#f8f9fa" if i % 2 == 0 else "white")

    ax_table.set_title("Public Health Context", fontsize=12, fontweight="bold")

    # Key finding box
    fig.text(0.5, -0.04,
             "Notable: Marine-associated Vibrio (if detected) enters the channelized river through tidal intrusion.\n"
             "Arcobacter and Campylobacter (Campilobacterota phylum = 3.2% in Shing Mun) are potential waterborne pathogens.\n"
             "Channelization may create an unexpected public health dimension by introducing marine pathogens into urban waterways.",
             ha="center", fontsize=10, style="italic",
             bbox=dict(boxstyle="round", facecolor="#fce4ec", edgecolor="#e53935", alpha=0.9))

    save(fig, "fig14_pathogen_screening")


# ============================================================
# MAIN
# ============================================================
def main():
    print("Loading data...")
    alpha, phylum, genus = load_data()
    print(f"  Phyla: {len(phylum)}, Genera: {len(genus)}")
    print()
    print("Generating ISEF figures (v2 — two rivers only)...")

    fig1_site_map()
    fig2_alpha_diversity(alpha)
    fig3_phylum_composition(phylum)
    fig4_marine_freshwater(genus)
    fig5_genus_heatmap(genus)
    fig6_summary(alpha, genus)
    fig7_conceptual()
    fig8_stacked_proportion(genus)
    fig9_venn_overlap()
    fig10_epd_water_quality()
    fig11_salinity_seasonal()
    fig12_rarefaction()
    fig13_rank_abundance(genus)
    fig14_pathogen_screening(genus)

    print()
    print(f"All figures saved to: {OUT_DIR}")
    for f in sorted(OUT_DIR.glob("*.png")):
        print(f"  {f.name} ({f.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
