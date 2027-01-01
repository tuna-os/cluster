"""cert-manager-webhook must stay Guaranteed QoS (tuna-os/cluster#271).

It was OOMKilled with no memory limit set, as a BestEffort pod, which the
kernel kills first when the node runs short. Requests equal to limits for
both CPU and memory make it Guaranteed, which the kernel kills last.
"""

import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
LAYER = REPO / "infrastructure/cert-manager"


class CertManagerWebhookTest(unittest.TestCase):
    def test_requests_equal_limits(self):
        text = (LAYER / "webhook.yaml").read_text()
        found = dict(re.findall(r"^\s+(requests|limits): (\{.*\})$", text, re.M))
        self.assertEqual(sorted(found), ["limits", "requests"])
        self.assertEqual(found["requests"], found["limits"])
        self.assertIn("cpu:", found["limits"])
        self.assertIn("memory:", found["limits"])

    def test_flux_applies_it_and_never_deletes_it(self):
        # The Deployment belongs to the cert-manager install, not to us.
        self.assertIn("kustomize.toolkit.fluxcd.io/prune: disabled",
                      (LAYER / "webhook.yaml").read_text())
        flux = (REPO / "clusters/home/infrastructure.yaml").read_text()
        docs = [d for d in flux.split("\n---") if "path: ./infrastructure/cert-manager\n" in d]
        self.assertEqual(len(docs), 1)
        self.assertIn("prune: false", docs[0])


if __name__ == "__main__":
    unittest.main()
