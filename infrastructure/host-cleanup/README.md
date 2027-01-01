# host-cleanup

Disk cleanup for karnataka's `/var` (tuna-os/cluster#328). Host scripts, not a
Flux layer.

So far it only reports: `disk-cleanup.py` picks the pressure tier from the free
space and lists the checkouts under the allowlisted roots, largest first. It
deletes nothing. Budgets, tiers and roots are in [`policy.json`](policy.json).

| Tier | `/var` free | Checkout idle for | Why this threshold |
|---|---|---|---|
| normal | 15% or more | 14 days | |
| elevated | under 15% | 7 days | about 137 GiB of 912: time to act before builds fail |
| critical | under 7% | 2 days | about 64 GiB, under the 100G health gate |
| emergency | under 3% | 2 days | about 27 GiB: a few builds from full |

A checkout is a `CANDIDATE` only when it is idle and git proves it clean, with
no stash and every local ref on a network remote. Anything else is a `SKIP`
with the reason, also when the check itself fails. A checkout another user owns
shows as `ownership`.

Run on karnataka as james:

```sh
python3 infrastructure/host-cleanup/disk-cleanup.py
```

Before anything is deleted, the removing step must also: fetch with `--prune`
(the check trusts the last fetch), skip checkouts a process or container is
using, and decide what happens to ignored files (they do not make a checkout
dirty).
