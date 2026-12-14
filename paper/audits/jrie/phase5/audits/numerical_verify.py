"""Run with python3 -B at repository root. Read-only audit of existing evidence."""
from pathlib import Path
from collections import Counter
import hashlib
import json
import subprocess
import sys
import zipfile
import yaml

assert __debug__, "Do not disable audit assertions"
root = Path(__file__).resolve().parents[2]
digest = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
read = lambda path: json.loads(Path(path).read_text())
ledger = root / "numerical_claims_audit.csv"
assert digest(ledger) == "e3569570c8eda10fb601813047475a812494d7e9c25cf14d335de5932a1e7435"
# Existing read-only CSV, JSON, text, and arithmetic checks. No research imports.
subprocess.run([sys.executable, "-B", str(root / "numbers.py")], check=True)

current = yaml.safe_load(Path("configs/trajcert.yaml").read_text())
frozen = yaml.safe_load(Path("docs/audit/exploratory_pilots/configs_trajcert_frozen_2026-10-19.yaml").read_text())
for key in ("laws", "minimum_evidence", "confidence"):
    assert current[key] == frozen[key]
a,b = [c["sequential"]["certification_power"] for c in (current, frozen)]
assert a.keys() == b.keys() and {k for k in a if a[k]!=b[k]} == {"batch_size"}
print("Power batch sizes, frozen and current", b["batch_size"], a["batch_size"])

report = read("results/project_summary/reproducibility/report_reproducibility.json")
assert digest("configs/trajcert.yaml") == report["configuration_sha256"]
assert digest("requirements.lock") == report["environment"]["environment_lock_digest"]
for row in report["rendered_artifacts"]:
    for key in ("source","destination"):
        assert digest(row[key+"_path"]) == row[key+"_sha256"]
print("Rendered pairs",len(report["rendered_artifacts"]))
runs = {}
for f in Path("outputs/provenance").glob("execution-*.json"):
    record = read(f)
    assert record["git_head"] == report["git_commit"] and record["git_status"] == ""
    assert record["configuration_sha256"] == digest("configs/trajcert.yaml")
    assert record["environment"]["lock_sha256"] == digest("requirements.lock")
    source = record["environment"]["source_sha256"]
    path = f.with_name("source-"+source+".zip")
    assert digest(path)==source
    with zipfile.ZipFile(path) as z:
        assert len(z.namelist())==54
        for name in z.namelist():
            assert (Path("src")/name).read_bytes()==z.read(name)
    runs[f.stem.split("-")[1]]=record["logical_cpus"]
print("Recorded source, CPUs",report["git_commit"],runs)
experiments = Path("outputs/experiments")
counts=Counter()
for folder in experiments.iterdir():
    saved=Counter()
    for f in folder.rglob("COMPLETED.json"):
        r=read(f)
        cpu=runs[r["execution_provenance_digest"]]
        assert cpu==(1 if folder.name=="computational-scaling" else 5)
        counts[cpu]+=1
        saved.update(x["sha256"] for x in r["artifact_sha256_map"])
    files=Counter(digest(f) for f in (folder/"evaluations/records").rglob("scientific_result.json"))
    if folder.name=="statistical-synthesis":
        assert set(saved) <= {x["source_sha256"] for x in report["rendered_artifacts"]}
    else:
        assert saved==files,folder
print("Completion records by CPU count",counts)
with zipfile.ZipFile("evidence/evidence_current.zip") as z:
    m=json.loads(z.read("MANIFEST.json"))
    for row in m["files"]:
        assert hashlib.sha256(z.read(row["path"])).hexdigest()==row["sha256"]
    print("Historical bundle, files and current mismatches",m["inspected_commit"],len(m["files"]),
          sum(digest(r["path"])!=r["sha256"] for r in m["files"]))
base=experiments/"anytime-certification-power"
exclusions=[]
empty=[]
for f in (base/"evaluations/records").rglob("scientific_result.json"):
    data=read(f)
    path=base/"checkpoints/execution"/f.parent.relative_to(base/"evaluations/records")
    batches=[read(p)["outcomes"][0] for p in path.glob("batch_*_result.json")]
    assert len(batches)==100
    assert all(not b["sequence_empty"] or b["exclusion_matured"] is not None for b in batches)
    empty.append(sum(b["sequence_empty"] for b in batches))
    assert empty[-1]==data["sequence_empty_streams"]
    exclusions.append(sum(b["exclusion_matured"] is not None for b in batches))
    assert exclusions[-1]==data["confidence_sequence_exclusions"]
    if data["ignorable"]:
        assert data["ignorable"]["ever_certified"]==sum(any(c["ignorable_certified"] for c in b["checkpoints"]) for b in batches)
    if data["feasibility"]["true_theta"]>data["feasibility"]["risk_budget"]:
        assert not data["trajcert"]["ever_certified"]
print("Main condition evaluations, exclusions and empties",len(empty)*100,sum(exclusions),sum(empty),min(empty),max(empty))
failed=[]
for p in (experiments/"anytime-coverage-stress/checkpoints").rglob("batch_*_result.json"):
    r=read(p)
    n=r["confidence_sequence_violations"]
    assert r["first_certified_matured"]==[None]
    assert next(x["failures"] for x in r["method_failures"] if x["method"]=="TrajCert")==n
    if n:
        failed.append((p.parent.name,r["batch_index"]))
print("Stress empties",sorted(failed))
for name in ["old","new"]:
    records=read("docs/audit/campaign_run/verification/soundness_"+name+".json")
    gaps=[x["margin"] for x in records if x["margin"] is not None]
    print("Historical directional checks",name,len(records),len(gaps),sum(g<0 for g in gaps))
print("Archived diagnostic precision and symmetric search bound absent from TeX")
s=" ".join(p.read_text() for p in Path("paper/sections").glob("*.tex"))
assert all(k not in s for k in ("0.00387","0.11063","0.60703"))
print("Read-only checks passed")
