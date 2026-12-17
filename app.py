import json
from pathlib import Path

from game import STORY_ACHIEVEMENTS, play_story, setup_character, show_inventory


ACHIEVEMENTS_FILE = Path(__file__).resolve().parent / "achievements.json"
CHARACTERS = [
    ("Вредная деваха", 2, "Вредность"),
    ("Мальчик из леса", 1, "Крип"),
    ("Вервольф", 2, "Лунный волк"),
    ("3 качка", 3, "Сила есть"),
    ("Бабушка", 3, "Плесень"),
    ("Петух", 1, "Ничтожество"),
]


def load_achievements():
    if not ACHIEVEMENTS_FILE.exists():
        save_achievements(set())
        return set()
    try:
        data = json.loads(ACHIEVEMENTS_FILE.read_text(encoding="utf-8"))
        if isinstance(data, list):
            return set(data)
    except (json.JSONDecodeError, OSError):
        pass
    return set()


def save_achievements(obtained):
    try:
        ACHIEVEMENTS_FILE.write_text(
            json.dumps(sorted(obtained), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    except OSError as error:
        print("Не удалось сохранить ачивки:", error)


def choose_character():
    print("\nВЫБОР ПЕРСОНАЖА")
    for index, (name, mod, achievement) in enumerate(CHARACTERS, 1):
        print(f"{index}. {name} (модификатор +{mod})")

    while True:
        choice = input("Номер персонажа: ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(CHARACTERS):
            name, mod, achievement = CHARACTERS[int(choice) - 1]
            break
        print("Неверный номер.")

    if name == "Петух":
        print("У Петуха неизменяемые характеристики: HP 1 | Мана 1 | Удача 1000.")
        return setup_character(name, mod, achievement, 0, 0, 1000)

    print("Распределение 10 очков.")
    while True:
        hp_points = input("Очки в HP (0-10): ").strip()
        if hp_points.isdigit() and 0 <= int(hp_points) <= 10:
            hp_points = int(hp_points)
            break
        print("Неверное число.")

    while True:
        mana_points = input(f"Очки в ману (0-{10 - hp_points}): ").strip()
        if mana_points.isdigit() and 0 <= int(mana_points) <= 10 - hp_points:
            mana_points = int(mana_points)
            break
        print("Неверное число.")

    luck_points = 10 - hp_points - mana_points
    print(f"В удачу автоматически ушло: {luck_points}")
    return setup_character(name, mod, achievement, hp_points, mana_points, luck_points)


def show_achievements(obtained):
    print("\nАЧИВКИ")
    total = len(CHARACTERS) + len(STORY_ACHIEVEMENTS)
    print(f"Получено: {len(obtained)} из {total}")
    for name, mod, achievement in CHARACTERS:
        mark = "✓" if achievement in obtained else "?"
        print(f"{mark} {achievement}")
    for achievement, description in STORY_ACHIEVEMENTS.items():
        mark = "✓" if achievement in obtained else "?"
        print(f"{mark} {achievement} — {description}")


def main():
    obtained = load_achievements()
    player = choose_character()
    if player["achievement"] not in obtained:
        obtained.add(player["achievement"])
        save_achievements(obtained)
        print("Новая ачивка:", player["achievement"])

    while True:
        print("\nМЕНЮ")
        print(f"Герой: {player['name']} | HP: {player['hp']} | Мана: {player['mana']} | Удача: {player['luck']}")
        print("1. Начать сюжет")
        print(f"2. Ачивки ({len(obtained)}/{len(CHARACTERS) + len(STORY_ACHIEVEMENTS)})")
        print("3. Выбрать персонажа")
        print("4. Сбросить ачивки")
        print("5. Инвентарь")
        print("0. Выход")
        choice = input("Выбери действие: ").strip()

        if choice == "1":
            play_story(player, obtained, save_achievements)
        elif choice == "2":
            show_achievements(obtained)
        elif choice == "3":
            player = choose_character()
            if player["achievement"] not in obtained:
                obtained.add(player["achievement"])
                save_achievements(obtained)
                print("Новая ачивка:", player["achievement"])
        elif choice == "4":
            if input("Сбросить все ачивки? (да/нет): ").strip().lower() == "да":
                obtained.clear()
                save_achievements(obtained)
                print("Ачивки сброшены.")
        elif choice == "5":
            show_inventory(player)
        elif choice == "0":
            print("Пока!")
            break
        else:
            print("Неверный выбор.")
