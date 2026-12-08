import random
import time


def roll():
    for _ in range(18):
        slot = [random.randint(1, 7) for i in range(3)]
        print(f"\r[ {slot[0]} | {slot[1]} | {slot[2]} ]", end="", flush=True)
        time.sleep(0.08)

    slot = [random.randint(1, 7) for i in range(3)]
    print(f"\r[ {slot[0]} | {slot[1]} | {slot[2]} ]")
    total = sum(slot)

    if slot == [7, 7, 7]:
        result = "JACKPOT ULTRA CRIT!"
    elif total <= 2:
        result = "Критический провал"
    elif total <= 5:
        result = "Провал"
    elif total <= 16:
        result = "Успех"
    elif total <= 19:
        result = "Хороший успех"
    else:
        result = "Критический успех"

    print(f"Сумма: {total} — {result}")


def main():
    print("Enter — бросить")

    while input("\nБросить? ").strip() != "0":
        roll()

    print("Пока!")


if __name__ == "__main__":
    main()
