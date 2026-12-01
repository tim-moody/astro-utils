import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


MODULE_PATH = Path(__file__).with_name("ls-astro.py")
SPEC = importlib.util.spec_from_file_location("ls_astro", MODULE_PATH)
ls_astro = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ls_astro)


class GetIndexTests(unittest.TestCase):
    def test_rebuilds_for_new_date_directory_with_different_casing(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root_dir = Path(temp_dir)
            date_dir = root_dir / "ES100" / "DATE_2026-11-24" / "LIGHT"
            date_dir.mkdir(parents=True)
            index_path = root_dir / ls_astro.JSON_FILENAME
            index_path.write_text(
                json.dumps({"last_date_processed": "Date_2026-10-18"}),
                encoding="utf-8",
            )

            with patch.object(ls_astro, "ROOT_DIR", root_dir):
                index = ls_astro.get_index()

            self.assertEqual(index["last_date_processed"], "DATE_2026-11-24")


if __name__ == "__main__":
    unittest.main()
