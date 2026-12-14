# вариант 9 «Лабиринт Минотавра»: модели предметной области.

class Item:
    """Предмет: имя + описание."""

    def __init__(self, name, description):
        self.name = name                  # имя идентифицирует предмет в инвентаре и сейве
        self.description = description    # текст для вывода игроку

    def __str__(self):
        # Требование лабы: строковое представление предмета.
        # Вызывается при print(item) и f"{item}".
        return f"Предмет «{self.name}»: {self.description}"


class Room:
    """Обычная комната: описание, выходы, предметы."""

    def __init__(self, name, description, exits=None, items=None):
        self.name = name                    # идентификатор комнаты для карты и сейва
        self.description = description      # текст, который печатает look
        self.exits = dict(exits or {})      # направление -> имя соседней комнаты
        self.items = dict(items or {})      # имя -> объект Item; предмет исчезает после take

    def enter(self, player):
        # Базовое поведение: обычная комната открыта всегда.
        # player в сигнатуре нужен, чтобы совпадать с MonsterRoom.enter (полиморфизм).
        return True

    def describe(self):
        return self.description


class MonsterRoom(Room):
    """Комната с монстром: переопределённый enter (полиморфизм)."""

    def __init__(self, name, description, exits=None, items=None, monster="Минотавр"):
        super().__init__(name, description, exits, items)  # init родителя
        self.monster = monster              # имя монстра для сообщения-предупреждения
        self.monster_defeated = False       # побеждён ли монстр (для сейва)

    def enter(self, player):
        # Полиморфизм: та же сигнатура, что у Room.enter, но с проверкой меча.
        if player.has("sword"):
            self.monster_defeated = True    # меч есть — монстр побеждён, вход открыт
            return True
        return False                        # без меча вход ведёт к предупреждению/поражению


class Player:
    """Игрок. Инвентарь и посещённые комнаты скрыты (инкапсуляция)."""

    def __init__(self, name):
        self.name = name
        self._inventory = set()             # имена предметов; set сам убирает дубликаты
        self._visited_rooms = set()         # имена посещённых комнат; set = без дубликатов

    @property
    def inventory(self):
        return frozenset(self._inventory)   # неизменяемая копия: снаружи не поменять

    @property
    def visited_rooms(self):
        return frozenset(self._visited_rooms)  # неизменяемая копия посещённых

    def has(self, item):
        return item in self._inventory      # проверка меча для MonsterRoom.enter

    def add_item(self, item):
        self._inventory.add(item)           # кладём предмет в инвентарь

    def mark_visited(self, room):
        self._visited_rooms.add(room)       # метод отметки; повтор не создаёт дубликат

    def restore(self, inventory, visited):
        # Одна точка восстановления состояния из сейва (использует Labyrinth.load).
        self._inventory = set(inventory)
        self._visited_rooms = set(visited)