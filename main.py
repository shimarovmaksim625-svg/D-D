import random
import time

CHARACTERS = {
    "1": {"name": "Вредная деваха", "mod": 2, "achievement": "Вредина"},
    "2": {"name": "Мальчик из леса", "mod": 1, "achievement": "Крип"},
    "3": {"name": "Вервольф", "mod": 2, "achievement": "Лунный волчара"},
    "4": {"name": "3 качка", "mod": 3, "achievement": "Тройной протеин"},
    "5": {"name": "Бабушка", "mod": 3, "achievement": "Опыт не пропьешь"},
    "6": {"name": "Петух", "mod": 1, "achievement": "Вы выбрали себя"},
}


def setup_character():
    print("=== ВЫБОР ПЕРСОНАЖА ===")
    for key, char in CHARACTERS.items():
        print(f"{key}. {char['name']} (бонус: +{char['mod']})")

    choice = input("\nВыбери номер персонажа: ").strip()
    char = CHARACTERS.get(choice, CHARACTERS["1"])
    print(f"\nВыбран персонаж: {char['name']}!")
    print(f"🏆 Получена ачивка: «{char['achievement']}»!\n")

    if char["name"] == "Петух":
        print("Для Петуха статы фиксированы и не требуют распределения!")
        return {
            "name": char["name"],
            "mod": char["mod"],
            "hp": 1,
            "mana": 1,
            "luck": 0,
            "hand_damage": 100,
        }

    points = 10
    print(f"=== РАСПРЕДЕЛЕНИЕ ОЧКОВ (Доступно: {points}) ===")
    while True:
        try:
            hp = int(input(f"Сколько в HP? (осталось {points}): "))
            if 0 <= hp <= points:
                points -= hp
                break
            print("Неверное количество очков.")
        except ValueError:
            print("Введи число.")

    while True:
        try:
            mana = int(input(f"Сколько в Ману? (осталось {points}): "))
            if 0 <= mana <= points:
                points -= mana
                break
            print("Неверное количество очков.")
        except ValueError:
            print("Введи число.")

    luck = points
    print(f"В Удачу автоматически уходит: {luck}\n")

    return {
        "name": char["name"],
        "mod": char["mod"],
        "hp": 10 + (hp * 2),
        "mana": mana * 2,
        "luck": luck,
        "hand_damage": 5,
    }


def roll(player):
    for _ in range(18):
        slot = [random.randint(1, 7) for _ in range(3)]
        print(f"\r[ {slot[0]} | {slot[1]} | {slot[2]} ]", end="", flush=True)
        time.sleep(0.08)

    slot = [random.randint(1, 7) for _ in range(3)]
    print(f"\r[ {slot[0]} | {slot[1]} | {slot[2]} ]")

    bonus = player["mod"] + (player["luck"] // 3)
    total = sum(slot) + bonus

    if all(x == 7 for x in slot):
        result = "JACKPOT ULTRA CRIT!"
    elif total <= 4:
        result = "Критический провал"
    elif total <= 7:
        result = "Провал"
    elif total <= 16:
        result = "Успех"
    elif total <= 19:
        result = "Хороший успех"
    else:
        result = "Критический успех"

    print(f"Сумма: {sum(slot)} (+{bonus} бонус) = {total} — {result}")


def main():
    player = setup_character()
    print(
        f"Герой: {player['name']} | HP: {player['hp']} | Мана: {player['mana']} | "
        f"Удача: {player['luck']} | Урон с руки: {player['hand_damage']}"
    )
    print("Enter — бросить, 0 — выход")

    while input("\nБросить? ").strip() != "0":
        roll(player)

    print("Пока!")


if __name__ == "__main__":
    main()