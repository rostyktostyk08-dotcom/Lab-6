import pytest
from models import Item, Room, MonsterRoom, Player


# 1) __str__ предмета: формат дословно.
@pytest.mark.parametrize("name,desc,expected", [
    ("sword", "острый меч", "Предмет «sword»: острый меч"),
    ("thread", "клубок нити", "Предмет «thread»: клубок нити"),
])
def test_item_str(name, desc, expected):
    assert str(Item(name, desc)) == expected


# 2) MonsterRoom.enter с мечом и без (параметризация).
@pytest.mark.parametrize("has_sword,expected", [(True, True), (False, False)])
def test_monster_room_enter(has_sword, expected):
    room = MonsterRoom("hall", "Зал с Минотавром.")
    player = Player("Тест")
    if has_sword:
        player.add_item("sword")
    assert room.enter(player) is expected
    assert room.monster_defeated is has_sword   # меч побеждает монстра


# 3) Инкапсуляция посещённых: свойство, метод отметки, без дубликатов.
def test_visited_encapsulation():
    player = Player("Тест")
    player.mark_visited("start")
    player.mark_visited("start")                # повторная отметка не дублирует
    assert player.visited_rooms == frozenset({"start"})
    assert len(player.visited_rooms) == 1
    assert isinstance(player.visited_rooms, frozenset)  # неизменяемая копия


# 4) Полиморфизм: один вызов enter для Room и MonsterRoom.
@pytest.mark.parametrize("kind,expected", [
    ("room", True), ("monster_no_sword", False), ("monster_sword", True),
])
def test_enter_polymorphism(kind, expected):
    player = Player("Тест")
    if kind == "room":
        room = Room("hall", "Зал.")
    elif kind == "monster_no_sword":
        room = MonsterRoom("hall", "Зал.")
    else:
        player.add_item("sword")
        room = MonsterRoom("hall", "Зал.")
    assert room.enter(player) is expected