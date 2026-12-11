
import unittest
import tempfile
import json
from pathlib import Path
from unittest.mock import patch

import main


class TestFolderMonitor(unittest.TestCase):

    def setUp(self):
        # Создаём временную папку для каждого теста
        self.temp_dir = tempfile.TemporaryDirectory()
        self.test_path = Path(self.temp_dir.name)

        self.inbox = self.test_path / "Входящие"
        self.inbox.mkdir()

        self.state_file = self.test_path / "state.json"
        self.report_file = self.test_path / "Отчёт.txt"

        # Подменяем пути к служебным файлам
        self.state_patch = patch.object(
            main, "STATE_FILE", self.state_file
        )
        self.report_patch = patch.object(
            main, "REPORT_FILE", self.report_file
        )

        self.state_patch.start()
        self.report_patch.start()

    def tearDown(self):
        self.state_patch.stop()
        self.report_patch.stop()
        self.temp_dir.cleanup()

    # Тест 1. Обычная работа
    def test_first_run(self):
        (self.inbox / "test.txt").write_text(
            "Тест", encoding="utf-8"
        )

        result = main.main(str(self.inbox))

        self.assertEqual(result, 0)
        self.assertTrue(self.report_file.exists())

        report = self.report_file.read_text(encoding="utf-8")
        self.assertIn("Первая проверка", report)
        self.assertIn("1", report)

    # Тест 2. Изменение содержимого папки
    def test_file_changes(self):
        (self.inbox / "old.txt").write_text(
            "Старый файл", encoding="utf-8"
        )

        main.main(str(self.inbox))

        (self.inbox / "old.txt").unlink()
        (self.inbox / "new.txt").write_text(
            "Новый файл", encoding="utf-8"
        )

        result = main.main(str(self.inbox))

        self.assertEqual(result, 0)

        report = self.report_file.read_text(encoding="utf-8")
        self.assertIn("Появились: new.txt", report)
        self.assertIn("Исчезли: old.txt", report)

    # Тест 3. Отсутствие папки
    def test_missing_folder(self):
        missing = self.test_path / "Несуществующая"

        result = main.main(str(missing))

        self.assertEqual(result, 3)

        report = self.report_file.read_text(encoding="utf-8")
        self.assertIn("Папка не найдена", report)


if __name__ == "__main__":
    unittest.main()
