from confkit.reload import restart_needed

BASE = "[server]\nlisten = 80\n[metrics]\nlisten = 9100\n"


def test_changed_address_needs_a_restart():
    assert restart_needed(BASE, BASE.replace("80", "81")) is True


def test_other_key_needs_no_restart():
    assert restart_needed(BASE, BASE + "interval = 5\n") is False


def test_comment_that_names_the_key_needs_no_restart():
    assert restart_needed(BASE, BASE.replace("listen = 80", "# listen on the public port\nlisten = 80")) is False


def test_spacing_needs_no_restart():
    assert restart_needed(BASE, BASE.replace("listen = 80", "listen=80")) is False


def test_quotes_need_no_restart():
    assert restart_needed(BASE, BASE.replace("listen = 80", 'listen = "80"')) is False


def test_listen_of_another_section_needs_no_restart():
    assert restart_needed(BASE, BASE.replace("9100", "9200")) is False
