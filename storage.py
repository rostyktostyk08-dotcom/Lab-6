# SaveManager — чтение/запись сейва лабиринта.
import json

REQUIRED_KEYS = ("current_room", "inventory", "visited", "minotaur_defeated")


class SaveManager:
    """Пишет и читает labyrinth_save.json; любая проблема -> ValueError."""

    def __init__(self, path="labyrinth_save.json"):
        self.path = path                      # тесты подставляют tmp_path

    def save(self, game):
        data = {
            "current_room": game.current,
            "inventory": sorted(game.player.inventory),      # frozenset -> список
            "visited": sorted(game.player.visited_rooms),    # стабильный порядок
            "minotaur_defeated": bool(game.monster_defeated),
        }
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load(self):
        with open(self.path, encoding="utf-8") as f:
            data = json.load(f)               # битый JSON сам даст ValueError
        if not isinstance(data, dict):
            raise ValueError("Сейв должен быть объектом JSON")
        for key in REQUIRED_KEYS:
            if key not in data:
                raise ValueError("Нет поля: " + key)
        if not isinstance(data["current_room"], str):
            raise ValueError("Некорректная комната")
        for key in ("inventory", "visited"):
            if not isinstance(data[key], list):
                raise ValueError("Некорректное поле: " + key)
        if not isinstance(data["minotaur_defeated"], bool):
            raise ValueError("Некорректный флаг Минотавра")
        return data