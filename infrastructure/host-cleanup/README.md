# host-cleanup

Disk cleanup for karnataka's `/var` (tuna-os/cluster#328). Host scripts, not a
Flux layer.

So far it only reports: `disk-cleanup.py` picks the pressure tier from the free
space and lists what is under the allowlisted roots, largest first. It deletes
nothing. Budgets, tiers and roots are in [`policy.json`](policy.json).

| Tier | `/var` free | Checkout idle for | Why this threshold |
|---|---|---|---|
| normal | 15% or more | 14 days | |
| elevated | under 15% | 7 days | about 137 GiB of 912: time to act before builds fail |
| critical | under 7% | 2 days | about 64 GiB, under the 100G health gate |
| emergency | under 3% | 2 days | about 27 GiB: a few builds from full |

A checkout is a `CANDIDATE` only when it passes every check: idle, owned by the
user who runs the script, no operation in progress, no other repository inside
it, no mount at or inside it or between it and the root, no tracked file with a `filter` attribute (a clean filter can hide an
edit, so Git LFS checkouts are skipped too), and clean with no stash and every
local ref on a network remote.
Anything else is a `SKIP` with the reason, also when the check itself fails.

The scan reads checkouts that it did not write, so it runs no program their
config names: no fsmonitor, clean filter or signature check, and no fetch of a
missing object in a partial clone. Mounts are read from `/proc/self/mountinfo`,
because a bind mount of the same filesystem has the same device number.

Directories up to three levels below a root are searched. Bare repositories,
symlinked directories, directories not searched because of the depth limit and
files outside any checkout are listed as `SKIP` too. A hard linked file is
counted once per run, for the first path that has it, and removing that path
frees nothing while another link is left. Extents shared by reflinks are counted
in full. An entry that cannot be examined gets its own `SKIP` row, and the
search goes on with the next one.

`max_runtime_seconds` bounds the run: what is not checked by then shows as
`time budget`, and its size is incomplete.

Run on karnataka as james, at low CPU and IO priority:

```sh
nice -n 19 ionice -c3 python3 infrastructure/host-cleanup/disk-cleanup.py
```

Before anything is deleted, the removing step must also:

- fetch with `--prune` (the check trusts the last fetch);
- skip checkouts that a process or container is using, or whose objects another
  repository borrows;
- decide what happens to what does not make a checkout dirty or unpushed:
  ignored files such as `.env`, commits only the reflog reaches, local annotated
  tags on pushed commits, and local config and hooks;
- decide about byte differences that `status` converts away, such as line
  endings, `ident` and `working-tree-encoding`.
