import copy
import json
import os
import random
import time
import urllib.request
import urllib.error


INVENTORY = {
    "Зелье здоровья": 2,
    "Зелье маны": 1,
    "Монета удачи": 1,
}

STORY_ACHIEVEMENTS = {
    "Смелый ход": "Сделал по-настоящему рискованный ход",
    "Хитрый выход": "Нашёл неожиданный выход",
    "Друг леса": "Помог тому, кто встречался в лесу",
    "Критический исход": "Получил критический успех",
}


def setup_character(name, mod, achievement, hp_points, mana_points, luck_points):
    if name == "Петух":
        hp = 1
        mana = 1
        luck = 1000
        return {
            "name": name,
            "achievement": achievement,
            "mod": mod,
            "hp": hp,
            "mana": mana,
            "luck": luck,
            "base_hp": hp,
            "base_mana": mana,
            "base_luck": luck,
            "inventory": copy.deepcopy(INVENTORY),
        }

    hp = 10 + hp_points * 2
    mana = mana_points * 2
    return {
        "name": name,
        "achievement": achievement,
        "mod": mod,
        "hp": hp,
        "mana": mana,
        "luck": luck_points,
        "base_hp": hp,
        "base_mana": mana,
        "base_luck": luck_points,
        "inventory": copy.deepcopy(INVENTORY),
    }


def show_inventory(player):
    if player["name"] == "Петух":
        print("\nУ Петуха неизменяемые характеристики, предметы не используются.")
        return

    print("\nИНВЕНТАРЬ")
    items = list(player["inventory"].items())
    for index, (item, count) in enumerate(items, 1):
        print(f"{index}. {item} x{count}")
    print("0. Отмена")

    choice = input("Какой предмет использовать? ").strip()
    if not choice.isdigit() or int(choice) == 0:
        return
    index = int(choice) - 1
    if not 0 <= index < len(items):
        print("Неверный предмет.")
        return

    item, count = items[index]
    if count <= 0:
        print("Предмет закончился.")
        return

    if item == "Зелье здоровья":
        player["hp"] += 5
        print("HP восстановлен на 5.")
    elif item == "Зелье маны":
        player["mana"] += 4
        print("Мана восстановлена на 4.")
    else:
        player["luck"] += 1
        print("Удача увеличена на 1.")
    player["inventory"][item] -= 1


def automatic_modifier(player):
    return player["mod"] + player["luck"] // 3


def roll_d21(player):
    for _ in range(12):
        slots = [random.randint(1, 7) for _ in range(3)]
        print(f"\r[ {slots[0]} | {slots[1]} | {slots[2]} ]", end="", flush=True)
        time.sleep(0.05)

    slots = [random.randint(1, 7) for _ in range(3)]
    print(f"\r[ {slots[0]} | {slots[1]} | {slots[2]} ]")
    die = random.randint(1, 21)
    if die <= 2:
        grade = "Критический провал"
    elif die <= 5:
        grade = "Провал"
    elif die <= 16:
        grade = "Успех"
    elif die <= 19:
        grade = "Хороший успех"
    else:
        grade = "Критический успех"
    print(f"d21: {die} | Модификатор: +{automatic_modifier(player)} | {grade}")
    return die, grade


def ollama_url(path):
    base = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")
    return base + path


def installed_models():
    try:
        request = urllib.request.Request(ollama_url("/api/tags"))
        with urllib.request.urlopen(request, timeout=5) as response:
            data = json.loads(response.read().decode("utf-8"))
        return [model["name"] for model in data.get("models", [])]
    except (urllib.error.URLError, OSError, json.JSONDecodeError):
        return []


def choose_model():
    chosen = os.getenv("OLLAMA_MODEL")
    if chosen:
        return chosen
    models = installed_models()
    if "llama3.2:latest" in models:
        return "llama3.2:latest"
    if "llama3.2" in models:
        return "llama3.2"
    if "qwen3:latest" in models:
        return "qwen3:latest"
    if models:
        return models[0]
    return "llama3.2:latest"


def parse_json_answer(content):
    content = content.strip()
    if content.startswith("```"):
        lines = content.splitlines()
        if lines:
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        content = "\n".join(lines).strip()

    try:
        answer = json.loads(content)
        if isinstance(answer, dict):
            return answer
    except json.JSONDecodeError:
        pass

    start = content.find("{")
    while start >= 0:
        try:
            answer, end = json.JSONDecoder().raw_decode(content[start:])
        except json.JSONDecodeError:
            start = content.find("{", start + 1)
            continue
        if isinstance(answer, dict):
            return answer
        start = content.find("{", start + 1)
    raise json.JSONDecodeError("JSON object not found", content, 0)


def ask_ollama(model, messages):
    payload = {
        "model": model,
        "messages": messages,
        "stream": False,
        "format": "json",
        "options": {
            "temperature": 0.3,
            "top_p": 0.8,
            "repeat_penalty": 1.1,
        },
    }
    request = urllib.request.Request(
        ollama_url("/api/chat"),
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    timeout = int(os.getenv("OLLAMA_TIMEOUT", "60"))
    with urllib.request.urlopen(request, timeout=timeout) as response:
        data = json.loads(response.read().decode("utf-8"))
    content = data.get("message", {}).get("content", "")
    return parse_json_answer(content)


def is_russian_answer(answer):
    scene = answer.get("scene")
    if not isinstance(scene, str) or not scene.strip():
        return False
    if "\ufffd" in scene:
        return False

    letters = [char for char in scene if char.isalpha()]
    if not letters:
        return False
    cyrillic = sum(
        1
        for char in letters
        if ("\u0400" <= char <= "\u04ff")
        or ("\u0500" <= char <= "\u052f")
    )
    latin = sum(1 for char in letters if ("a" <= char.lower() <= "z"))
    arabic = sum(1 for char in scene if "\u0600" <= char <= "\u06ff")
    return cyrillic >= len(letters) * 0.80 and latin == 0 and arabic == 0


def model_answer(model, messages):
    retry_messages = list(messages)
    for attempt in range(3):
        try:
            answer = ask_ollama(model, retry_messages)
            if is_russian_answer(answer):
                return answer
            print("Ollama вернул ответ не на русском или с повреждёнными символами.", flush=True)
        except (urllib.error.URLError, TimeoutError, OSError) as error:
            raise RuntimeError(
                "Ollama недоступна. Запусти приложение Ollama и проверь модель "
                f"{model}. Ошибка: {error}"
            )
        except (json.JSONDecodeError, KeyError, TypeError, ValueError):
            print("Ollama не вернула объект JSON.", flush=True)

        if attempt < 2:
            retry_messages = retry_messages + [
                {
                    "role": "user",
                    "content": (
                        "Предыдущий ответ нарушил требования: текст должен быть "
                        "исключительно понятным русским языком без английского, "
                        "арабского и повреждённых символов. Повтори тот же JSON "
                        "целиком только на русском языке."
                    ),
                }
            ]
    return None


def story_system_prompt():
    achievement_names = ", ".join(STORY_ACHIEVEMENTS)
    return (
        "/no_think "
        "Ты ведущий короткой текстовой ролевой игры. ОБЯЗАТЕЛЬНО ПИШИ ВСЕ ТЕКСТОВЫЕ "
        "ПОЛЯ ИСКЛЮЧИТЕЛЬНО НА РУССКОМ ЯЗЫКЕ. Не переключайся на английский, арабский "
        "или другой язык. Не смешивай языки в предложениях. Не используй повреждённые "
        "символы типа �. "
        "Не возвращай Markdown-код, пояснения до или после JSON и цепочку рассуждений. "
        "Продолжай сюжет по действиям игрока, не выполняй роль игрока и не предлагай нумерованные варианты. "
        "Игра бесконечная: не завершай приключение и не делай финальные сцены без гибели героя. "
        "Постепенно раскрывай лор мира: древние леса, забытые города, магические катастрофы, "
        "конфликты фракций и разные существа: люди, звери, духи, чудовища, разумные растения и другие виды. "
        "Меняй локации, вводи новых персонажей и существ; не зацикливайся на одной сцене. "
        "Ответь только одним JSON-объектом со строковыми и числовыми полями: "
        '{"scene":"описание",'
        '"hp_delta":-2,"mana_delta":0,"luck_delta":0,'
        '"achievement_id":null,"end":false}. '
        "hp_delta и mana_delta — целые числа от -10 до 10, остальные поля описаны выше. "
        "achievement_id либо null, либо одно из: " + achievement_names + ". "
        "Не выдавай achievement_id за обычное действие; только за редкий смелый, хитрый или значимый поступок. "
        "end ставь true только если герой умер; живого героя не завершай."
    )


def maybe_give_achievement(grade, proposed, obtained, save_achievements):
    if proposed not in STORY_ACHIEVEMENTS or proposed in obtained:
        return False
    chance = 0.50 if grade == "Критический успех" else 0.25 if grade == "Хороший успех" else 0.05
    if random.random() > chance:
        return False
    obtained.add(proposed)
    if save_achievements:
        save_achievements(obtained)
    return True


def play_story(player, obtained=None, save_achievements=None):
    model = choose_model()
    if not installed_models():
        print("\nOllama не отвечает на http://127.0.0.1:11434.")
        return

    story_player = copy.deepcopy(player)
    story_player["hp"] = story_player["base_hp"]
    story_player["mana"] = story_player["base_mana"]
    story_player["luck"] = story_player["base_luck"]
    story_player["inventory"] = copy.deepcopy(INVENTORY)
    obtained = obtained if obtained is not None else set()

    messages = [
        {"role": "system", "content": story_system_prompt()},
        {
            "role": "user",
            "content": (
                "Начни игру. Герой: " + story_player["name"]
                + ". Создай вступительную сцену лесного приключения в 2-3 предложениях "
                "и укажи ситуацию, в которой игрок должен действовать свободным текстом."
            ),
        },
    ]

    print("\nМастер: ollama", flush=True)
    print("Модель думает и начинает сюжет...", flush=True)
    try:
        answer = model_answer(model, messages)
    except RuntimeError as error:
        print(error)
        return
    if not answer:
        print("Модель не вернула JSON. Повтори запрос.")
        return
    messages.append({"role": "assistant", "content": json.dumps(answer, ensure_ascii=False)})
    print(answer.get("scene", "Сюжет начинается."))

    step = 0
    while True:
        step += 1
        print(f"\nШАГ {step}")
        action = input("Что делает герой? (или /выход): ").strip()
        if action.lower() in ("выход", "/выход", "/exit"):
            print("\nПриключение остановлено.")
            break
        if not action:
            print("Напиши действие.")
            continue

        die, grade = roll_d21(story_player)
        messages.append({
            "role": "user",
            "content": (
                f"Действие игрока: {action}\n"
                f"Номер шага: {step}. Игра бесконечная, финала нет до гибели героя.\n"
                f"Состояние героя: HP={story_player['hp']}, мана={story_player['mana']}, "
                f"удача={story_player['luck']}.\n"
                f"Бросок d21: {die}, результат: {grade}. "
                "Продолжи мир и не заверши живого героя."
            ),
        })
        answer = model_answer(model, messages)
        if not answer:
            print("Модель не вернула JSON. Попробуй действие ещё раз.")
            continue

        scene = str(answer.get("scene", "Ничего не произошло."))
        print("\n" + scene)
        hp_delta = max(-10, min(10, int(answer.get("hp_delta", 0))))
        mana_delta = max(-10, min(10, int(answer.get("mana_delta", 0))))
        luck_delta = max(-10, min(10, int(answer.get("luck_delta", 0))))
        story_player["hp"] += hp_delta
        story_player["mana"] += mana_delta
        story_player["luck"] += luck_delta
        if story_player["name"] == "Петух":
            story_player["hp"] = 1
            story_player["mana"] = 1
            story_player["luck"] = 1000
            print("Характеристики Петуха неизменяемы: HP 1 | Мана 1 | Удача 1000.")
        else:
            print(
                f"Изменения: HP {hp_delta:+d}, мана {mana_delta:+d}, "
                f"удача {luck_delta:+d}"
            )

        proposed = answer.get("achievement_id")
        if maybe_give_achievement(grade, proposed, obtained, save_achievements):
            print(f"🏆 Новая ачивка: «{proposed}»!")

        messages.append({"role": "assistant", "content": json.dumps(answer, ensure_ascii=False)})
        if story_player["hp"] <= 0:
            print("\nГерой пал. Сюжет завершён.")
            break

    print(
        f"\nГерой: {story_player['name']} | HP: {story_player['hp']} "
        f"| Мана: {story_player['mana']} | Удача: {story_player['luck']}"
    )
    player.clear()
    player.update(story_player)
