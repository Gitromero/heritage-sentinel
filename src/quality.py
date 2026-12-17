#
# quality.py - layered validation pipeline.
#
# record level: gate 1 is the Lab 4 logic gate (reject), gate 2 is the
# likelihood threshold (quarantine). batch level: chi-square drift checks
#
import json
import sys
from collections import Counter

from validate import validate
from report_model import ReportModel, calibrate
from prob import chi_square

# chi-square critical values at p = 0.001: df = 4 (five materials), df = 2 (three severities)
CHI2_CRIT_001 = {4: 18.467, 2: 13.816}


def load(path):
    with open(path) as f:
        return [json.loads(l) for l in f]


# gate 1: schema + logic (Lab 4). gate 2: statistical plausibility.
# returns (verdict, detail) where verdict is accept / quarantine / reject
def classify(report, model, threshold):
    ok, reasons, _ = validate(report)
    if not ok:
        return "reject", reasons
    ll = model.log_likelihood(report)
    if ll < threshold:
        return "quarantine", [f"improbable: log-likelihood {ll:.2f} < threshold {threshold:.2f}"]
    return "accept", []


# batch-level check. returns {check_name: (statistic, critical_value, drifted)}
def batch_drift(reports, model):
    mat = Counter(r["material"] for r in reports)
    s = chi_square(mat, model.p_material)
    sev = Counter(r["severity"] for r in reports)
    t = chi_square(sev, model.p_severity_mix)
    return {"material_mix": (round(s, 2), CHI2_CRIT_001[4], s > CHI2_CRIT_001[4]),
            "severity_mix": (round(t, 2), CHI2_CRIT_001[2], t > CHI2_CRIT_001[2])}


def run(batch_path, reference_path="data/reference.jsonl", q=0.02):
    ref = load(reference_path)
    model = ReportModel(ref)
    threshold = calibrate(model, ref, q)
    verdicts, passed, summary = {}, [], Counter()
    for r in load(batch_path):
        v, detail = classify(r, model, threshold)
        verdicts[r.get("id")] = (v, detail)
        summary[v] += 1
        if v != "reject":
            passed.append(r)
    return {"summary": dict(summary), "drift": batch_drift(passed, model),
            "verdicts": verdicts, "threshold": round(threshold, 2)}


def main(batch_path, log_path=None):
    res = run(batch_path)
    log_path = log_path or batch_path.replace(".jsonl", ".quality.log.jsonl")
    with open(log_path, "w") as log:
        for rid, (verdict, detail) in res["verdicts"].items():
            if verdict != "accept":
                log.write(json.dumps({"id": rid, "verdict": verdict, "detail": detail}) + "\n")
    print(json.dumps({k: res[k] for k in ("summary", "drift", "threshold")}))


if __name__ == "__main__":
    main(*sys.argv[1:])
