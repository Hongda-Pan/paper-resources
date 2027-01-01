"""Check selected published results and optionally prepare LOCAL inputs from the supplement.
Requires Python 3.10+ only. No network calls. Do not publish the generated JSON file.
"""
from pathlib import Path
from collections import defaultdict
import argparse, json, math, re, zipfile
from xml.etree import ElementTree as ET

def sheet(book, name):
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    doc = ET.fromstring(book.read("xl/workbook.xml"))
    rid = next(s for s in doc.iter(ns+"sheet") if s.get("name")==name).get(
        "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")
    rel = ET.fromstring(book.read("xl/_rels/workbook.xml.rels"))
    path = next(e for e in rel if e.get("Id")==rid).get("Target")
    path = path.lstrip("/") if path.startswith("/") else "xl/"+path
    shared = []
    if "xl/sharedStrings.xml" in book.namelist():
        shared = ["".join(x.itertext()) for x in ET.fromstring(book.read("xl/sharedStrings.xml"))]
    def value(cell):
        v = cell.findtext(ns+"v")
        if cell.get("t")=="s": return shared[int(v)]
        if cell.get("t")=="inlineStr": return "".join(cell.itertext())
        return v or ""
    rows = ET.fromstring(book.read(path)).iter(ns+"row")
    def cells(row):
        return {re.sub("[0-9]","",c.get("r")):value(c) for c in row.iter(ns+"c")}
    keys = cells(next(rows))
    return [{h:r.get(k,"") for k,h in keys.items()} for r in map(cells,rows)]

def build(book):
    reg = sheet(book,"Table_S2")
    status_col = "inclusion_status" if "inclusion_status" in reg[0] else "link_status"
    valid_map = {"primary": "primary", "sensitivity": "review", "excluded": "hold",
                 "candidate": "primary", "review": "review", "hold": "hold"}
    patients = [r for r in reg if r[status_col] in valid_map]
    assert len(reg)==511 and len(patients)==504
    selected = [r for r in patients if valid_map[r[status_col]]=="primary"]
    assert len(selected)==399 and len({r["patient_uid"] for r in selected})==153
    assert sum(int(float(r["n_l2_total"])) for r in selected)==1873184
    print("S2    511 libraries, 504 registered, 399 included, 153 patients, 1,873,184 cells")
    s7 = sheet(book,"Table_S7")
    def pair(stage, a,b,n,rho,p):
        row, = [r for r in s7 if r["stage"].startswith(stage) and {r["feature_A"],r["feature_B"]}=={a,b}]
        assert int(row["n_patients"])==n and math.isclose(float(row["rho_cohort_adjusted"]),rho)
        assert math.isclose(float(row["p_cohort_adjusted"]),p,rel_tol=0.001)
    pair("Post","CAF_myCAF_POSTN_LRRC15","Macro_SPP1_FCGR3A_CTSB",70,0.5202,3.91466e-6)
    pair("Baseline","EC_Tip_Angio_ESM1_INSR","Fibro_Stromal_PTGDS_APCDD1",79,-0.5014,2.51320e-6)
    print("S7    Post myCAF vs SPP1/FCGR3A macrophages, rho 0.5202. Baseline tip vs PTGDS fibroblasts, rho -0.5014.")
    s15 = sheet(book,"Table_S15")
    assert len(s15)==28
    ranks = sorted((r["receptor"],r["sender_compartment"],round(float(r["post_cross_lineage_rho_adj"]),4)) for r in s15 if r["ligand"]=="POSTN")
    assert ranks==[("ITGAV","Fibroblast",0.445),("ITGAV","Mural",0.5519),("ITGB5","Fibroblast",-0.1289),("ITGB5","Fibroblast",0.0931)]
    print("S15   Post POSTN vs ITGAV and ITGB5", ranks)
    # Both definitions exclude cases coded as pCR or TRG 0. Only the second also
    # excludes Mandard grade 1. The total eligible count is feature specific.
    s21 = sheet(book, "Table_S21")
    def integer(row, name):
        x = float(row[name])
        assert x >= 0 and x.is_integer(), (name, x)
        return int(x)
    def one21(scope, feature):
        row, = [v for v in s21 if v["analysis_scope"] == scope
                and v["record_type"] == "Weighted_Non_pCR_Summary_PerArm_ge2"
                and v["feature"] == feature]
        return row
    def counts(row):
        return tuple(integer(row, a) for a in ("n_NR","n_R_total","n_R_pCR_or_TRG0",
                                                "n_R_Mandard_TRG1","n_R_non_pCR"))
    first = "Exclude_pCR_TRG0_AllPost"
    second = "Exclude_AllCompleteRegression_pCR_TRG0_Mandard1_AllPost"
    for scope in (first, second):
        rows = [v for v in s21 if v["analysis_scope"] == scope]
        assert len(rows) == 20
        for v in rows:
            n, total, coded, mandard, rest = counts(v)
            assert coded == 0 and mandard + rest == total
            expected = 0 if scope == second else (5 if v["feature"] == "Plasmablast_Cycling_MKI67" else 8)
            assert mandard == expected, ("Table_S21", scope, v["feature"], mandard, expected)
    for feature, p1, p2 in [("CD4_Tph_Cycling_CD40LG",.02010309,.07508107),
                             ("CD4_Treg_Cycling_FOXP3",.02733049,.09357636)]:
        for scope, ns, p in [(first,(19,33,0,8,25),p1), (second,(19,25,0,0,25),p2)]:
            row = one21(scope, feature)
            assert counts(row) == ns and math.isclose(float(row["p_value"]),p,abs_tol=1e-7)
    print("S21   Responder subgroups across 40 rows and two treatment-response contrasts")
    s8 = sheet(book,"Table_S8")
    s9 = sheet(book,"Table_S9")
    from statistics import median
    for feature in ("CD4_Tph_Cycling_CD40LG","CD4_Treg_Cycling_FOXP3",
                    "CD8_Teff_HLADR_GZMH","CD8_Tem_CCL4_FOS"):
        pooled = "All_Tumor_Visits_PooledPerPt"
        result, = [r for r in s8 if r["timepoint_scope"]==pooled and
                   r["subtype_or_pair"]==feature and r["target_compartment"]=="Blood_and_Normal"]
        points = [r for r in s9 if r["timepoint_scope"]==pooled and
                  r["level2"]==feature and float(r["n_tcr_cells"])>=10]
        assert len(points)==len({r["patient_uid"] for r in points})==integer(result,"n_patients")
        assert abs(median(float(r["pct_cells_expanded_ge2_in_tumor"]) for r in points)
                   -float(result["med_expanded_in_tumor"]))<=.0051
    print("S8/9  Pooled intratumoral clonal expansion medians for four T-cell subsets")
    s22 = sheet(book,"Table_S22")
    strata = defaultdict(list)
    for r in s22:
        if r["lmm_interaction_p"] and r["bh_fdr_q"]:
            strata[r["record_type"],r["post_comparator_scope"]].append(r)
    groups = [g for g in strata.values() if len(g)==144]
    assert groups, [(k,len(g)) for k,g in strata.items()]
    for g in groups:
        top = sorted(g,key=lambda r:float(r["lmm_interaction_p"]))[:3]
        if all(math.isclose(float(r["bh_fdr_q"]),v,rel_tol=.005) for r,v in zip(top,[.00080,.0129,.0260])):
            print("S22   Top three stage interactions",[(r["feature"],float(r["bh_fdr_q"])) for r in top])
            break
    else: raise ValueError("Check the interaction family and its top three rows")
    config = {v:defaultdict(dict) for v in ("hold","review")}
    for r in patients:
        mapped = valid_map[r[status_col]]
        if mapped in config:
            config[mapped][r["cohort"]][r["patient_id"]]=r["identity_note"]
    for field in ("primary_site","study_stage"):
        by_label=defaultdict(set)
        for r in patients:
            if r["cohort"]=="GSE236581":
                by_label[r[field]].add(r["patient_id"].removeprefix("P"))
        assert "" not in by_label and sum(map(len,by_label.values()))==22
        config[field]={k:" ".join(sorted(v)) for k,v in by_label.items()}
    config["coexposure"]=sorted({r["patient_uid"].split("__")[-1] for r in sheet(book,"Table_S11")
                                 if r["includes_trastuzumab"].lower() in ("1","true","yes")})
    assert len(config["coexposure"])==4
    return config

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook",type=Path)
    parser.add_argument("--prepare",action="store_true",help="write a local decision file for the full analysis")
    options=parser.parse_args()
    if not __debug__: raise RuntimeError("Run without -O so that the checks are active")
    with zipfile.ZipFile(options.workbook) as book: config=build(book)
    if options.prepare:
        file=Path(__file__).resolve().parent/"src"/"local_decisions.json"
        file.parent.mkdir(exist_ok=True)
        with file.open("x",encoding="utf-8") as out: json.dump(config,out,indent=2,sort_keys=True)
        print("Prepared local inputs. Keep this file private.")
