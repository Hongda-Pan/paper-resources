# Treatment-stage inversion of proliferative lymphoid niches in gastrointestinal cancers

This source release accompanies the study by Hongda Pan, Jun Lu, Fenglin Liu, and Youdong Liu. It contains the Python analysis pipeline, figure generation scripts, and a standalone verification script for representative results. Code is released under the MIT license; original data providers retain control over access to their datasets.

## Verify representative results with the supplementary tables

Extract `GI-ICB-source.zip` and change into `GI-ICB`. Using Python 3.10+ (tested with Python 3.12) and the supplementary Excel workbook supplied with the article (`Supplementary_Tables.xlsx`), run:

```sh
python verify.py /path/to/Supplementary_Tables.xlsx
```

The script uses only the Python standard library and verifies the specimen and patient counts in Supplementary Table 2, representative cross-compartment associations in Supplementary Table 7, post-treatment *POSTN* ligand–receptor correlations in Supplementary Table 15, co-treatment flags in Supplementary Table 11, and the top three stage-by-response interactions across 144 solid-tissue cell states in Supplementary Table 22. It also checks the responder counts for both definitions in Supplementary Table 21 and compares selected clonal expansion medians across Supplementary Tables 8 and 9. These checks use supplied tables and do not refit the statistical models. Run without the Python `-O` optimization flag.

## Responder classification in Supplementary Table 21

The treatment-response comparisons that exclude coded pCR or TRG 0 retain Mandard grade 1 cases in the first analysis. The stricter analysis also excludes Mandard grade 1 cases. Counts for these subgroups are computed for each feature after the minimum sample size criteria have been applied. This release also aligns the analysis paths with the directory layout below.

## Data access

Obtain raw and processed datasets from their original repositories under applicable data-access terms. No individual-level raw sequencing files, expression matrices, or restricted clinical crosswalks are redistributed in this repository.

- **Single-cell RNA-seq and paired V(D)J**: NCBI GEO (`GSE314906`, `GSE315928`, `GSE189926`, `GSE236581`, `GSE205506`), CNCB-NGDC OMIX (`OMIX005710`), ENA (`PRJEB40416`), and NCBI BioProject (`PRJNA932556`). Companion bulk blood TCR dataset `GSE315929` should not be linked to `GSE315928` tissue biopsies by identically numbered screening identifiers (see Supplementary Note 1).
- **Spatial transcriptomics and longitudinal GeoMx**: NCBI GEO (`GSE270678`, `GSE251950`, `GSE283052`, `GSE280315`/`GSE280318`, `GSE334591`) and CZ CELLxGENE (`68cba939-4e72-4405-80ef-512a05044fba`).
- **Clinical trial bulk RNA-seq**: ENA (`PRJEB25780`) and NCBI GEO (`GSE165252`).

## Rebuilding the full analysis pipeline locally

```sh
conda env create -f environment.yml
conda activate gi-icb
python verify.py /path/to/Supplementary_Tables.xlsx --prepare
```

Running `verify.py --prepare` generates a local configuration file (`src/local_decisions.json`) from Supplementary Tables 2 and 11 for the specimen registration step (`02.data_std/script/08_build_register.py`). Keep local outputs and downloaded datasets outside public version control.

1. Place the extracted `src` directory alongside a local `omics` data directory structured as expected by the data standardization loaders (`omics/scRNA`, `omics/spatial`, `omics/raw_archive`, and `omics/bulk/ici`, with `GSM8594568_P2CRC_scalefactors_json.json.gz` under `omics/raw_archive/GSE280315`).
2. Run `02.data_std/script` for cohort standardization, `03.qc/script` for quality filtering and doublet removal, `04.level1` for major compartment integration, and `05.level2` (followed by `05.level2/scripts/assemble_pan_atlas_level2.py` and steps `05`–`08` of `02.data_std/script`) for fine-grained cell-state integration and specimen identity verification.
3. Run steps `01`–`05` in `06.s1_discovery/script` to assemble patient-visit feature matrices and sampling benchmarks, followed by steps `01`–`04` and `07` in `07.s2_production/script` for cross-cohort response modeling, paired scTCR dynamics, lineage-specific pathway/ligand–receptor analyses, spatial co-localization, longitudinal stage-by-response LMM screens, and non-pCR sensitivity analyses.
4. Generate the main and supplementary figures (300 dpi PNG proofs using Arial) from the `GI-ICB` root directory:

```sh
python src/09.figures/script/Fig1.py --extract
python src/09.figures/script/Fig2.py --extract
python src/09.figures/script/Fig3.py --extract
python src/09.figures/script/Fig4.py --extract
python src/09.figures/script/Fig5.py --extract
python src/09.figures/script/Fig6.py --extract
python src/09.figures/script/FigS1.py --extract
python src/09.figures/script/FigS2.py --extract
python src/09.figures/script/FigS3.py --extract
```

`SHA256SUMS.txt` records individual source file checksums, and `ARCHIVE.sha256` records the checksum of `GI-ICB-source.zip`.
