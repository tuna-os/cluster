"""Fit the simulator's parameters from measured data.

Everything here is estimated from the recorded history, not assumed:
  io weights   bytes/s per task type and device class (sched-io sampler);
               unmeasured types fall back to bytes-per-CPU-second x CPU used
  capacity     bytes per busy-second of each device (sampler, util >= 0.5)
  background   device bytes/s not caused by CI pods (podman, registry, VMs)
  gamma        IO stretch per node: duration = base * (1 + gamma * max(0, L - 1)),
               least squares in log space over every finished TaskRun, with
               L reconstructed from the recorded task timeline
  psi map      node IO PSI some% = 100 * min(1, a * max(0, L - b)), fitted to
               karnataka's headroom.log history plus the sampler (both nodes)
  etcd level   reconstructed karnataka root-disk demand during minutes with
               bursts of etcd 'slow fdatasync' and the 06:20Z/15:19Z crashes
"""
import collections
import math
import statistics

import data
from data import P, pct

STEP = 60.0
CRASHES = [P("2026-12-20T06:20:00Z"), P("2026-12-20T15:19:00Z")]
DEFAULT_CAP = 400e6


def med(xs, default=None):
    xs = [x for x in xs if x is not None]
    return statistics.median(xs) if xs else default


def build(runs, io, headroom, fsync, nodes_info, log):
    meta, pods, series = io
    bytask = data.io_profiles(runs, pods, meta)
    devs = {n: sorted(set(data.DEVS[n].values())) for n in data.NODES}

    # ---- device capacity and background
    cap, bg = {}, {}
    for n in data.NODES:
        for cls in devs[n]:
            rows = [s["nodes"][n]["dev"][cls] for s in series if n in s["nodes"] and cls in s["nodes"][n]["dev"]]
            busy = [r["bps"] / r["util"] for r in rows if r["util"] >= 0.5 and r["bps"] > 0]
            if len(busy) >= 5:
                cap[(n, cls)] = med(busy)
            elif rows:
                cap[(n, cls)] = max(DEFAULT_CAP / 4, max(r["bps"] for r in rows))
            else:
                cap[(n, cls)] = DEFAULT_CAP
            bg[(n, cls)] = med([max(0.0, r["bps"] - r["ci_bps"]) for r in rows], 0.0)
            log("capacity %s:%s %.0f MB/s per busy-second (%d busy samples), background %.1f MB/s"
                % (n, cls, cap[(n, cls)] / 1e6, len(busy), bg[(n, cls)] / 1e6))

    # ---- io weights per task type
    k_root_share = []
    bpc = []  # bytes per CPU-second
    for k, b in bytask.items():
        tot = sum(med(v, 0) for v in b["bps"].values())
        cores = med(b["cores"], 0)
        if cores > 0.05:
            bpc.append(tot / cores)
        kr, ks = med(b["bps"].get("karnataka:root", []), None), med(b["bps"].get("karnataka:scratch", []), None)
        if kr is not None and ks is not None and kr + ks > 0:
            k_root_share.append(kr / (kr + ks))
    root_share = med(k_root_share, 0.6)
    bytes_per_core = med(bpc, 20e6)
    task_bps = med([sum(med(v, 0) for v in b["bps"].values()) for b in bytask.values()], 5e6)
    log("io: %d task types measured; unmeasured types get the median task's %.1f MB/s; karnataka root share %.2f"
        % (len(bytask), task_bps / 1e6, root_share))

    type_used = collections.defaultdict(list)
    type_req = {}
    for r in runs:
        for t in r["tasks"]:
            k = key(r, t)
            if t.get("used"):
                type_used[k].append(t["used"])
            if t.get("req") is not None:
                type_req[k] = t["req"]

    io_cache = {}
    measured_types = set()

    def io_w(r, t, node):
        k = key(r, t)
        ck = (k, node)
        if ck in io_cache:
            return io_cache[ck]
        b = bytask.get(k)
        w = None
        if b and any(x.startswith(node + ":") for x in b["bps"]):
            w = {cls: med(b["bps"].get(node + ":" + cls, []), 0.0) for cls in devs[node]}
            measured_types.add(k)
        elif b and b["bps"]:
            tot = sum(med(v, 0) for v in b["bps"].values())
            w = split(tot, node)
            measured_types.add(k)
        else:
            w = split(task_bps, node)
        io_cache[ck] = w
        return w

    def split(tot, node):
        if node == "karnataka":
            return {"root": tot * root_share, "scratch": tot * (1 - root_share)}
        return {"root": tot}

    # ---- reconstruct demand L(node, cls, t) from the recorded task timeline
    t_lo = min(r["created"] for r in runs)
    t_hi = max([r["done"] or r["created"] for r in runs] + [s["t"] for s in series[-1:]])
    nstep = int((t_hi - t_lo) / STEP) + 2
    dem = {(n, c): [bg[(n, c)]] * nstep for n in data.NODES for c in devs[n]}
    run_node = {}
    for r in runs:
        nodes_seen = [t["node"] for t in r["tasks"] if t.get("node")]
        run_node[r["uid"]] = nodes_seen[0] if nodes_seen else None
    for r in runs:
        for t in r["tasks"]:
            node = t.get("node") or run_node[r["uid"]]
            if not node or not t.get("first"):
                continue
            end = t.get("done") or t_hi
            w = io_w(r, t, node)
            for i in range(int((t["first"] - t_lo) / STEP), int((end - t_lo) / STEP) + 1):
                for cls, v in w.items():
                    dem[(node, cls)][i] += v
    Lser = {k: [v / cap[k] for v in arr] for k, arr in dem.items()}

    def Lnode(n, i):
        return max(Lser[(n, c)][i] for c in devs[n])

    def idx(t):
        return max(0, min(nstep - 1, int((t - t_lo) / STEP)))

    # ---- IO model check: reconstructed demand vs measured device throughput (sampler window)
    chk = []
    for s in series:
        for n, nd in s["nodes"].items():
            for cls, d in nd["dev"].items():
                if (n, cls) in Lser:
                    chk.append((Lser[(n, cls)][idx(s["t"])] * cap[(n, cls)], d["bps"]))
    io_check = None
    if len(chk) > 10:
        pr = [a for a, _ in chk]
        ms = [b for _, b in chk]
        io_check = {"n": len(chk), "corr": corr(pr, ms), "mae_mbs": statistics.mean(abs(a - b) for a, b in chk) / 1e6,
                    "mean_meas_mbs": statistics.mean(ms) / 1e6}

    # ---- stretch fit per node
    obs = collections.defaultdict(list)  # node -> [(k, dur, Lbar)]
    for r in runs:
        for t in r["tasks"]:
            node = t.get("node")
            if not node or not t.get("first") or not t.get("done") or t["reason"] != "Succeeded":
                continue
            d = t["done"] - t["first"]
            if d < 60:
                continue
            ls = [Lnode(node, i) for i in range(idx(t["first"]), idx(t["done"]) + 1)]
            obs[node].append((key(r, t), d, sum(ls) / len(ls)))
    # One stretch law for both nodes (same physics; L is already per-device normalised).
    allobs = [o for n in data.NODES for o in obs[n]]
    e0 = sse(allobs, 0.0, 1.0)
    best = (0.0, 1.0, e0)
    for th in [x / 4 for x in range(0, 17)]:
        for g in [x / 10 for x in range(1, 51)]:
            err = sse(allobs, g, th)
            if err < best[2] - 1e-9:
                best = (g, th, err)
    gamma = {n: best[0] for n in data.NODES}
    theta = {n: best[1] for n in data.NODES}
    fit = {}
    for n in data.NODES:
        cnt = max(1, len(obs[n]))
        fit[n] = {"n": len(obs[n]), "gamma": best[0], "theta": best[1],
                  "rmse_log_g0": math.sqrt(sse(obs[n], 0.0, 1.0) / cnt),
                  "rmse_log": math.sqrt(sse(obs[n], best[0], best[1]) / cnt), "L_p90": pct([o[2] for o in obs[n]], 0.9)}
        log("stretch %s: duration x (1 + %.1f * max(0, L - %.2f)), %d tasks, log-RMSE %.3f (no stretch %.3f), task L p90 %.2f"
            % (n, best[0], best[1], len(obs[n]), fit[n]["rmse_log"], fit[n]["rmse_log_g0"], fit[n]["L_p90"] or 0))

    def s_of(n, L):
        return 1.0 + gamma[n] * max(0.0, L - theta[n])

    # ---- per-instance base work (de-stretched), node speed ratio
    base_obs = collections.defaultdict(list)
    inst = {}
    for r in runs:
        for t in r["tasks"]:
            node = t.get("node") or run_node[r["uid"]]
            if node and t.get("first") and t.get("done") and t["done"] > t["first"]:
                ls = [Lnode(node, i) for i in range(idx(t["first"]), idx(t["done"]) + 1)]
                b = (t["done"] - t["first"]) / s_of(node, sum(ls) / len(ls))
                inst[id(t)] = (node, b)
                if t["reason"] == "Succeeded":
                    base_obs[(key(r, t), node)].append(b)
    ratios = []
    calm = collections.defaultdict(list)  # raw durations when the node's IO was below its stretch threshold
    for r in runs:
        for t in r["tasks"]:
            n = t.get("node")
            if n and t.get("first") and t.get("done") and t["reason"] == "Succeeded" and t["done"] - t["first"] >= 60:
                ls = [Lnode(n, i) for i in range(idx(t["first"]), idx(t["done"]) + 1)]
                if sum(ls) / len(ls) <= theta[n]:
                    calm[(key(r, t), n)].append(t["done"] - t["first"])
    for (k, n), xs in calm.items():
        if n == "bihar" and len(xs) >= 3 and len(calm.get((k, "karnataka"), [])) >= 3:
            ratios.append(med(xs) / med(calm[(k, "karnataka")]))
    speed = {"karnataka": 1.0, "bihar": med(ratios, 1.0) if len(ratios) >= 3 else 1.0}  # duration multiplier vs karnataka
    log("node speed: bihar/karnataka duration ratio %.2f from %d task types" % (speed["bihar"], len(ratios)))
    type_base = {}
    for (k, n), xs in base_obs.items():
        type_base.setdefault(k, []).extend(x / speed[n] for x in xs)
    type_base = {k: med(v) for k, v in type_base.items()}

    def work(r, t, node):
        if id(t) in inst:
            n0, b = inst[id(t)]
            return b * speed[node] / speed[n0]
        b = type_base.get(key(r, t))
        if b is None:
            b = 300.0
        if t.get("first") and not t.get("done"):
            b = max(b, 60.0)
        return b * speed[node]

    # ---- PSI map: psi = 100 * min(1, a * max(0, L - b))
    pairs = collections.defaultdict(list)
    for (t, psi, _) in headroom:
        if t_lo <= t <= t_hi:
            pairs["karnataka"].append((Lnode("karnataka", idx(t)), psi))
    for s in series:
        for n, nd in s["nodes"].items():
            pairs[n].append((Lnode(n, idx(s["t"])), nd["psi_io"]))
    psimap = {}
    for n in data.NODES:
        pts = pairs[n] if len(pairs[n]) >= 30 else pairs["karnataka"]
        best = None
        for a in [x / 10 for x in range(1, 41)]:
            for b in [x / 20 for x in range(0, 41)]:
                e = sum((p - 100 * min(1.0, a * max(0.0, L - b))) ** 2 for L, p in pts)
                if best is None or e < best[0]:
                    best = (e, a, b)
        psimap[n] = {"a": best[1], "b": best[2], "n": len(pts), "mae": math.sqrt(best[0] / max(1, len(pts))),
                     "corr": corr([L for L, _ in pts], [p for _, p in pts])}
        log("psi map %s: a=%.1f b=%.2f from %d points, RMSE %.1f pts, corr(L, psi)=%.2f"
            % (n, best[1], best[2], len(pts), psimap[n]["mae"], psimap[n]["corr"] or 0))

    # ---- etcd risk level: karnataka root demand in bad minutes and crash windows
    bad_L = [Lser[("karnataka", "root")][idx(t)] for t in fsync["bad_minutes"]]
    for c in CRASHES:
        bad_L += [Lser[("karnataka", "root")][idx(c + d * 60)] for d in range(-5, 2)]
    calm = [Lser[("karnataka", "root")][idx(fsync["journal_from"] + i * 60)]
            for i in range(int(((fsync["bad_minutes"][-1] if fsync["bad_minutes"] else t_hi) - (fsync["journal_from"] or t_hi)) / 60))
            if fsync["journal_from"] and (fsync["journal_from"] + i * 60) not in set(fsync["bad_minutes"])]
    etcd_level = pct(bad_L, 0.1)
    log("etcd risk level: karnataka root demand p10 %.2f over %d bad minutes (calm p50 %.2f)"
        % (etcd_level or 0, len(bad_L), pct(calm, 0.5) or 0))

    # ---- timeouts, right-sized requests, workspace size
    timeouts = {}
    for r in runs:
        if r["reason"] in ("PipelineRunTimeout",) and r["admit"] and r["done"]:
            timeouts[r["pipeline"]] = max(timeouts.get(r["pipeline"], 0), r["done"] - r["admit"])
    rightsized, rs_info = {}, {}
    for k in set(type_req) | set(bytask):
        ivs = bytask.get(k, {}).get("iv") or []
        src = "sampler"
        p95 = pct(ivs, 0.95) if len(ivs) >= 10 else None
        if p95 is None and len(type_used.get(k, [])) >= 3:
            p95 = pct(type_used[k], 0.95) * 1.5  # run averages understate peaks
            src = "kubelet avg x1.5"
        if p95 is None:
            continue
        new = max(0.1, math.ceil(p95 * 1.2 * 20) / 20)
        rightsized[k] = new
        mp = pct(bytask.get(k, {}).get("mpeak") or [], 0.95)
        rs_info[k] = {"cur": type_req.get(k), "p95": p95, "new": new, "src": src,
                      "mem_p95_gib": mp / 2**30 if mp else None, "n": len(ivs) or len(type_used.get(k, []))}

    def ws_gib(r, t):
        if r["ns"] == "dt":
            return 4.0 if t["task"] == "build-rpm" else 0.5
        return (r.get("ws_gib") or 1.0) / max(1, len(r["tasks"]))

    # ---- non-simulated CPU requests over time (pac-stats every 15 min: node requests minus recorded CI tasks)
    bg_series = []
    try:
        lines = open(data.os.path.join(data.STATE, "pac-stats.log")).read().splitlines()
    except OSError:
        lines = []
    for line in lines:
        mt = data.re.match(r"(\S+Z) .*\| nodes (.*?) \|", line)
        if not mt:
            continue
        t = P(mt.group(1))
        row = {}
        for n, pc in data.re.findall(r"(\w+) req=(\d+)%", mt.group(2)):
            if n in nodes_info["alloc"]:
                ci = sum((tk.get("req") or 0) for r in runs for tk in r["tasks"]
                         if tk.get("node") == n and tk.get("first") and tk["first"] <= t
                         and (tk.get("done") or tk["first"] + 3600) > t)
                row[n] = max(nodes_info["bg_req"][n], float(pc) / 100 * nodes_info["alloc"][n] - ci)
        if row:
            bg_series.append((t, row))
    if bg_series:
        log("background CPU requests from pac-stats: %d points, median karnataka %.1f bihar %.1f cores"
            % (len(bg_series), med([r.get("karnataka") for _, r in bg_series], 0), med([r.get("bihar") for _, r in bg_series], 0)))

    # ---- pod startup (bound -> first step: image pulls over bihar's slow link, PVC setup)
    st_type, st_node = collections.defaultdict(list), collections.defaultdict(list)
    for r in runs:
        for tk in r["tasks"]:
            if tk.get("node") and tk.get("first"):
                d = max(0.0, tk["first"] - tk["created"])
                st_type[(key(r, tk), tk["node"])].append(d)
                st_node[tk["node"]].append(d)
    st_med = {k: med(v) for k, v in st_type.items() if len(v) >= 3}
    st_nmed = {n: med(v, 0.0) for n, v in st_node.items()}
    log("pod startup median: %s" % ", ".join("%s %.0f s" % (n, v) for n, v in st_nmed.items()))

    def startup(r, t, node):
        return st_med.get((key(r, t), node), st_nmed.get(node, 0.0))

    min_req = min([v for v in type_req.values() if v] + [0.1])
    m = {
        "nodes": data.NODES, "devs": devs, "alloc": nodes_info["alloc"], "bg_req": nodes_info["bg_req"],
        "cap": cap, "bg_bps": bg, "gamma": gamma, "theta": theta, "key": key, "work": work, "startup": startup, "io": io_w, "ws_gib": ws_gib,
        "type_req": type_req, "rightsized": rightsized, "timeouts": timeouts, "min_req": min_req,
        "psimap": psimap, "etcd_level": etcd_level, "bg_series": bg_series, "speed": speed,
        "fit": fit, "io_check": io_check, "bytask": bytask, "rs_info": rs_info,
        "measured_types": measured_types, "Lser": Lser, "t_lo": t_lo,
    }
    return m


def key(r, t):
    return data.task_key(r, t)


def sse(obs, g, th):
    """Squared log error of duration = base_type * (1 + g * max(0, L - th)), base fitted per task type."""
    if not obs:
        return 0.0
    by = collections.defaultdict(list)
    res = []
    for k, d, L in obs:
        v = math.log(d) - math.log(1 + g * max(0.0, L - th))
        by[k].append(v)
        res.append((k, v))
    mu = {k: statistics.mean(v) for k, v in by.items()}
    return sum((v - mu[k]) ** 2 for k, v in res)


def corr(a, b):
    if len(a) < 3:
        return None
    ma, mb = statistics.mean(a), statistics.mean(b)
    sa = math.sqrt(sum((x - ma) ** 2 for x in a))
    sb = math.sqrt(sum((x - mb) ** 2 for x in b))
    if not sa or not sb:
        return None
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sa * sb)


def psi_of(m, n, L):
    p = m["psimap"][n]
    return 100 * min(1.0, p["a"] * max(0.0, L - p["b"]))
