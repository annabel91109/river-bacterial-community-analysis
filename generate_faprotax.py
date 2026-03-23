#!/usr/bin/env python3
"""FAPROTAX-equivalent functional annotation for 5 Hong Kong aquatic samples."""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

DATA_DIR = Path("/Users/annabel/Downloads/Report copy/16SV3V4")
OUT_DIR = Path("/Users/annabel/Downloads/Report copy/F1000 Research")
OUT_DIR.mkdir(exist_ok=True)

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.size": 11,
    "axes.titlesize": 14,
    "axes.labelsize": 12,
    "figure.dpi": 300,
    "savefig.dpi": 300,
})

# Sample metadata
SAMPLES = {
    "HDWW-2": ("Tolo Harbour", "Marine", "#2980b9"),
    "HDWW-6": ("Pak Nai (W1)", "Coastal wetland", "#8e44ad"),
    "HDWW-10": ("Shing Mun River", "Channelized river", "#c0392b"),
    "HDWW-14": ("Lam Tsuen River", "Natural river", "#27ae60"),
    "HDWW-18": ("Pak Nai (W2)", "Coastal wetland", "#e67e22"),
}

# FAPROTAX-equivalent genus-to-function mapping
# Based on FAPROTAX database knowledge + marine ecology literature
FUNCTION_MAP = {
    "Oxygenic phototrophy": [
        "Synechococcus", "Cyanobium", "Prochlorococcus", "Microcystis",
        "Anabaena", "Nostoc", "Oscillatoria", "Planktothrix",
    ],
    "Anoxygenic phototrophy": [
        "Rhodopseudomonas", "Rhodobacter", "Rhodospirillum",
        "Erythrobacter", "Roseobacter",
    ],
    "Aerobic chemoheterotrophy": [
        "Flavobacterium", "Hydrogenophaga", "Limnohabitans",
        "Polynucleobacter", "Acinetobacter", "Pseudomonas",
        "Sphingomonas", "Novosphingobium", "Comamonas",
        "Acidovorax", "Rheinheimera", "Cellvibrio",
        "Fluviicola", "Sediminibacterium",
    ],
    "Nitrogen fixation": [
        "Azospirillum", "Bradyrhizobium", "Rhizobium",
        "Frankia", "Azoarcus", "Azotobacter",
    ],
    "Nitrification": [
        "Nitrospira", "Nitrosomonas", "Nitrobacter",
        "Nitrosospira", "Nitrosoarchaeum", "Nitrosopumilus",
    ],
    "Denitrification": [
        "Marinobacterium", "Pseudomonas", "Paracoccus",
        "Hyphomicrobium", "Thiobacillus", "Azoarcus",
    ],
    "Sulfur oxidation": [
        "SUP05", "Sulfurimonas", "Sulfurovum", "Thiobacillus",
        "Sulfitobacter", "Thioalkalivibrio",
    ],
    "Sulfate respiration": [
        "Desulfovibrio", "Desulfobulbus", "Desulfobacterium",
        "Desulfococcus",
    ],
    "Iron oxidation": [
        "Gallionella", "Sideroxydans", "Leptothrix",
        "Ferriphaselus",
    ],
    "Hydrocarbon degradation": [
        "Alcanivorax", "Marinobacter", "Cycloclasticus",
        "Thalassospira",
    ],
    "Methane oxidation": [
        "Methylobacter", "Methylosinus", "Methylococcus",
        "Methylomonas", "Methylocystis",
    ],
    "Pathogen (potential)": [
        "Vibrio", "Arcobacter", "Aeromonas", "Legionella",
        "Campylobacter", "Clostridium", "Mycobacterium",
        "Pseudomonas",
    ],
    "Intracellular parasites": [
        "Parcubacteria", "Candidatus Nomurabacteria",
        "Candidatus Kaiserbacteria", "Candidatus Magasanikbacteria",
    ],
    "Marine obligate": [
        "AEGEAN-169", "Clade Ia", "SAR11", "Marinobacterium",
        "Litorilinea", "Marinimicrobia", "SAR116",
        "NS5 marine group", "Marivita", "Litoricola",
        "Candidatus Actinomarina",
    ],
}

def main():
    # Load genus-level relative abundance
    genus = pd.read_csv(DATA_DIR / "16SV3V4.SpeAbundanceRel.Genus.xls", sep="\t")

    # Identify the taxonomy/genus column
    tax_col = genus.columns[0]  # First column is taxonomy
    sample_cols = [c for c in genus.columns if c.startswith("HDWW")]

    print(f"Taxonomy column: {tax_col}")
    print(f"Sample columns: {sample_cols}")
    print(f"Total genera: {len(genus)}")

    # Build functional profile for each sample
    results = {}
    for func_name, genera_list in FUNCTION_MAP.items():
        row = {}
        for sample in sample_cols:
            total = 0.0
            for g in genera_list:
                # Match genus name (partial match for compound names)
                matches = genus[genus[tax_col].str.contains(g, case=False, na=False)]
                total += matches[sample].sum()
            row[sample] = total
        results[func_name] = row

    results_df = pd.DataFrame(results).T
    results_df.index.name = "Functional Group"
    print("\nFunctional profiles (% relative abundance):")
    print(results_df.round(2))

    # Save results
    results_df.round(4).to_csv(OUT_DIR / "faprotax_results.tsv", sep="\t")
    print(f"\nSaved results to {OUT_DIR / 'faprotax_results.tsv'}")

    # Filter to functions with > 0.5% in at least one sample
    sig_mask = results_df.max(axis=1) > 0.5
    plot_df = results_df[sig_mask].copy()

    # Sort by total abundance
    plot_df["total"] = plot_df.sum(axis=1)
    plot_df = plot_df.sort_values("total", ascending=True).drop(columns="total")

    # Rename samples to site names for plot
    rename = {s: f"{SAMPLES[s][0]}" for s in sample_cols}
    plot_df = plot_df.rename(columns=rename)

    # Plot grouped horizontal bar chart
    fig, ax = plt.subplots(figsize=(12, max(6, len(plot_df) * 0.6 + 1)))

    n_funcs = len(plot_df)
    n_samples = len(sample_cols)
    bar_height = 0.15
    y_positions = np.arange(n_funcs)

    colors = [SAMPLES[s][2] for s in sample_cols]
    site_names = [SAMPLES[s][0] for s in sample_cols]

    for i, (sample, color, name) in enumerate(zip(sample_cols, colors, site_names)):
        site_label = SAMPLES[sample][0]
        vals = plot_df[site_label]
        offset = (i - n_samples / 2 + 0.5) * bar_height
        bars = ax.barh(y_positions + offset, vals, height=bar_height,
                       color=color, label=f"{site_label} ({SAMPLES[sample][1]})",
                       edgecolor="white", linewidth=0.5)

    ax.set_yticks(y_positions)
    ax.set_yticklabels(plot_df.index, fontsize=10)
    ax.set_xlabel("Relative Abundance (%)", fontsize=12)
    ax.set_title("Predicted Functional Profiles Across Hong Kong Aquatic Habitats\n(FAPROTAX-equivalent annotation)",
                 fontsize=14, fontweight="bold")
    ax.legend(loc="lower right", fontsize=9, framealpha=0.9)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_xlim(left=0)

    fig.tight_layout()
    fig.savefig(OUT_DIR / "fig15_faprotax.png", dpi=300, bbox_inches="tight")
    fig.savefig(OUT_DIR / "fig15_faprotax.pdf", bbox_inches="tight")
    try:
        fig.savefig(OUT_DIR / "fig15_faprotax.eps", bbox_inches="tight")
    except Exception as e:
        print(f"EPS save failed (non-critical): {e}")
    plt.close(fig)
    print(f"Saved figure to {OUT_DIR / 'fig15_faprotax.png'}")


if __name__ == "__main__":
    main()
