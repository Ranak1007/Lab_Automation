
import sys
import json
from pathlib import Path
from datetime import datetime


# Файл для сохранения предыдущего списка файлов
STATE_FILE = Path(__file__).parent / "state.json"

# Файл отчёта
REPORT_FILE = Path(__file__).parent / "Отчёт.txt"


def get_files(folder):
    """Получает список файлов в указанной папке."""
    return sorted(
        file.name
        for file in folder.iterdir()
        if file.is_file() and not file.name.startswith(".")
    )


def main(folder_path):
    """Проверяет изменения в папке и записывает отчёт."""

    script_dir = Path(__file__).parent
    folder = Path(folder_path)

    if not folder.is_absolute():
        folder = script_dir / folder

    folder_name = folder.name
    current_time = datetime.now().strftime("%d.%m.%Y %H:%M")

    # Проверяем существование папки
    if not folder.is_dir():
        with REPORT_FILE.open("a", encoding="utf-8") as report:
            report.write(
                f"{current_time} — папка «{folder_name}»\n"
                "Папка не найдена.\n\n"
            )
        return 3

    current_files = get_files(folder)

    # Если предыдущего состояния ещё нет
    if not STATE_FILE.exists():
        message = (
            f"Первая проверка. Файлов в папке: "
            f"{len(current_files)}.\n"
        )
    else:
        with STATE_FILE.open("r", encoding="utf-8") as state:
            previous_files = set(json.load(state))

        current_set = set(current_files)

        appeared = sorted(current_set - previous_files)
        disappeared = sorted(previous_files - current_set)

        if not appeared and not disappeared:
            message = "Ничего не изменилось.\n"
        else:
            message = ""

            if appeared:
                message += "Появились: " + ", ".join(appeared) + "\n"

            if disappeared:
                message += "Исчезли: " + ", ".join(disappeared) + "\n"

    # Сохраняем текущее состояние
    with STATE_FILE.open("w", encoding="utf-8") as state:
        json.dump(current_files, state, ensure_ascii=False, indent=4)

    # Дописываем информацию в отчёт
    with REPORT_FILE.open("a", encoding="utf-8") as report:
        report.write(
            f"{current_time} — папка «{folder_name}»\n"
            f"{message}\n"
        )

    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Использование: python main.py Входящие")
        sys.exit(1)

    sys.exit(main(sys.argv[1]))
