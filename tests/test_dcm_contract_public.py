import json
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator

REPO_ROOT = Path(__file__).resolve().parent.parent


class TestPublicDCMContractAndMermaidSources(unittest.TestCase):
    def test_dcm_schema_positive_and_negative_vectors(self):
        schema = json.loads((REPO_ROOT / "architecture/agentic/dcm.schema.json").read_text(encoding="utf-8"))
        vectors = json.loads((REPO_ROOT / "architecture/agentic/dcm_test_vectors.json").read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)

        pos = vectors.get("positive_vectors", [])
        neg = vectors.get("negative_vectors", [])
        self.assertEqual(len(pos), 5)
        self.assertEqual(len(neg), 17)
        for v in pos:
            errs = list(validator.iter_errors(v["mandate"]))
            self.assertEqual(errs, [], f"Positive vector {v['vector_id']} failed schema: {errs}")
        schema_negs = [v for v in neg if v.get("expected_rejection_layer") == "SCHEMA"]
        self.assertGreaterEqual(len(schema_negs), 5)
        for v in schema_negs:
            errs = list(validator.iter_errors(v["mandate"]))
            self.assertGreater(len(errs), 0, f"Negative SCHEMA vector {v['vector_id']} unexpectedly passed")

    def test_openapi_spec_and_56_rendered_svgs_present(self):
        self.assertTrue((REPO_ROOT / "architecture/agentic/dcm_openapi.yaml").exists())
        self.assertTrue((REPO_ROOT / "architecture/agentic/DCM_SPECIFICATION.md").exists())
        self.assertTrue((REPO_ROOT / "figures/source/fig-014.mmd").exists())
        self.assertTrue((REPO_ROOT / "figures/source/fig-015.mmd").exists())
        svgs = sorted((REPO_ROOT / "figures/rendered").glob("fig-*.svg"))
        self.assertEqual(len(svgs), 56)


if __name__ == "__main__":
    unittest.main()
