from susan.wifi import decide


def test_offline_liga_na_hora():
    assert decide("auto", False, False, 2) == (True, 0)


def test_online_espera_3():
    assert decide("auto", True, True, 1) == (None, 2)


def test_online_3a_desliga():
    assert decide("auto", True, True, 2) == (False, 3)


def test_ja_desligado_nao_mexe():
    assert decide("auto", True, False, 5) == (None, 6)


def test_sem_info_nao_mexe():
    assert decide("auto", None, True, 2) == (None, 2)


def test_primeira_execucao_nao_desliga():
    assert decide("auto", True, True, 0) == (None, 1)


def test_ja_ligado_offline_nao_mexe():
    assert decide("auto", False, True, 4) == (None, 0)


def test_estado_wifi_desconhecido_aplica_desejado():
    assert decide("auto", False, None, 0) == (True, 0)


def test_forcado_ligado():
    assert decide("ligado", True, False, 9) == (True, 10)


def test_forcado_desligado():
    assert decide("desligado", False, True, 0) == (False, 0)


def test_observar_nunca_mexe():
    assert decide("observar", False, False, 0)[0] is None


def test_modo_normalizado():
    assert decide(" Auto ", False, False, 0) == (True, 0)


def test_modo_invalido_vira_observar():
    assert decide("xpto", False, False, 0)[0] is None
