import tempfile
import unittest
from datetime import date
from pathlib import Path

from inicio_auto_dps import DEFAULT_FILENAMES, Config, run_process


class ProcessTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.source = self.root / "source"
        self.backup = self.root / "backup"
        self.destination = self.root / "destination"
        self.source.mkdir()
        self.config = Config(self.source, self.backup, self.destination)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def create_sources(self, count: int = 15) -> None:
        for filename in DEFAULT_FILENAMES[:count]:
            content = f"contenido de {filename}"
            (self.source / filename).write_text(content, encoding="utf-8")

    def test_copies_all_files_to_backup_and_destination(self) -> None:
        self.create_sources()

        run_process(self.config, date(2024, 1, 15))

        for filename in DEFAULT_FILENAMES:
            source = self.source / filename
            expected_content = source.read_text(encoding="utf-8")
            dated_name = f"{source.stem}.20240115{source.suffix}"
            backup_file = self.backup / "2024" / dated_name
            destination_file = self.destination / filename
            self.assertEqual(
                backup_file.read_text(encoding="utf-8"),
                expected_content,
            )
            self.assertEqual(
                destination_file.read_text(encoding="utf-8"),
                expected_content,
            )

    def test_missing_source_file_aborts_before_copying(self) -> None:
        self.create_sources(count=14)

        with self.assertRaises(FileNotFoundError):
            run_process(self.config, date(2024, 1, 15))

        self.assertFalse(self.backup.exists())
        self.assertFalse(self.destination.exists())

    def test_december_31_prepares_next_year_backup_directory(self) -> None:
        self.create_sources()

        run_process(self.config, date(2024, 12, 31))

        self.assertTrue((self.backup / "2024").is_dir())
        self.assertTrue((self.backup / "2025").is_dir())

    def test_dry_run_does_not_create_directories_or_copy_files(self) -> None:
        self.create_sources()

        run_process(self.config, date(2024, 1, 15), dry_run=True)

        self.assertFalse(self.backup.exists())
        self.assertFalse(self.destination.exists())


if __name__ == "__main__":
    unittest.main()
