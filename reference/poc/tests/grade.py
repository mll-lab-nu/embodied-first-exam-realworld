"""Verifier (network none): transcribes the shim's final.json, as the standard grader does, plus the hardware fields."""
import json, os, sys
D = sys.argv[1] if len(sys.argv) > 1 else "/data"
try:
    d = json.load(open(f"{D}/final.json"))
except Exception as e:  # noqa: BLE001
    print(json.dumps({"success": 0, "infra_error": 1, "missing_log": 1, "why": repr(e)})); sys.exit(0)
reason = str(d.get("reason") or "")
verdict = d.get("graded_by") == "live" and bool(d.get("finalized"))
infra = bool(d.get("infra_error")) or reason.startswith(("instance_mismatch", "resume_failed", "bridge_unreachable")) \
    or reason in ("sim_crashed", "estop_external") or not verdict
out = {"success": int(bool(d.get("success")) and verdict and not infra), "infra_error": int(infra), "reason": reason,
       "success_checker": int(bool(d.get("success_checker"))), "operator_verdict": d.get("operator_verdict"),
       "verdict_source": d.get("verdict_source"), "stop_cause": d.get("stop_cause"), "resumes": d.get("resumes", 0),
       "resume_max_tcp_dev_m": d.get("resume_max_tcp_dev_m"), "control_steps": d.get("control_steps"), "calls": d.get("calls"),
       "assisted": int(bool(d.get("assisted"))), "unassisted_success": int(bool(d.get("unassisted_success"))) if not infra else 0,
       "n_interventions": d.get("n_interventions", 0), "n_hint": d.get("n_hint", 0), "n_pause": d.get("n_pause", 0),
       "paused_s": d.get("paused_s", 0)}
print(json.dumps(out))
