from pathlib import Path
import unittest


from tools.agent_boundary import check_diff, check_manifest, load_manifest


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "examples" / "python-service" / "ownership.json"


class AgentBoundaryTest(unittest.TestCase):
    def test_check_manifest_accepts_example(self):
        manifest = load_manifest(MANIFEST)

        self.assertEqual(check_manifest(manifest, repo=None), 0)

    def test_worker_can_edit_owned_files(self):
        manifest = load_manifest(MANIFEST)

        self.assertEqual(
            check_diff(
                manifest,
                "dev-api",
                ["src/api/routes.py", "tests/test_api.py"],
                allow_unowned=False,
            ),
            0,
        )

    def test_worker_cannot_edit_leader_only_file(self):
        manifest = load_manifest(MANIFEST)

        self.assertEqual(
            check_diff(manifest, "dev-api", ["src/app.py"], allow_unowned=False),
            1,
        )

    def test_worker_cannot_edit_other_worker_file(self):
        manifest = load_manifest(MANIFEST)

        self.assertEqual(
            check_diff(
                manifest,
                "dev-api",
                ["src/storage/repository.py"],
                allow_unowned=False,
            ),
            1,
        )

    def test_unknown_agent_is_rejected(self):
        manifest = load_manifest(MANIFEST)

        self.assertEqual(
            check_diff(manifest, "dev-missing", ["src/api/routes.py"], False),
            1,
        )

    def test_invalid_manifest_missing_required_field(self):
        bad_manifest = self.tmp_path / "ownership.json"
        bad_manifest.write_text('{"batch": "bad"}', encoding="utf-8")

        with self.assertRaises(SystemExit):
            load_manifest(bad_manifest)

    def setUp(self):
        import tempfile

        self.tmp_dir = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self.tmp_dir.name)

    def tearDown(self):
        self.tmp_dir.cleanup()


if __name__ == "__main__":
    unittest.main()
