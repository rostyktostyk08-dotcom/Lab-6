from types import SimpleNamespace

import pytest

from models import Player
from storage import SaveManager


def make_game(visited):
    # Двойник игры: SaveManager нужны current, player и monster_defeated.
    player = Player("Тест")
    for room in visited:
        player.mark_visited(room)
    player.add_item("sword")
    return SimpleNamespace(current="hall", player=player, monster_defeated=True)


# Сохранение/загрузка на разных наборах посещённых; tmp_path — временная папка.
@pytest.mark.parametrize("visited", [
    {"start"},
    {"start", "corridor1", "corridor2"},
    {"start", "corridor1", "corridor2", "trap", "hall", "exit"},
])
def test_save_load(tmp_path, visited):
    manager = SaveManager(tmp_path / "labyrinth_save.json")
    manager.save(make_game(visited))
    data = manager.load()
    assert data["current_room"] == "hall"
    assert set(data["visited"]) == visited
    assert data["inventory"] == ["sword"]
    assert data["minotaur_defeated"] is True


# Битый/неполный файл -> ValueError (pytest.raises).
@pytest.mark.parametrize("content", [
    "{broken json",
    '{"current_room": "start"}',
    '[]',
    '{"current_room":"start","inventory":[],"visited":[],"minotaur_defeated":"yes"}',
])
def test_load_invalid(tmp_path, content):
    path = tmp_path / "labyrinth_save.json"
    path.write_text(content, encoding="utf-8")
    with pytest.raises(ValueError):
        SaveManager(path).load()