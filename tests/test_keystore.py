from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import androidtools


class KeystoreTest(TestCase):
    def test_packaged_app_reuses_keystore_in_writable_data_directory(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            existing = root / "data" / androidtools.KEYSTORE_NAME
            existing.parent.mkdir()
            existing.touch()
            with (
                patch.object(androidtools, "DATA_DIR", existing.parent),
                patch.object(androidtools, "TOOLKIT_DIR", root / "toolkit"),
                patch.object(androidtools, "get_resource_dirs", return_value=[root / "app"]),
                patch.object(androidtools.subprocess, "run") as keytool,
            ):
                keytool.return_value.returncode = 1
                keytool.return_value.stdout = "Alias already exists"
                self.assertEqual(androidtools.ensure_keystore("keytool"), existing)
                keytool.assert_not_called()
