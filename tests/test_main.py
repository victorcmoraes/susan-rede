import time

from susan.main import run
from susan.omada import OmadaError

ENV = {"OMADA_GATEWAY_MAC": "GW", "SSID_VOUCHER_ID": "S1",
       "KNOWN_WIRED_JSON": '{"AA:AA:AA:AA:AA:10": "VoIP"}', "WIFI_MODO": "auto"}


class Fake:
    def __init__(self, terrestre=1, wifi=False, clients=None, router=1):
        self.terrestre, self.wifi, self.clients, self.router = terrestre, wifi, clients or [], router
        self.patches = []

    def get(self, path, version="v1"):
        if path.startswith("devices"):
            return {"data": [{"type": "gateway", "status": self.router, "lastSeen": time.time() * 1000}]}
        if path.startswith("gateways/"):
            return [{"name": "WAN1", "status": 1, "internetState": 1, "onlineDetection": 1},
                    {"name": "WAN/LAN2", "status": 1, "internetState": 1, "onlineDetection": self.terrestre}]
        if path.startswith("clients"):
            return {"data": self.clients}
        if path == "wireless-network/wlans":
            return [{"wlanId": "W1"}]
        if path.startswith("wireless-network/wlans/W1/ssids"):
            return {"data": [{"ssidId": "S1", "ssidEnable": self.wifi}]}
        raise AssertionError(path)

    def patch(self, path, body, version="v1"):
        self.patches.append((path, body))
        self.wifi = body["ssidEnable"]


def boom():
    raise OmadaError("GET falhou: URLError")


def test_omada_fora_conta_e_so_a_3a_falha():
    state = {}
    for expected in (0, 0, 1):
        state, code = run(boom, ENV, state)
        assert code == expected
    assert state["errors"] == 3


def test_sucesso_zera_erros():
    state, code = run(lambda: Fake(terrestre=1, wifi=True), ENV, {"errors": 2})
    assert code == 0 and state["errors"] == 0


def test_problema_novo_sai_1_e_depois_0(capsys):
    fake = Fake(terrestre=1, wifi=True, clients=[{"mac": "AA:AA:AA:AA:AA:99", "wireless": False, "port": 5}])
    state, code = run(lambda: fake, ENV, {})
    out = capsys.readouterr().out
    assert code == 1 and "equipamento cabeado desconhecido" in out and "AA:AA" not in out
    state, code = run(lambda: fake, ENV, state)
    assert code == 0


def test_observar_so_loga(capsys):
    fake = Fake(terrestre=0, wifi=False)
    run(lambda: fake, {**ENV, "WIFI_MODO": "observar"}, {})
    assert fake.patches == [] and "faria: ligar" in capsys.readouterr().out


def test_auto_liga_quando_terrestre_cai():
    fake = Fake(terrestre=0, wifi=False)
    run(lambda: fake, ENV, {})
    assert fake.patches == [("wireless-network/ssids/S1/enable", {"ssidEnable": True})]


def test_auto_desliga_na_3a_com_terrestre():
    fake = Fake(terrestre=1, wifi=True)
    state = {}
    for _ in range(3):
        state, _ = run(lambda: fake, ENV, state)
    assert fake.patches == [("wireless-network/ssids/S1/enable", {"ssidEnable": False})]


def test_roteador_offline_nao_mexe_no_wifi():
    fake = Fake(terrestre=0, wifi=False, router=0)
    state, code = run(lambda: fake, ENV, {})
    assert fake.patches == [] and code == 1 and "router_offline" in state["problems"]


def test_desligado_no_site_nao_repete_patch():
    fake = Fake(terrestre=1, wifi=True)
    state = {}
    for _ in range(5):
        state, _ = run(lambda: fake, ENV, state)
    assert len(fake.patches) == 1


def test_no_mar_religa_depois_de_desligado():
    fake = Fake(terrestre=1, wifi=True)
    state = {}
    for _ in range(3):
        state, _ = run(lambda: fake, ENV, state)
    fake.terrestre = 0
    run(lambda: fake, ENV, state)
    assert fake.patches[-1] == ("wireless-network/ssids/S1/enable", {"ssidEnable": True})
