from confkit.describe import describe, main

BASE = "[server]\nlisten = 80\n"


def test_changed_value():
    assert describe(BASE, "[server]\nlisten = 81\n") == ["changed server.listen from 80 to 81"]


def test_equal_values_give_no_line():
    assert describe(BASE, '[Server]\nListen = "80" # public\n') == []


def test_added_key_and_order():
    assert describe(BASE, "name = a\n" + BASE + "backlog = 5\n") == ["added name = a", "added server.backlog = 5"]


def test_main_reads_utf_8_and_returns_1(tmp_path, capsys):
    old, new = tmp_path / "old.conf", tmp_path / "new.conf"
    old.write_text("name = a\n", encoding="utf-8")
    new.write_text("name = \u00e9\n", encoding="utf-8")
    assert main([old, new]) == 1
    assert capsys.readouterr().out == "changed name from a to \u00e9\n"


def test_removed_key():
    assert describe(BASE, "[server]\n") == ["removed server.listen (was 80)"]


def test_main_prints_nothing_and_returns_0_for_equal_files(tmp_path, capsys):
    path = tmp_path / "server.conf"
    path.write_text(BASE, encoding="utf-8")
    assert main([path, path]) == 0
    assert capsys.readouterr().out == ""
