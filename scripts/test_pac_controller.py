"""pac-controller must not be BestEffort: without a memory request the kernel
kills it first when memory runs short (tuna-os/cluster#273)."""

import re
import unittest
from pathlib import Path

LAYER = Path(__file__).resolve().parent.parent / "infrastructure/tekton-config"


class PacControllerMemoryTest(unittest.TestCase):
    def test_controller_requests_memory(self):
        docs = [
            doc
            for name in re.findall(r"^  - (\S+\.yaml)$", (LAYER / "kustomization.yaml").read_text(), re.M)
            for doc in re.split(r"^---$", (LAYER / name).read_text(), flags=re.M)
            if re.search(r"^kind: Deployment$", doc, re.M)
            and re.search(r"^  name: pipelines-as-code-controller$", doc, re.M)
        ]
        self.assertEqual(len(docs), 1, "no patch of Deployment pipelines-as-code-controller")
        self.assertRegex(docs[0], r"- name: pac-controller\n\s+resources:\n\s+requests:.*memory: \d+Mi")


if __name__ == "__main__":
    unittest.main()
