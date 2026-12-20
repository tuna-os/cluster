#!/usr/bin/env python3
"""sched-opt: measured, report-only scheduling optimizer for the tuna-os k3s CI cluster.

  schedopt.py report     fit the model, validate against today, search configs,
                         write ~/.local/state/hive-lite/sched-opt.md (+ .json)
  schedopt.py render DIR write the recommended queues.yaml / placement into a
                         tuna-os/cluster checkout at DIR (for the draft PR)

Objective: frequency-weighted p90 of "PR push -> all required PaC checks
complete" (queue + run) per repository, required checks from each repo's
ruleset. Hard constraints: etcd WAL fsync risk, node IO PSI some avg60 <= 30%,
disk >= 15% free, CPU requests <= allocatable, no PaC concurrency_limit.
Read-only on the cluster.
"""
import collections
import copy
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data  # noqa: E402
import model as mdl  # noqa: E402
from data import P, iso, pct  # noqa: E402
from sim import Sim, CANCEL  # noqa: E402

OUT_MD = os.path.join(data.STATE, "sched-opt.md")
OUT_JSON = os.path.join(data.STATE, "sched-opt.json")
LIMITS = {"psi": 30.0, "free": 0.15}
# The IO side of the model is days old: predicted PSI and etcd-disk demand must stay
# 15% inside their limits until the sampler has a week of data.
SAFETY = 0.85
KUEUE_LIVE = P("2026-12-20T01:09:00Z")   # pac-tuna-os opted into Kueue (#15)
LOGS = []


def log(msg):
    LOGS.append(msg)
    print(msg, file=sys.stderr)


# --------------------------------------------------------------- configs ---

BASE_QUOTA = {"cluster": 2, "gtk-office-suite": 3, "hive-lite": 2, "installer": 6, "spindle": 2,
              "tuna-desktop": 3, "tunaos": 8, "tunaos-packages": 3, "other": 2, "manual": 4}
CACHE_REPOS = {"gtk-office-suite": "karnataka", "hive-lite": "karnataka", "installer": "bihar", "spindle": "bihar",
               "tuna-desktop": "karnataka", "tunaos": "karnataka", "tunaos-packages": "karnataka"}


def cfg_of(**kw):
    c = {"global": 16, "quota": dict(BASE_QUOTA), "cache": dict(CACHE_REPOS), "pref": {},
         "utah": {"pin": "bihar", "cap": None}, "rightsize": False}
    for k, v in kw.items():
        c[k] = v
    return c


def actual_timeline():
    """Today's configs as they were applied (tuna-os/cluster merge times, UTC)."""
    q0 = dict(BASE_QUOTA, installer=1, tunaos=1, **{"tuna-desktop": 2, "tunaos-packages": 2})
    nokueue = cfg_of()
    nokueue["global"] = None
    nokueue["quota"] = {k: None for k in BASE_QUOTA}
    nokueue["cache"]["tuna-desktop"] = "bihar"
    nokueue["cache"]["tunaos"] = "bihar"
    nokueue["utah"]["pin"] = "either"
    tl = [(0, nokueue)]

    def step(t, **ch):
        c = copy.deepcopy(tl[-1][1])
        for k, v in ch.items():
            if k == "quota":
                c["quota"].update(v)
            elif k == "cache":
                c["cache"].update(v)
            elif k == "utah":
                c["utah"].update(v)
            else:
                c[k] = v
        tl.append((t, c))
    step(KUEUE_LIVE, **{"global": 16}, quota=q0)
    step(P("2026-12-20T03:42:28Z"), quota={"installer": 6, "tuna-desktop": 3, "tunaos": 4, "tunaos-packages": 3})
    step(P("2026-12-20T08:19:34Z"), quota={"tunaos": 8})
    step(P("2026-12-20T09:20:06Z"), quota={"tuna-desktop": 6})
    step(P("2026-12-20T13:04:53Z"), utah={"pin": "bihar"})
    step(P("2026-12-20T13:54:04Z"), cache={"tuna-desktop": "karnataka"})
    step(P("2026-12-20T15:25:37Z"), quota={"tuna-desktop": 3})
    step(P("2026-12-20T16:35:52Z"), cache={"tunaos": "karnataka"})   # tuna-os/cluster#34
    return tl


def node_info():
    nodes = data.kget("get", "nodes")["items"]
    alloc = {n["metadata"]["name"]: data.cpu(n["status"]["allocatable"]["cpu"]) for n in nodes}
    bg = collections.Counter()
    for p in data.kget("get", "pods", "-A", "--field-selector=status.phase=Running")["items"]:
        ns = p["metadata"]["namespace"]
        if ns in ("pac-tuna-os", "default-tenant") and "tekton.dev/taskRun" in p["metadata"].get("labels", {}):
            continue
        n = p["spec"].get("nodeName")
        bg[n] += sum(data.cpu((c.get("resources") or {}).get("requests", {}).get("cpu")) for c in p["spec"]["containers"])
    return {"alloc": {n: alloc.get(n, 0) for n in data.NODES}, "bg_req": {n: bg[n] for n in data.NODES}}


# ------------------------------------------------------------- metrics ---

def groups(runs, required, t0, t1, event="pull_request", keep_cancelled=False):
    """PR push events: pull_request runs of one PR created within 3 min of each other.
    event="push": merge-queue / main pushes, grouped by creation time per repo."""
    by = collections.defaultdict(list)
    for r in runs:
        if r["ns"] == "pac" and r["event"] == event and r["repo"] in required and t0 <= r["created"] < t1:
            by[(r["repo"], r["pr"] if event == "pull_request" else None)].append(r)
    out = []
    for (repo, pr), rs in by.items():
        rs.sort(key=lambda r: r["created"])
        cur = []
        for r in rs:
            if cur and r["created"] - cur[0]["created"] > 180:
                out.append((repo, cur))
                cur = []
            cur.append(r)
        if cur:
            out.append((repo, cur))
    res = []
    for repo, rs in out:
        req = [r for r in rs if r["pipeline"] in required[repo]]
        if {r["pipeline"] for r in req} != set(required[repo]):
            continue
        if not keep_cancelled and any(r["reason"] in CANCEL for r in req):
            continue  # superseded by a newer push
        res.append((repo, req))
    return res


def latency(group, sim_done=None, horizon=None):
    t0 = min(r["created"] for r in group)
    ends = []
    for r in group:
        e = sim_done.get(r["uid"]) if sim_done is not None else r["done"]
        if e is None:
            if horizon is None:
                return None
            e = horizon  # censored: still running at the end of the replay
        ends.append(e)
    return (max(ends) - t0) / 60


def objective(gs, sim_done, horizon):
    per = collections.defaultdict(list)
    for repo, g in gs:
        v = latency(g, sim_done, horizon)
        if v is not None:
            per[repo].append(v)
    res = {repo: {"n": len(v), "p90": pct(v, 0.9), "p50": pct(v, 0.5), "mean": sum(v) / len(v)} for repo, v in per.items()}
    tot = sum(x["n"] for x in res.values())
    w = sum(x["n"] * x["p90"] for x in res.values()) / tot if tot else None
    return w, res


HIVE_CAP = {"tunaos": 3, "tuna-desktop": 10}   # ~/.config/hive-lite/school/hive.toml max_open_prs_repo
HIVE_CAP_DEFAULT = 5


def hive_caps():
    caps = dict(HIVE_CAP)
    try:
        txt = open(os.path.expanduser("~/.config/hive-lite/school/hive.toml")).read()
        dflt = int(re.search(r"^\s*max_open_prs\s*=\s*(\d+)", txt, re.M).group(1))
        for name, n in re.findall(r'"tuna-os/([^"]+)"\s*=\s*(\d+)', re.search(r"max_open_prs_repo\s*=\s*\{([^}]*)\}", txt).group(1)):
            caps[name.lower()] = int(n)
        return caps, dflt
    except (OSError, AttributeError, ValueError):
        return caps, HIVE_CAP_DEFAULT


class Throughput:
    """PR/hour = sum over repos of min(work supply, open-PR cap / mean PR cycle time).

    Cycle time W = non-CI time (review, agent rework, waiting) + pushes/PR x PR-check latency
    + for merge-queue repos (1 + ejection rate) x merge-queue check latency. The non-CI part is
    calibrated per repo so that today's measured CI latencies reproduce today's measured
    bot-PR lifetime; a config then changes only the CI part. Repos without PaC checks keep
    their measured rate."""

    def __init__(self, runs, required, t0, t1):
        self.caps, self.dflt = hive_caps()
        self.req = required
        self.hours = (t1 - t0) / 3600
        per, per_repo = data.merged_log_per_hour()
        hrs = sorted(per)[-int(self.hours):]
        self.log_rate = sum(per[h] for h in hrs) / max(1, len(hrs))
        self.log_median = pct([per[h] for h in hrs], 0.5)
        self.log_peak = max([per[h] for h in hrs] or [0])
        self.repo = {}
        pr_g = groups(runs, required, t0, t1, keep_cancelled=True)
        push_g = groups(runs, required, t0, t1, event="push")
        for repo in required:
            prs = [p for p in data.gh_pulls(repo) if p["bot"]]
            merged = [p for p in prs if p["merged"] and t0 <= p["merged"] < t1]
            life = [(p["merged"] - p["created"]) / 60 for p in merged]
            n_pr_groups = sum(1 for rp, _ in pr_g if rp == repo)
            pushes = n_pr_groups / max(1, len(merged)) if merged else 1.0
            pg = [g for rp, g in push_g if rp == repo]
            eject = (sum(1 for g in pg if any(r["reason"] not in ("Succeeded",) for r in g)) / len(pg)) if pg else 0.0
            ci_pr = [latency(g) for rp, g in groups(runs, required, t0, t1) if rp == repo]
            ci_pr = [x for x in ci_pr if x is not None]
            ci_mq = [x for x in (latency(g) for g in pg) if x is not None]
            mq = repo in data.MERGE_QUEUE
            ci_obs = pushes * (statistics_mean(ci_pr) or 0) + (mq and (1 + eject) * (statistics_mean(ci_mq) or 0) or 0)
            W = statistics_mean(life)
            cap = self.caps.get(repo, self.dflt)
            open_now = sum(1 for p in prs if not p["closed"])
            self.repo[repo] = {"merged": len(merged), "rate_obs": len(merged) / self.hours, "W_obs": W,
                               "pushes": pushes, "eject": eject, "mq": mq, "ci_obs": ci_obs,
                               "non_ci": max(0.0, (W or 0) - ci_obs), "cap": cap, "open_now": open_now,
                               "capped": open_now >= cap,
                               "supply": sum(1 for p in prs if t0 <= p["created"] < t1) / self.hours}
        self.other = max(0.0, self.log_rate - sum(v["rate_obs"] for k, v in self.repo.items()
                                                  if k not in data.MERGE_QUEUE))

    def predict(self, per_pr, per_push):
        out, tot = {}, self.other
        for repo, v in self.repo.items():
            if not v["W_obs"]:
                out[repo] = v["rate_obs"]
                tot += out[repo]
                continue
            ci = v["pushes"] * per_pr.get(repo, {}).get("mean", 0)
            if v["mq"]:
                ci += (1 + v["eject"]) * per_push.get(repo, {}).get("mean", 0)
            W = v["non_ci"] + ci
            little = v["cap"] / (W / 60) if W > 0 else v["rate_obs"]
            # calibrate Little's law to the measured rate (not every repo sits at its cap)
            little_obs = v["cap"] / (v["W_obs"] / 60)
            x = v["rate_obs"] * little / little_obs if v["capped"] else min(v["supply"], little)
            out[repo] = x
            tot += x
        return tot, out


def statistics_mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def constraints(m, series, cfg, free_now, cache_used):
    out = {}
    for n in m["nodes"]:
        psi = [mdl.psi_of(m, n, max(s["L"][(n, c)] for c in m["devs"][n])) for s in series]
        out["psi_%s" % n] = (pct(psi, 0.99) or 0.0, LIMITS["psi"] * SAFETY)
    etcd_node, etcd_cls = data.ETCD_DEV_TIMELINE[-1][1]
    Le = [s["L"][(etcd_node, etcd_cls)] for s in series]
    out["etcd"] = (pct(Le, 0.99) or 0.0, (m["etcd_level"] or 1.0) * SAFETY)
    for n in m["nodes"]:
        total, avail = free_now.get(n, (1, 1))
        delta = 0.0
        for repo, node in cfg["cache"].items():
            cur = CACHE_REPOS.get(repo)
            if node != cur:
                gib = cache_used.get(repo, 0.0)
                if node == n:
                    delta -= gib * 2**30
                elif cur == n:
                    delta += gib * 2**30
        ws = max([s["ws"][n] for s in series] or [0]) * 2**30
        out["free_%s" % n] = ((avail + delta - ws) / total, LIMITS["free"])
        out["cpu_%s" % n] = (max([s["req"][n] for s in series] or [0]) / (m["alloc"][n] - m["bg_req"][n]), 1.0)
    return out


def violation(cons, base=None):
    """Sum of relative constraint breaches. With base (today's config), a constraint today
    already breaches only counts where a config makes it worse (Pareto rule)."""
    v = 0.0
    for k, (val, lim) in cons.items():
        if base is not None:
            b = base[k][0]
            lim = min(lim, b) if k.startswith("free") else max(lim, b)
        if k.startswith("free"):
            v += max(0.0, (lim - val) / lim)
        else:
            v += max(0.0, (val - lim) / lim)
    return v


def simulate(m, runs, timeline, t0, t1, record=False, bg_series=None):
    arr, series = Sim(m, runs, timeline, t0, t1, record, bg_series).run()
    done = {a.r["uid"]: a.done for a in arr if a.state == "done" and a.why != "cancelled"}
    admit = {a.r["uid"]: a.admit for a in arr}
    return done, admit, series, arr


# ------------------------------------------------------------ validation ---

def validate(m, runs, required, t0, t1):
    tl = actual_timeline()
    done, admit, series, arr = simulate(m, runs, tl, t0, t1, record=True, bg_series=m["bg_series"])
    pac = [r for r in runs if r["ns"] == "pac" and t0 <= r["created"] < t1]
    aq = [(r["admit"] - r["created"]) / 60 for r in pac if r["admit"]]
    sq = [(admit[r["uid"]] - r["created"]) / 60 for r in pac if r["admit"] and admit.get(r["uid"])]
    # pod queue (TaskRun created -> first step) for comparison with pac-stats
    apq, spq = [], []
    for r in pac:
        for tk in r["tasks"]:
            if tk.get("first"):
                apq.append((tk["first"] - tk["created"]) / 60)
        for (_, created, start, _, _) in r.get("_sim_tasks", []):
            spq.append((start - created) / 60)
    gs = groups(runs, required, t0, t1)
    act = collections.defaultdict(list)
    prd = collections.defaultdict(list)
    for repo, g in gs:
        a = latency(g)
        if a is None:
            continue
        p = latency(g, done, t1 + 6 * 3600)
        act[repo].append(a)
        prd[repo].append(p)
    per = {}
    for repo in act:
        per[repo] = {"n": len(act[repo]), "act_p90": pct(act[repo], 0.9), "sim_p90": pct(prd[repo], 0.9)}
    errs = [abs(v["sim_p90"] - v["act_p90"]) for v in per.values()]
    rel = [abs(v["sim_p90"] - v["act_p90"]) / v["act_p90"] for v in per.values() if v["act_p90"]]
    tot = sum(v["n"] for v in per.values())
    wa = sum(v["n"] * v["act_p90"] for v in per.values()) / tot if tot else None
    ws = sum(v["n"] * v["sim_p90"] for v in per.values()) / tot if tot else None
    for r in runs:
        r.pop("_sim_tasks", None)
    return {"window": (iso(t0), iso(t1)), "runs": len(pac),
            "kueue_q": {"act_p50": pct(aq, .5), "act_p90": pct(aq, .9), "sim_p50": pct(sq, .5), "sim_p90": pct(sq, .9)},
            "pod_q": {"act_p90": pct(apq, .9), "sim_p90": pct(spq, .9)},
            "per_repo": per, "mae_p90_min": sum(errs) / len(errs) if errs else None,
            "mape_p90": sum(rel) / len(rel) if rel else None, "weighted": {"act": wa, "sim": ws}}


# ------------------------------------------------------------- optimizer ---

def descend(best, moves, current, ev, better, start, budget_s):
    for it in range(3):
        improved = False
        for kind, k, vals in moves:
            if time.time() - start > budget_s:
                return best
            for v in vals:
                c = copy.deepcopy(best["cfg"])
                if kind == "quota":
                    c["quota"][k] = v
                elif kind == "global":
                    c["global"] = v
                elif kind == "cache":
                    c["cache"][k] = v
                    if sum(c["cache"][x] != current["cache"][x] for x in c["cache"]) > 1:
                        continue
                elif kind == "pref":
                    if v is None:
                        c["pref"].pop(k, None)
                    else:
                        c["pref"][k] = v
                elif kind == "utah_pin":
                    c["utah"]["pin"] = v
                elif kind == "utah_cap":
                    c["utah"]["cap"] = v
                elif kind == "rightsize":
                    c["rightsize"] = v
                r = ev(c)
                if better(r, best) and (r["viol"] < best["viol"] - 1e-3 or r["prh"] > best["prh"] + 0.05
                                        or (r["obj"] or 1e9) < (best["obj"] or 1e9) - 0.25):
                    best = r
                    improved = True
        if not improved:
            break
    return best


def search(m, runs, required, t0, t1, current, free_now, cache_used, budget_s=900, tp=None):
    gs = groups(runs, required, t0, t1)
    gpush = groups(runs, required, t0, t1, event="push")
    horizon = t1 + 6 * 3600
    seen = {}
    base_cons = []

    def ev(cfg):
        k = json.dumps(cfg, sort_keys=True)
        if k in seen:
            return seen[k]
        done, _, series, _ = simulate(m, runs, [(0, cfg)], t0, t1)
        w, per = objective(gs, done, horizon)
        _, per_push = objective(gpush, done, horizon)
        prh, prh_repo = tp.predict(per, per_push)
        cons = constraints(m, series, cfg, free_now, cache_used)
        res = {"cfg": cfg, "obj": w, "per": per, "per_push": per_push, "prh": prh, "prh_repo": prh_repo,
               "cons": cons, "viol_abs": violation(cons),
               "viol": violation(cons, base_cons[0]) if base_cons else 0.0}
        seen[k] = res
        return res

    def better(a, b):
        # constraints first, then predicted PR/hour (0.05/h resolution), then weighted p90
        return (round(a["viol"], 3), -round(a["prh"] / 0.05), a["obj"] or 1e9) < \
               (round(b["viol"], 3), -round(b["prh"] / 0.05), b["obj"] or 1e9)

    # Trust region: the simulator is validated near today's operating point, so one
    # cycle moves each quota by at most 2, the global cap by at most 4, and at most
    # one cache PVC; the 6-hourly loop re-measures before the next step.
    moves = []
    for repo in list(BASE_QUOTA):
        c0 = current["quota"][repo]
        moves.append(("quota", repo, sorted({max(1, c0 + d) for d in (-2, -1, 0, 1, 2)})))
    moves.append(("global", None, [current["global"] + d for d in (-4, 0, 4)]))
    for repo in CACHE_REPOS:
        moves.append(("cache", repo, ["karnataka", "bihar"]))
    moves.append(("pref", "cluster-validate", [None, "karnataka", "bihar"]))
    moves.append(("utah_pin", None, ["bihar", "karnataka", "either"]))
    moves.append(("utah_cap", None, [None, 2, 4, 6, 8, 12]))
    moves.append(("rightsize", None, [False, True]))
    start = time.time()
    cur = ev(current)
    base_cons.append(cur["cons"])
    seen.clear()
    cur = ev(current)
    # Multi-start: greedy coordinate search from today's config and from each single
    # structural move (one cache PVC moved, utah-packages admitted through Kueue), so a
    # repo is not starved just because the first feasible move found was a throttle.
    seeds = [copy.deepcopy(current)]
    for repo in CACHE_REPOS:
        c = copy.deepcopy(current)
        c["cache"][repo] = "bihar" if current["cache"][repo] == "karnataka" else "karnataka"
        seeds.append(c)
    for cap in (2, 4):
        c = copy.deepcopy(current)
        c["utah"]["cap"] = cap
        seeds.append(c)
    best = cur
    for seed in seeds:
        b = descend(ev(seed), moves, current, ev, better, start, budget_s)
        if better(b, best):
            best = b
    log("search (Pareto: no constraint worse than today): %d configs, %.2f PR/h, p90 %.1f min"
        % (len(seen), best["prh"], best["obj"] or -1))

    # Strictly feasible alternative: every constraint inside its limit, whatever it costs.
    def absolute(res):
        return dict(res, viol=res["viol_abs"])
    strict = absolute(cur)
    for seed in seeds:
        b = descend(absolute(ev(seed)), moves, current, lambda c: absolute(ev(c)), better, start, budget_s * 2)
        if better(b, strict):
            strict = b
    log("search (strict limits): %d configs, breach %.3f, %.2f PR/h, p90 %.1f min"
        % (len(seen), strict["viol"], strict["prh"], strict["obj"] or -1))
    return cur, best, strict, len(seen)


# ---------------------------------------------------------------- report ---

def fmt(v, f="%.1f"):
    return "-" if v is None else f % v


def diff_cfg(a, b):
    out = []
    if a["global"] != b["global"]:
        out.append("global cap %s -> %s" % (a["global"], b["global"]))
    for k in sorted(set(a["quota"]) | set(b["quota"])):
        if a["quota"].get(k) != b["quota"].get(k):
            out.append("pac-repo-%s nominalQuota %s -> %s" % (k, a["quota"].get(k), b["quota"].get(k)))
    for k in sorted(b["cache"]):
        if a["cache"].get(k) != b["cache"].get(k):
            out.append("%s cache PVC %s -> %s" % (k, a["cache"].get(k), b["cache"][k]))
    for k in sorted(set(a["pref"]) | set(b["pref"])):
        if a["pref"].get(k) != b["pref"].get(k):
            out.append("%s node preference %s -> %s" % (k, a["pref"].get(k) or "either", b["pref"].get(k) or "either"))
    if a["utah"] != b["utah"]:
        out.append("utah-packages pin %s -> %s, Kueue cap %s -> %s" % (a["utah"]["pin"], b["utah"]["pin"],
                                                                     a["utah"]["cap"] or "none (not admitted)",
                                                                     b["utah"]["cap"] or "none (not admitted)"))
    if a["rightsize"] != b["rightsize"]:
        out.append("per-step CPU requests: %s -> %s" % ("as declared" if not a["rightsize"] else "right-sized",
                                                        "right-sized (p95 used x1.2)" if b["rightsize"] else "as declared"))
    return out


def offered_load(runs, t0, t1):
    tot = collections.Counter()
    hourly = collections.defaultdict(collections.Counter)
    for r in runs:
        if r["ns"] == "pac" and r["admit"] and r["done"] and t0 <= r["created"] < t1:
            d = r["done"] - r["admit"]
            tot[r["repo"]] += d
            hourly[r["repo"]][int(r["admit"] // 3600)] += d
    return {k: (v / (t1 - t0), max(hourly[k].values()) / 3600) for k, v in tot.items()}


def cons_table(cur, best):
    rows = ["| constraint | limit | current | recommended |", "|---|---|---|---|"]
    names = {"etcd": "etcd-disk demand p99 (x capacity; crash level)", "psi_karnataka": "karnataka IO PSI some p99 %",
             "psi_bihar": "bihar IO PSI some p99 %", "free_karnataka": "karnataka /var min free",
             "free_bihar": "bihar /var min free", "cpu_karnataka": "karnataka CPU requests / allocatable",
             "cpu_bihar": "bihar CPU requests / allocatable"}
    for k in ["etcd", "psi_karnataka", "psi_bihar", "free_karnataka", "free_bihar", "cpu_karnataka", "cpu_bihar"]:
        lim = cur["cons"][k][1]
        f = "%.0f%%" if k.startswith("free") else "%.2f"
        mul = 100 if k.startswith("free") else 1
        rows.append("| %s | %s | %s | %s |" % (names[k], ("≥ " if k.startswith("free") else "≤ ") + f % (lim * mul),
                                             f % (cur["cons"][k][0] * mul), f % (best["cons"][k][0] * mul)))
    return rows


def profiles_md(m, runs, t0, t1):
    arr = data.arrivals_by_hour(runs, t0, t1)
    rows = ["| pipeline | runs/day | peak hour (UTC, runs/h) | node: p50 / p90 min | CPU used (cores, p95) | IO MB/s (karnataka root/scratch, bihar) | cache |",
            "|---|---|---|---|---|---|---|"]
    durs = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in runs:
        if r["done"] and r["admit"] and r["reason"] == "Succeeded" and t0 - 86400 <= r["created"] < t1:
            n = next((t["node"] for t in r["tasks"] if t.get("node")), None)
            if n:
                durs[data.norm_pipeline(r)][n].append((r["done"] - r["admit"]) / 60)
    cache = {"utah-packages": "konflux-build-cache-scratch (bihar)"}
    for p, hours in sorted(arr.items(), key=lambda x: -sum(x[1]))[:16]:
        day = sum(hours)
        if day < 1:
            continue
        pk = max(range(24), key=lambda h: hours[h])
        d = "; ".join("%s %s/%s (n=%d)" % (n, fmt(pct(v, .5)), fmt(pct(v, .9)), len(v)) for n, v in sorted(durs[p].items()))
        ks = [k for k in m["bytask"] if k.startswith(p + "/")]
        cores = pct([c for k in ks for c in m["bytask"][k].get("iv", [])], 0.95)
        io = []
        for nc in ("karnataka:root", "karnataka:scratch", "bihar:root"):
            v = sum(mdl.med(m["bytask"][k]["bps"].get(nc, []), 0) for k in ks)
            io.append("%.1f" % (v / 1e6) if any(nc in m["bytask"][k]["bps"] for k in ks) else "-")
        repo = next((r["repo"] for r in runs if data.norm_pipeline(r) == p), "?")
        rows.append("| %s | %.0f | %02d (%.1f) | %s | %s | %s | %s |" % (
            p, day, pk, hours[pk], d or "-", fmt(cores, "%.2f"), " / ".join(io),
            cache.get(p) or ("%s-cache (%s)" % (repo, CACHE_REPOS[repo]) if repo in CACHE_REPOS else "none")))
    return rows


def cmd_report():
    t_start = time.time()
    runs = data.load_runs()
    io = data.load_io()
    headroom = data.load_headroom()
    fsync = data.load_fsync_events()
    required = data.required_checks()
    ni = node_info()
    log("history: %d runs (%s .. %s), %d IO samples, %d headroom points, %d bad etcd minutes"
        % (len(runs), iso(runs[0]["created"]), iso(runs[-1]["created"]), len(io[2]), len(headroom), len(fsync["bad_minutes"])))
    m = mdl.build(runs, io, headroom, fsync, ni, log)

    now = max(r["created"] for r in runs)
    # Validation: today since Kueue went live, with today's configs as applied.
    v0 = max(KUEUE_LIVE, now - 86400)
    val = validate(m, runs, required, v0, now)
    log("validation: weighted p90 actual %s sim %s; MAE %s min, MAPE %s"
        % (fmt(val["weighted"]["act"]), fmt(val["weighted"]["sim"]), fmt(val["mae_p90_min"]),
           fmt((val["mape_p90"] or 0) * 100, "%.0f%%")))

    # Optimization over the last 24 h of arrivals.
    t0 = now - 86400
    free_now = latest_free()
    cache_used = cache_usage()
    current = actual_timeline()[-1][1]
    tp = Throughput(runs, required, t0, now)
    cur, best, strict, nconf = search(m, runs, required, t0, now, current, free_now, cache_used, tp=tp,
                              budget_s=float(os.environ.get("SCHEDOPT_BUDGET", 600)))

    js = {"generated": iso(time.time()), "validation": val, "current": strip(cur), "recommended": strip(best),
          "strict": strip(strict), "strict_changes": diff_cfg(cur["cfg"], strict["cfg"]),
          "changes": diff_cfg(cur["cfg"], best["cfg"]), "configs_evaluated": nconf,
          "fit": m["fit"], "psimap": m["psimap"], "etcd_level": m["etcd_level"], "io_check": m["io_check"],
          "rightsize": m["rs_info"], "log": LOGS}
    data.jsave(OUT_JSON, js)
    js["throughput"] = {"log_rate": tp.log_rate, "log_median": tp.log_median, "log_peak": tp.log_peak,
                        "other": tp.other, "repos": tp.repo}
    data.jsave(OUT_JSON, js)
    write_md(m, runs, val, cur, best, nconf, required, t0, now, time.time() - t_start, io, tp, strict)
    print(OUT_MD)


def strip(res):
    return {"viol_abs": res.get("viol_abs"), "cfg": res["cfg"], "obj": res["obj"], "per": res["per"], "prh": res["prh"], "prh_repo": res["prh_repo"],
            "cons": {k: list(v) for k, v in res["cons"].items()}, "viol": res["viol"]}


def latest_free():
    out = {}
    try:
        with open(os.path.join(data.STATE, "sched-io.jsonl"), "rb") as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - 200000))
            last = f.read().decode(errors="ignore").splitlines()[-1]
        s = json.loads(last)
        for n, nd in s["nodes"].items():
            v = nd["fs"].get("/var")
            if v:
                out[n] = (v[0], v[1])
    except (OSError, ValueError, IndexError):
        pass
    return out


def cache_usage():
    """GiB that moves with each repo's cache: the claim sizes (kubelet reports a local PV's
    usage as its whole filesystem's, so claim size is the honest upper bound)."""
    pvcs = data.jload(os.path.join(data.CICOST, "cluster.json"), {}).get("pvcs", {})
    names = {"gtk-office-suite": ["gtk-office-suite-cache"], "hive-lite": ["go-cache"],
             "installer": ["installer-ci-cache", "installer-flatpak-cache"], "spindle": ["spindle-ci-cache"],
             "tuna-desktop": ["tuna-desktop-cache"], "tunaos-packages": ["tunaos-packages-cache"],
             # the required tunaos pipelines mount only tunaos-ci-cache; the image cache and
             # nix store belong to the manual tunaos-pr-images runs and stay where they are
             "tunaos": ["tunaos-ci-cache"]}
    return {repo: sum((pvcs.get(p) or {}).get("gib", 0) for p in ps) for repo, ps in names.items()}


def write_md(m, runs, val, cur, best, nconf, required, t0, t1, secs, io, tp, strict):
    L = []
    a = L.append
    a("# sched-opt — CI scheduling recommendations (report-only)")
    a("")
    a("Generated %s from %s .. %s (%d configs simulated in %.0f s). Nothing is applied automatically."
      % (iso(time.time()), iso(t0), iso(t1), nconf, secs))
    a("")
    a("## Recommendation")
    a("")
    ch = diff_cfg(cur["cfg"], best["cfg"])
    if ch:
        for c in ch:
            a("- " + c)
    else:
        a("- keep the current configuration (no change beats it within the constraints)")
    a("")
    a("**Objective: predicted merged PRs per hour across tuna-os** — current config **%.2f PR/h**, recommended **%.2f PR/h** "
      "(measured last 24 h: mean %.1f, median %.0f, peak %d PR/h from hive-lite `: merged PR` lines; merge-queue repos "
      "counted from GitHub). CI model inside it: frequency-weighted p90 of PR push -> all required PaC checks, "
      "current **%s min**, recommended **%s min**."
      % (cur["prh"], best["prh"], tp.log_rate, tp.log_median or 0, tp.log_peak, fmt(cur["obj"]), fmt(best["obj"])))
    a("")
    a("| repo | hive cap | bot PRs open | merged/24 h | mean PR lifetime (min) | CI part now (pushes x check + MQ) | MQ ejection | PR/h current | PR/h recommended |")
    a("|---|---|---|---|---|---|---|---|---|")
    for repo, v in sorted(tp.repo.items()):
        a("| %s | %d | %d%s | %d | %s | %s (%.1f x) | %s | %.2f | %.2f |" % (
            repo, v["cap"], v["open_now"], " (at cap)" if v["capped"] else "", v["merged"], fmt(v["W_obs"], "%.0f"),
            fmt(v["ci_obs"], "%.0f"), v["pushes"], ("%.0f%%" % (100 * v["eject"])) if v["mq"] else "no MQ",
            cur["prh_repo"].get(repo, 0), best["prh_repo"].get(repo, 0)))
    a("| other repos (no PaC checks) | | | | | | | %.2f | %.2f |" % (tp.other, tp.other))
    a("")
    a("PR/h = sum over repos of min(work supply, open-PR cap / mean PR cycle time). The non-CI share of each repo's "
      "cycle time is calibrated to today's measured lifetime, so a config changes only the CI share; repos at their hive "
      "cap scale with Little's law, the others stay supply-bound.")
    a("")
    load = offered_load(runs, t0, t1)
    a("| repo | PR pushes (24 h) | required PaC checks | offered load (busy slots, mean / peak hour) | quota now -> rec | current p90 | recommended p90 |")
    a("|---|---|---|---|---|---|---|")
    for repo in sorted(required):
        c, b = cur["per"].get(repo, {}), best["per"].get(repo, {})
        lo = load.get(repo, (0, 0))
        a("| %s | %s | %s | %.1f / %.1f | %s -> %s | %s | %s |" % (
            repo, c.get("n", 0), ", ".join(required[repo]), lo[0], lo[1], cur["cfg"]["quota"].get(repo),
            best["cfg"]["quota"].get(repo), fmt(c.get("p90")), fmt(b.get("p90"))))
    a("")
    a("Offered load = run-minutes (admit -> done, all events incl. push and retests) per minute: a repo whose "
      "peak-hour load exceeds its quota queues; Little's law, no model involved.")
    a("")
    a("### Constraint margins (predicted over the replayed day)")
    a("")
    L.extend(cons_table(cur, best))
    a("")
    breached = [k for k, (v, lim) in cur["cons"].items() if (v < lim if k.startswith("free") else v > lim)]
    a("Rule: the recommendation may not make any constraint worse than today's config does; constraints today's "
      "config already breaches (%s) are shown, not solved, by it." % (", ".join(breached) or "none"))
    a("")
    a("### Strictly feasible alternative (every constraint inside its limit)")
    a("")
    sc = diff_cfg(cur["cfg"], strict["cfg"])
    for c in sc or ["(same as current)"]:
        a("- " + c)
    a("")
    a("Predicted %.2f PR/h (current %.2f), weighted p90 %s min, remaining breach %.2f. Per repo p90: %s."
      % (strict["prh"], cur["prh"], fmt(strict["obj"]), strict["viol"],
         ", ".join("%s %s" % (k, fmt(v.get("p90"))) for k, v in sorted(strict["per"].items()))))
    a("")
    a("`concurrency_limit` on PaC Repositories: never used (it deadlocks the PaC watcher); the renderer refuses to emit it.")
    a("")
    a("## Simulator validation (today, configs as applied)")
    a("")
    a("Window %s .. %s, %d PaC runs, today's config changes replayed at their merge times." % (val["window"][0], val["window"][1], val["runs"]))
    a("")
    a("| metric | actual | simulated |")
    a("|---|---|---|")
    a("| Kueue queue p50 / p90 (min) | %s / %s | %s / %s |" % (fmt(val["kueue_q"]["act_p50"]), fmt(val["kueue_q"]["act_p90"]),
                                                             fmt(val["kueue_q"]["sim_p50"]), fmt(val["kueue_q"]["sim_p90"])))
    a("| pod queue p90 (TaskRun -> first step, min) | %s | %s |" % (fmt(val["pod_q"]["act_p90"]), fmt(val["pod_q"]["sim_p90"])))
    a("| weighted push->checks p90 (min) | %s | %s |" % (fmt(val["weighted"]["act"]), fmt(val["weighted"]["sim"])))
    for repo, v in sorted(val["per_repo"].items()):
        a("| %s push->checks p90 (n=%d) | %s | %s |" % (repo, v["n"], fmt(v["act_p90"]), fmt(v["sim_p90"])))
    a("")
    a("Per-repo p90 error: MAE **%s min**, MAPE **%s**." % (fmt(val["mae_p90_min"]), fmt((val["mape_p90"] or 0) * 100, "%.0f%%")))
    a("")
    a("## Model fit")
    a("")
    for n, f in m["fit"].items():
        a("- IO stretch %s: duration x (1 + %.1f * max(0, L - %.2f)) from %d finished tasks (log-RMSE %.3f vs %.3f without stretch)"
          % (n, f["gamma"], f["theta"], f["n"], f["rmse_log"] or 0, f["rmse_log_g0"]))
    for n, p in m["psimap"].items():
        a("- PSI map %s: psi = 100*min(1, %.1f*max(0, L-%.2f)), %d points, RMSE %.1f, corr %.2f"
          % (n, p["a"], p["b"], p["n"], p["mae"], p["corr"] or 0))
    a("- etcd crash level: karnataka root demand %.2f x capacity (p10 over slow-fdatasync minutes and the 06:20Z/15:19Z crashes); "
      "etcd now sits on the scratch NVMe, so the check applies to that device" % (m["etcd_level"] or 0))
    if m["io_check"]:
        a("- IO model vs measured device throughput: corr %.2f, MAE %.1f MB/s (mean measured %.1f MB/s, %d device-samples)"
          % (m["io_check"]["corr"] or 0, m["io_check"]["mae_mbs"], m["io_check"]["mean_meas_mbs"], m["io_check"]["n"]))
    a("- node speed: bihar runs a task in %.2fx karnataka's time (CPU, before IO stretch)" % m["speed"]["bihar"])
    a("- IO-measured task types: %d (others use bytes-per-CPU-second prior)" % len(m["measured_types"]))
    a("")
    a("## Profiles (last 24 h arrivals; durations admit -> done, 48 h)")
    a("")
    L.extend(profiles_md(m, runs, t0, t1))
    a("")
    a("## Per-step requests (right-sizing candidates, p95 used x1.2)")
    a("")
    a("| task | declared CPU | p95 used | proposed | mem p95 GiB | source (n) |")
    a("|---|---|---|---|---|---|")
    for k, v in sorted(m["rs_info"].items(), key=lambda x: -(x[1]["cur"] or 0) + (x[1]["new"] or 0))[:20]:
        a("| %s | %s | %s | %s | %s | %s (%d) |" % (k, fmt(v["cur"], "%.2f"), fmt(v["p95"], "%.2f"), fmt(v["new"], "%.2f"),
                                                  fmt(v["mem_p95_gib"], "%.1f"), v["src"], v["n"]))
    a("")
    a("## Fit log")
    a("")
    a("```")
    L.extend(LOGS)
    a("```")
    with open(OUT_MD, "w") as f:
        f.write("\n".join(L) + "\n")


# ---------------------------------------------------------------- render ---

def cmd_render(repo_dir):
    """Write the recommended Kueue and placement changes into a tuna-os/cluster checkout.
    Cache PVC moves and per-step requests are listed in the PR body, not rendered: a cache
    move needs a directory on the target node first, and step requests live in each repo's
    .tekton/. Never emits a PaC concurrency_limit."""
    js = data.jload(OUT_JSON, None)
    if not js:
        sys.exit("run `schedopt.py report` first")
    cfg = js["recommended"]["cfg"]
    q = os.path.join(repo_dir, "infrastructure/tekton-kueue/queues.yaml")
    txt = open(q).read()

    def sub(name, val):
        nonlocal txt
        txt, n = re.subn(r"(\{name: %s, nominalQuota: )\d+(\})" % re.escape(name), r"\g<1>%d\g<2>" % val, txt)
        if not n:
            raise SystemExit("queues.yaml has no %s" % name)
    sub("tekton.dev/pipelineruns", cfg["global"])
    for k, v in cfg["quota"].items():
        sub("pac-manual" if k == "manual" else "pac-repo-" + k, v)
    changed = [q]
    cap = cfg["utah"]["cap"]
    if cap is not None:
        if "konflux-utah-packages" not in txt:
            txt = txt.replace("        - pac-manual\n", "        - pac-manual\n        - konflux-utah-packages\n", 1)
            txt = txt.replace("            - {name: pac-manual, nominalQuota: ",
                              "            # Konflux utah-packages builds (default-tenant): one token each, so a\n"
                              "            # 800-run wave cannot fill bihar ahead of PaC pods (sched-opt).\n"
                              "            - {name: konflux-utah-packages, nominalQuota: %d}\n"
                              "            - {name: pac-manual, nominalQuota: " % cap, 1)
        else:
            sub("konflux-utah-packages", cap)
        c = os.path.join(repo_dir, "infrastructure/tekton-kueue/config.yaml")
        ctxt = open(c).read()
        if "konflux-utah-packages" not in ctxt:
            old = '          plrNamespace != "pac-tuna-os" ? [] :\n'
            new = ('          plrNamespace == "default-tenant" ?\n'
                   '            (has(pipelineRun.metadata.labels) && "pipelinesascode.tekton.dev/repository" in pipelineRun.metadata.labels &&\n'
                   '             pipelineRun.metadata.labels["pipelinesascode.tekton.dev/repository"] == "utah-packages"\n'
                   '              ? [resource("konflux-utah-packages", 1)] : []) :\n'
                   '          plrNamespace != "pac-tuna-os" ? [] :\n')
            if old not in ctxt:
                raise SystemExit("config.yaml CEL changed shape; render by hand")
            ctxt = ctxt.replace(old, new, 1)
            open(c, "w").write(ctxt)
            changed.append(c)
        ns = os.path.join(repo_dir, "infrastructure/utah-packages-placement/admission.yaml")
        if not os.path.exists(ns):
            open(ns, "w").write(
                "# Opt default-tenant into Kueue admission (tekton-kueue webhook selects\n"
                "# namespaces labelled tunaos.org/admission=kueue). adopt-safe applies this\n"
                "# with ssa: Merge and prune disabled: Flux adds the label and owns nothing\n"
                "# else of Konflux's namespace. Every default-tenant PipelineRun then takes a\n"
                "# global tekton.dev/pipelineruns token; utah-packages runs also take a\n"
                "# konflux-utah-packages token (queues.yaml). Rollback: delete this file and\n"
                "# `kubectl label ns default-tenant tunaos.org/admission-` (prune is off).\n"
                "apiVersion: v1\nkind: Namespace\nmetadata:\n  name: default-tenant\n"
                "  labels:\n    tunaos.org/admission: kueue\n")
            k = os.path.join(repo_dir, "infrastructure/utah-packages-placement/kustomization.yaml")
            ktxt = open(k).read()
            if "admission.yaml" not in ktxt:
                ktxt = ktxt.replace("  - cache.yaml\n", "  - cache.yaml\n  - admission.yaml\n", 1)
                open(k, "w").write(ktxt)
            changed += [ns, k]
    pin = cfg["utah"]["pin"]
    if pin != "bihar":
        print("NOTE: utah-packages pin %s recommended; placement.yaml (and the cache PV) are not rendered" % pin)
    open(q, "w").write(txt)
    for f in changed:  # a PaC Repository concurrency_limit deadlocks the PaC watcher
        if re.search(r"^\s*concurrency_limit\s*:", open(f).read(), re.M):
            raise SystemExit("refusing: %s sets concurrency_limit" % f)
    print("\n".join(changed))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "render":
        cmd_render(sys.argv[2])
    else:
        cmd_report()
