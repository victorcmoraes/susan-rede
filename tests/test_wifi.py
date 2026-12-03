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


class FakeSite:
    """Site desligou o SSID, mas o override do AP continua dizendo True (comportamento real do Omada)."""
    def get(self, path, version="v1"):
        if path == "wireless-network/wlans":
            return [{"wlanId": "W1", "name": "Default"}]
        if path.startswith("wireless-network/wlans/W1/ssids"):
            return {"data": [{"ssidId": "S1", "ssidEnable": False}, {"ssidId": "S2", "ssidEnable": True}]}
        if path.startswith("aps/"):
            return {"ssidOverrides": [{"ssidId": "S1", "ssidEnable": True}]}
        raise AssertionError(path)


def test_ssid_enabled_le_o_site_nao_o_override_do_ap():
    from susan.wifi import ssid_enabled
    assert ssid_enabled(FakeSite(), "S1") is False
    assert ssid_enabled(FakeSite(), "S2") is True
    assert ssid_enabled(FakeSite(), "S9") is None


class FakeWan:
    def __init__(self, ports):
        self.ports = ports

    def get(self, path, version="v1"):
        return self.ports


def test_terrestre_morta_com_internetstate_1_conta_offline():
    # Caso real de 03/12 16h15: internetState continuou 1, onlineDetection foi a 0 e o roteador fez failover.
    from susan.wifi import terrestre_online
    api = FakeWan([{"name": "WAN1", "internetState": 1, "onlineDetection": 1},
                   {"name": "WAN/LAN2", "internetState": 1, "onlineDetection": 0}])
    assert terrestre_online(api, "GW") is False


def test_terrestre_viva():
    from susan.wifi import terrestre_online
    assert terrestre_online(FakeWan([{"name": "WAN/LAN2", "internetState": 1, "onlineDetection": 1}]), "GW") is True


def test_terrestre_sem_campo_de_deteccao_e_sem_info():
    from susan.wifi import terrestre_online
    assert terrestre_online(FakeWan([{"name": "WAN/LAN2", "internetState": 1}]), "GW") is None
