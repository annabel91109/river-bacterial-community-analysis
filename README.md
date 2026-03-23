# River Bacterial Community Analysis Scripts

Analysis scripts for figure generation accompanying the manuscript:

> **River channelization is associated with a fundamental shift from freshwater to marine bacterial communities: eDNA metabarcoding evidence from Hong Kong**

## Scripts

| Script | Description |
|--------|-------------|
| `generate_figures.py` | Generates all figures for the manuscript (PNG + PDF at 300 DPI) |
| `generate_faprotax.py` | FAPROTAX-equivalent functional annotation analysis |
| `generate_docx.py` | Converts the manuscript from Markdown to formatted DOCX |

## Dependencies

- Python 3.9+
- pandas 1.5
- NumPy 1.24
- matplotlib 3.9.4
- seaborn
- contextily (for map figures)
- python-docx (for DOCX generation)

Install dependencies:

```bash
pip install pandas numpy matplotlib seaborn contextily python-docx
```

## Data

Raw 16S rRNA amplicon sequencing data (FASTQ files) are deposited in the NCBI Sequence Read Archive (SRA) under BioProject [ACCESSION TO BE ASSIGNED].

Processed data (ASV abundance tables, taxonomy assignments, alpha diversity statistics) and EPD water quality data are deposited in Figshare under DOI [TO BE ASSIGNED].

## Bioinformatics pipeline

No novel software was developed for this study. All analyses used established, publicly available tools:

- DADA2 (v1.x) for ASV inference
- SILVA database (release 138) for taxonomy assignment
- MetaSIS bioinformatics platform (BGI Genomics) for primary bioinformatic processing

## License

MIT
