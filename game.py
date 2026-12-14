# лабиринт, генераторы и главный цикл игры.
from models import Item, Room, MonsterRoom, Player   # модели
from storage import SaveManager                      # JSON-сейв


class Labyrinth:
    """Хранит карту и игрока; ведёт цикл и отдаёт генераторы."""

    def __init__(self, save_path="labyrinth_save.json"):
        # Создаём предметы (объекты Item).
        sword = Item("sword", "острый меч против Минотавра")
        thread = Item("thread", "клубок нити, чтобы не заблудиться")
        # Карта лабиринта; hall — MonsterRoom (Минотавр), меч лежит в trap.
        self.rooms = {
            "start": Room("start", "Вы у входа в лабиринт. Стены покрыты мхом.",
                          exits={"north": "corridor1"}),
            "corridor1": Room("corridor1", "Длинный коридор. Паутина свисает с потолка.",
                              exits={"south": "start", "east": "corridor2"}),
            "corridor2": Room("corridor2", "Перекрёсток.",
                              exits={"west": "corridor1", "north": "trap", "south": "hall"},
                              items={"thread": thread}),
            "trap": Room("trap", "Опасное место. На полу блестит меч.",
                         exits={"south": "corridor2"}, items={"sword": sword}),
            "hall": MonsterRoom("hall", "Огромный зал с колоннами. Здесь Минотавр.",
                                exits={"west": "corridor2", "east": "exit"}),
            "exit": Room("exit", "Выход из лабиринта. Дневной свет слепит глаза.",
                         exits={"west": "hall"}),
        }
        self.player = Player("Тесей")       # игрок с пустым инвентарём
        self.current = "start"              # стартовая комната
        self.player.mark_visited("start")   # сразу отмечаем старт посещённым
        self.save_manager = SaveManager(save_path)

    @property
    def monster_defeated(self):
        # Флаг победы над Минотавром берём из комнаты hall (для сейва).
        return self.rooms["hall"].monster_defeated

    # --- генераторы (требование лаб. 6) ---
    def visited_rooms(self):
        # Генератор посещённых комнат (sorted для стабильного порядка).
        return (r for r in sorted(self.player.visited_rooms))

    def unvisited_rooms(self):
        # Генератор с условием: комнаты, которых нет среди посещённых.
        return (r for r in self.rooms if r not in self.player.visited_rooms)

    def available_exits(self):
        # Генератор с полным условием: направление годится, если цель существует.
        return (d for d, t in self.rooms[self.current].exits.items() if t in self.rooms)

    # --- игровые действия ---
    def look(self):
        room = self.rooms[self.current]     # объект текущей комнаты
        print(room.describe())              # её описание
        if room.items:                      # предметы, которые можно взять
            print("Здесь лежит:", ", ".join(room.items))

    def go(self, direction):
        room = self.rooms[self.current]
        target_name = room.exits.get(direction)   # ищем выход
        if target_name is None:                   # выхода нет
            print("Туда нельзя идти.")
            return
        target = self.rooms[target_name]
        if not target.enter(self.player):         # полиморфизм: enter сам решит
            print(f"{target.monster} преграждает путь! Без меча вход опасен.")
            return                                # предупреждение, не пускаем
        self.current = target_name                # переход состоялся
        self.player.mark_visited(target_name)     # отмечаем посещённой
        self.look()
        if self.current == "exit":                # достигли выхода
            print("Победа! Вы вышли из лабиринта Минотавра.")

    def take(self, name):
        room = self.rooms[self.current]
        if name in room.items:                    # предмет действительно здесь
            self.player.add_item(name)            # в инвентарь
            del room.items[name]                  # и исчез из комнаты
            print("Вы взяли:", name)
        else:
            print("Здесь нечего брать.")

    def stats(self):
        print("Комната:", self.current)
        print("Посещено:", len(self.player.visited_rooms))
        print("Инвентарь:", ", ".join(sorted(self.player.inventory)) or "пусто")
        print("Минотавр побеждён:", self.monster_defeated)

    def show_visited(self):
        print("Посещённые:")
        for r in self.visited_rooms():            # генератор посещённых
            print(" -", r)
        print("Непосещённые:", ", ".join(self.unvisited_rooms()) or "нет")
        print("Выходы:", ", ".join(self.available_exits()) or "нет")

    def save(self):
        self.save_manager.save(self)              # делегируем запись
        print("Сохранено в", self.save_manager.path)

    def load(self):
        try:
            data = self.save_manager.load()       # битый файл даст ValueError
        except (ValueError, OSError) as e:
            print("Не удалось загрузить:", e)
            return
        if data["current_room"] not in self.rooms:
            print("Неизвестная комната в сохранении.")
            return
        self.current = data["current_room"]       # позиция
        self.player.restore(data["inventory"], data["visited"])  # инвентарь + посещённые
        self.rooms["hall"].monster_defeated = data["minotaur_defeated"]  # флаг монстра
        print("Загружено.")
        self.look()


def play():
    game = Labyrinth()                            # создаём мир
    print("Лабиринт Минотавра. Найдите меч и выйдите. Команды: help.")
    game.look()
    while True:                                   # главный цикл
        try:
            command = input("\n> ").strip().lower()
        except (EOFError, KeyboardInterrupt):     # Ctrl+D / Ctrl+C без traceback
            print("\nИгра прервана.")
            break
        if not command:
            continue                              # пустой ввод игнорируем
        parts = command.split()
        action = parts[0]                         # команда
        arg = parts[1] if len(parts) > 1 else ""  # аргумент
        if action == "help":
            print("help, look, go <north/south/east/west>, take <предмет>,")
            print("stats, visited, save, load, exit")
        elif action == "look":
            game.look()
        elif action == "go":
            game.go(arg)
        elif action == "take":
            game.take(arg)
        elif action == "stats":
            game.stats()
        elif action == "visited":
            game.show_visited()
        elif action == "save":
            game.save()
        elif action == "load":
            game.load()
        elif action == "exit":
            print("Вы покинули лабиринт.")
            break
        else:
            print("Неизвестная команда. Введите help.")