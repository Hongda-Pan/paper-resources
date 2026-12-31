# Treatment-stage inversion of proliferative lymphoid niches in gastrointestinal cancers

This source release accompanies the study by Hongda Pan, Jun Lu, Fenglin Liu and Youdong Liu. It contains the Python analyses, figure scripts and a small check of reported results. The MIT license applies to the code. The original data providers retain control over access to their data.

## Verify representative results with the supplementary tables

Extract GI-ICB-source.zip and change into GI-ICB. Use Python 3.12 and the workbook supplied with the article. The check uses only the standard library and reads the workbook locally.

```sh
python verify.py /path/to/Paper4_Supplementary_Tables_S1_to_S24.xlsx
```

This checks the specimen and patient counts in S2, two specified associations in S7, all four post-treatment POSTN comparisons in S15 and the leading three stage-by-response interactions among 144 states in S22. It reads S11 to check exposure coding. It verifies the reported tables without refitting statistical models. Run without the Python optimization flag.

## Data access

Obtain source data and metadata from the original providers under the applicable terms. Application and approval are required wherever access is controlled. No subject tables, expression matrices, specimen-level outputs, clinical crosswalks, manuscript files or images are distributed here.

- Single-cell studies include GEO GSE314906, GSE315928, GSE189926, GSE236581 and GSE205506, OMIX005710 at CNCB, PRJEB40416 at ENA and PRJNA932556 at NCBI. GSE315929 is a companion dataset used in identity checks. Do not match the companion blood and tissue records by screening number.
- Spatial analyses use GEO GSE270678, GSE251950, GSE283052 and GSE280315 and CELLxGENE collection 68cba939-4e72-4405-80ef-512a05044fba. The GeoMx study is GSE334591. The external bulk cohorts are PRJEB25780 and GSE165252.
- The main analysis uses one observation per eligible patient or spatial donor for each comparison. Visits and repeated tissue sections are handled within individuals. A threshold on malignant annotations cannot establish pathological response.

## Rebuild analyses in a dedicated working copy

```sh
conda env create -f environment.yml
conda activate gi-icb
python verify.py /path/to/Paper4_Supplementary_Tables_S1_to_S24.xlsx --prepare
```

The last command creates a private local decision file beneath paper4 using the inclusion decisions, site and stage fields and co-treatment flags in S2 and S11. Keep that file and all outputs off public version control. Run once in a fresh copy. Input preparation and analysis scripts write to the working copy, so keep original data separate. The environment file records reference package versions. GPU support depends on a compatible PyTorch build and drivers. The reference plots use Arial.

The full analysis requires the original cohorts plus curated input metadata, QC objects and reviewed annotations. Supplementary tables do not replace the raw source files or the frozen single-cell embeddings. Manual annotations and harmonized access-controlled inputs must be prepared locally. A new stochastic model fit may change coordinates. The archive is a source release, not a one-command download of the study datasets.

1. Keep the extracted paper4 directory beside a working omics directory. Place the locally prepared scRNA matrices and study metadata in omics/scRNA, with sample_design_clean.tsv and gene_coverage.tsv.gz in its _meta directory. Maintain omics/registry.tsv and the source-specific raw, meta and processed folders expected by the standardization scripts. Store spatial and bulk inputs under omics/spatial, omics/raw_archive and omics/bulk/ici. The P2CRC scale file GSM8594568_P2CRC_scalefactors_json.json.gz belongs under omics/raw_archive/GSE280315. Check the source constants in each loader before running.
2. Start with 02.data_std/script for harmonization, then 03.qc/script for filtering and doublet checks. Use the tissue-specific scripts in 04.level1, then the corresponding lineage directories and shared scripts in 05.level2. Review cluster labels before freezing each block. Assemble the atlas with 05.level2/scripts/assemble_pan_atlas_level2.py. Finish identity checks and registration with steps 05 through 08 of 02.data_std/script. These analyses require source identity and annotation files as well as expression data.
3. Run 06.s1_discovery/script steps 01 through 05 in numeric order. These create the patient and visit matrices, controls and sensitivity analyses. In 07.s2_production/script run steps 01 through 04, then 07. The omitted numbers were internal manuscript checks. Steps 01–04 cover clinical comparisons, TCR sharing, expression and spatial analyses. Step 07 covers interaction testing, strict non-pCR exclusions, sensitivity analyses and TCR depth calibration. Each stage writes into its own output directory.
4. From the extracted GI-ICB directory run each entry point below after preparing its inputs. This builds proofs under paper4/09.figures/work. Review the layouts and checks before using the PNGs. Main and supplementary panels use the same theme and a resolution of 300 dpi.

```sh
python paper4/09.figures/script/Fig1.py --extract
python paper4/09.figures/script/Fig2.py --extract
python paper4/09.figures/script/Fig3.py --extract
python paper4/09.figures/script/Fig4.py --extract
python paper4/09.figures/script/Fig5.py --extract
python paper4/09.figures/script/Fig6.py --extract
python paper4/09.figures/script/FigS1.py --extract
python paper4/09.figures/script/FigS2.py --extract
python paper4/09.figures/script/FigS3.py --extract
```

SHA256SUMS.txt lists the individual source checksums. The archive contains no original study data.
