"""Fixed-step (60 s) discrete simulation of the CI cluster.

Replays recorded PipelineRun arrivals through:
  1. Kueue admission: one global tekton.dev/pipelineruns token (cap) and one
     per-repository token (nominalQuota); priority push > everything else,
     then creation time; BestEffortFIFO (a run whose repo is full does not
     block other repos). default-tenant (utah-packages) bypasses Kueue unless
     the config gives it a cap.
  2. Pod placement: kube-scheduler order (pod creation time), CPU requests
     must fit node allocatable minus non-CI requests; hard pins (cache PV
     node, workspace PVC bound by the run's first pod, placement policy),
     soft preference, else LeastAllocated.
  3. IO: each running task adds its measured bytes/s to its node's device
     classes; demand L = (background + tasks) / measured capacity. A task's
     remaining work progresses at 1 / (1 + gamma_node * max(0, L - 1)).
     Cancellations and timeouts replay at their recorded times.
"""
import collections
import heapq
import math

STEP = 60.0
CANCEL = ("Cancelled", "CancelledRunFinally", "StoppedRunFinally", "PipelineRunCancelled")
TIMEOUT = ("PipelineRunTimeout",)


def config_at(timeline, t):
    cfg = timeline[0][1]
    for t0, c in timeline:
        if t0 <= t:
            cfg = c
    return cfg


class Run:
    def __init__(self, r, timeout):
        self.r = r
        self.repo = r["repo"]
        self.dt_ns = r["ns"] == "dt"
        if self.dt_ns:
            self.token = "utah-packages"
        elif r["event"] == "manual":
            self.token = "manual"
        else:
            self.token = r["repo"] if r["repo"] != "?" else "other"
        self.prio = 1000 if r["event"] == "push" else 100
        self.state = "new"
        self.admit = self.done = None
        self.node = None
        self.cancel_at = r["done"] if r["reason"] in CANCEL else None
        self.timeout = timeout
        st = collections.defaultdict(list)
        for t in r["tasks"]:
            st[t["stage"]].append(t)
        self.stages = [st[k] for k in sorted(st)]
        self.stage = -1
        self.token_held = self.global_held = False
        self.why = None
        self.tasks_left = 0


class Sim:
    def __init__(self, model, runs, timeline, t0, t1, record=False, bg_series=None):
        self.bg_series = bg_series or []
        self.m = model
        self.runs = runs
        self.timeline = timeline
        self.t0, self.t1 = t0, t1
        self.record = record

    # -------------------------------------------------------------- helpers
    def pins(self, run, cfg):
        r = run.r
        if run.node:
            return (run.node,)
        if run.dt_ns:
            pin = cfg["utah"]["pin"]
            return (pin,) if pin != "either" else self.m["nodes"]
        cache_node = cfg["cache"].get(r["repo"])
        if cache_node:
            return (cache_node,)
        return self.m["nodes"]

    def pref(self, run, cfg):
        return cfg["pref"].get(run.r["pipeline"]) or cfg["pref"].get(run.repo)

    def request(self, task, run, cfg):
        key = self.m["key"](run.r, task)
        if cfg.get("rightsize") and key in self.m["rightsized"]:
            return self.m["rightsized"][key]
        req = task.get("req")
        if req is None:
            req = self.m["type_req"].get(key, 1.0)
        return req

    # ------------------------------------------------------------------ run
    def run(self):
        m = self.m
        nodes = m["nodes"]
        alloc = {n: m["alloc"][n] - m["bg_req"][n] for n in nodes}
        used = {n: 0.0 for n in nodes}
        arrivals = [Run(r, m["timeouts"].get(r["pipeline"])) for r in self.runs
                    if r["created"] < self.t1]
        arrivals.sort(key=lambda x: x.r["created"])
        ai = 0
        queued = []          # runs waiting for Kueue
        pods = []            # heap of (created, seq, run, task) waiting for a node
        running = []         # [run, task, node, remaining_work_s, req, io]
        seq = 0
        tokens = collections.Counter()
        global_used = 0
        out_series = []
        t = min([self.t0] + [a.r["created"] for a in arrivals[:1]])
        t = math.floor(t / STEP) * STEP
        cfg = None
        active_runs = set()
        cancels = []
        timed = set()

        def finish(run, when, why="done"):
            nonlocal global_used
            if run.state == "done":
                return
            if run.state == "admitted" and run.token_held:
                tokens[run.token] -= 1
                if run.global_held:
                    global_used -= 1
            run.state = "done"
            run.done = when
            run.why = why
            active_runs.discard(run)


        def start_stage(run, now):
            nonlocal seq
            run.stage += 1
            if run.stage >= len(run.stages):
                finish(run, now)
                return
            run.tasks_left = len(run.stages[run.stage])
            for tk in run.stages[run.stage]:
                seq += 1
                heapq.heappush(pods, (now, seq, run, tk))

        while t < self.t1 or (active_runs and t < self.t1 + 6 * 3600):
            cfg = config_at(self.timeline, t)
            if self.bg_series:
                row = None
                for ts, r_ in self.bg_series:
                    if ts <= t and t - ts <= 1800:
                        row = r_
                alloc = {n: m["alloc"][n] - (row or {}).get(n, m["bg_req"][n]) for n in nodes}
            # arrivals
            while ai < len(arrivals) and arrivals[ai].r["created"] <= t:
                run = arrivals[ai]
                ai += 1
                run.state = "queued"
                active_runs.add(run)
                queued.append(run)
                if run.cancel_at:
                    heapq.heappush(cancels, (run.cancel_at, id(run), run))
            # recorded cancellations and timeouts
            while cancels and cancels[0][0] <= t:
                ct, _, run = heapq.heappop(cancels)
                finish(run, ct, "cancelled")
            for run in [x for x in timed if x.state == "admitted" and t - x.admit >= x.timeout]:
                finish(run, t, "timeout")
            timed = {x for x in timed if x.state != "done"}
            if running:
                keep = []
                for item in running:
                    if item[0].state == "done":
                        used[item[2]] -= item[4]
                    else:
                        keep.append(item)
                running = keep
            # Kueue admission
            if queued:
                queued = [q for q in queued if q.state == "queued"]
                queued.sort(key=lambda q: (-q.prio, q.r["created"]))
                quota = cfg["quota"]
                still = []
                for q in queued:
                    kueue = (not q.dt_ns) or cfg["utah"]["cap"] is not None
                    if kueue:
                        if q.dt_ns:
                            cap = cfg["utah"]["cap"]
                        else:
                            cap = quota.get(q.token, quota.get("other", 2))
                        if cfg["global"] is not None and global_used >= cfg["global"]:
                            still.append(q)
                            continue
                        if cap is not None and tokens[q.token] >= cap:
                            still.append(q)
                            continue
                        tokens[q.token] += 1
                        q.token_held = True
                        if not q.dt_ns or cfg["utah"].get("global_token", True):
                            global_used += 1
                            q.global_held = True
                    q.state = "admitted"
                    q.admit = t
                    if q.timeout:
                        timed.add(q)
                    start_stage(q, t)
                queued = still
            # pod placement, scheduler queue order
            if pods:
                skipped = []
                full = {n: False for n in nodes}
                while pods and not all(full.values()):
                    item = heapq.heappop(pods)
                    created, s_, run, tk = item
                    if run.state == "done":
                        continue
                    allowed = self.pins(run, cfg)
                    if all(full[n] for n in allowed):
                        skipped.append(item)
                        continue
                    req = self.request(tk, run, cfg)
                    fits = [n for n in allowed if used[n] + req <= alloc[n] + 1e-9]
                    if not fits:
                        for n in allowed:
                            if alloc[n] - used[n] < m["min_req"]:
                                full[n] = True
                        skipped.append(item)
                        continue
                    pref = self.pref(run, cfg)
                    if pref in fits:
                        node = pref
                    else:
                        node = min(fits, key=lambda n: (used[n] + req) / alloc[n])
                    used[node] += req
                    if run.node is None:
                        run.node = node
                    su = m["startup"](run.r, tk, node)
                    work = m["work"](run.r, tk, node) + su
                    io = m["io"](run.r, tk, node)
                    running.append([run, tk, node, work, req, io, t + su, created])
                for it in skipped:
                    heapq.heappush(pods, it)
            # IO demand and progress
            load = {}
            for n in nodes:
                for cls in m["devs"][n]:
                    load[(n, cls)] = m["bg_bps"].get((n, cls), 0.0)
            for item in running:
                for cls, bps in item[5].items():
                    load[(item[2], cls)] += bps
            L = {k: v / m["cap"][k] for k, v in load.items()}
            Lnode = {n: max(L[(n, c)] for c in m["devs"][n]) for n in nodes}
            stretch = {n: 1.0 + m["gamma"][n] * max(0.0, Lnode[n] - m["theta"][n]) for n in nodes}
            if running:
                keep = []
                for item in running:
                    item[3] -= STEP / stretch[item[2]]
                    if item[3] <= 0:
                        run, tk = item[0], item[1]
                        used[item[2]] -= item[4]
                        if self.record:
                            run.r.setdefault("_sim_tasks", []).append(
                                (tk["task"], item[7], item[6], t + STEP + item[3] * stretch[item[2]], item[2]))
                        run.tasks_left -= 1
                        if run.tasks_left == 0:
                            start_stage(run, t + STEP)
                    else:
                        keep.append(item)
                running = keep
            if self.t0 <= t < self.t1:
                out_series.append({
                    "t": t, "L": L, "req": dict(used),
                    "ws": {n: sum(m["ws_gib"](it[0].r, it[1]) for it in running if it[2] == n) for n in nodes},
                    "queued": len(queued), "pods_pending": len(pods)})
            t += STEP
        return arrivals, out_series
