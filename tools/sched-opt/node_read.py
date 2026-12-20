#!/usr/bin/env python3
"""Read-only snapshot of one node's IO/CPU/memory counters, printed as JSON.

Runs locally on karnataka and, piped over ssh (`ssh bihar python3 -`), on
bihar. Reads only /proc and /sys: cgroup v2 io.stat/cpu.stat/memory.peak
for every pod under kubepods.slice (and each container scope in it),
/proc/diskstats for whole disks and dm devices, /proc/pressure/*, and
statvfs of the paths that matter for the disk-free constraint.
"""
import json
import os
import time

CG = "/sys/fs/cgroup/kubepods.slice"
FS_PATHS = ["/var", "/var/lib/tuna-ci-scratch", "/var/lib/k3s-fast", "/var/lib/bihar-volumes"]


def rd(path):
    try:
        with open(path) as f:
            return f.read()
    except OSError:
        return ""


def io_stat(path):
    out = {}
    for line in rd(path).splitlines():
        parts = line.split()
        if not parts:
            continue
        kv = dict(p.split("=", 1) for p in parts[1:] if "=" in p)
        v = [int(kv.get(k, 0)) for k in ("rbytes", "wbytes", "rios", "wios")]
        if any(v):
            out[parts[0]] = v
    return out


def cpu_usec(path):
    for line in rd(path).splitlines():
        if line.startswith("usage_usec"):
            return int(line.split()[1])
    return None


def intval(path):
    s = rd(path).strip()
    return int(s) if s.isdigit() else None


def psi(kind):
    out = {}
    for line in rd("/proc/pressure/" + kind).splitlines():
        parts = line.split()
        kv = dict(p.split("=", 1) for p in parts[1:])
        out[parts[0]] = [float(kv["avg10"]), float(kv["avg60"]), int(kv["total"])]
    return out


def disks():
    """Whole disks and dm devices: maj:min -> [name, rd_ios, rd_sect, wr_ios, wr_sect, io_ticks_ms]."""
    out = {}
    for line in rd("/proc/diskstats").splitlines():
        f = line.split()
        name = f[2]
        if name.startswith(("loop", "ram", "zram", "sr")):
            continue
        if not (os.path.exists("/sys/block/" + name)):
            continue  # partitions: counted in their disk
        out["%s:%s" % (f[0], f[1])] = [name, int(f[3]), int(f[5]), int(f[7]), int(f[9]), int(f[12])]
    return out


def fs():
    out = {}
    for p in FS_PATHS:
        try:
            st = os.statvfs(p)
            dev = os.stat(p).st_dev
        except OSError:
            continue
        out[p] = [st.f_blocks * st.f_frsize, st.f_bavail * st.f_frsize,
                  "%d:%d" % (os.major(dev), os.minor(dev))]
    return out


def pods():
    out = {}
    for root, dirs, _ in os.walk(CG):
        base = os.path.basename(root)
        if "-pod" not in base or not base.endswith(".slice"):
            continue
        dirs[:] = []  # containers are read below
        uid = base.rsplit("-pod", 1)[1][:-6].replace("_", "-")
        ctr = {}
        try:
            names = os.listdir(root)
        except OSError:
            continue
        for d in names:
            if d.startswith("cri-containerd-") and d.endswith(".scope"):
                p = os.path.join(root, d)
                ctr[d[15:27]] = [cpu_usec(p + "/cpu.stat"), intval(p + "/memory.peak")]
        out[uid] = {"io": io_stat(root + "/io.stat"), "cpu": cpu_usec(root + "/cpu.stat"),
                    "mpeak": intval(root + "/memory.peak"), "ctr": ctr}
    return out


def main():
    print(json.dumps({
        "t": time.time(), "host": os.uname().nodename,
        "psi": {k: psi(k) for k in ("io", "cpu", "memory")},
        "disks": disks(), "fs": fs(), "pods": pods(),
    }, separators=(",", ":")))


if __name__ == "__main__":
    main()
