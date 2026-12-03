import time

from susan.alerta import collect, new_problems

GW = "AA-AA-AA-AA-AA-01"
KNOWN = {"AA:AA:AA:AA:AA:10": "VoIP"}


class Fake:
    def __init__(self, router_status=1, wan=None, clients=None):
        self.router_status = router_status
        self.wan = wan if wan is not None else [
            {"name": "WAN1", "status": 1}, {"name": "WAN/LAN2", "status": 1}, {"name": "WAN/LAN3", "status": 1}]
        self.clients = clients or []

    def get(self, path, version="v1"):
        if path.startswith("devices"):
            return {"data": [{"type": "gateway", "status": self.router_status, "lastSeen": time.time() * 1000}]}
        if path.startswith("gateways/"):
            return self.wan
        if path.startswith("clients"):
            return {"data": self.clients}
        raise AssertionError(path)


def _sem_dado_sensivel(problems):
    for text in problems.values():
        assert "AA:" not in text and "192.168." not in text


def test_tudo_ok():
    assert collect(Fake(clients=[{"mac": "aa:aa:aa:aa:aa:10", "wireless": False}]), GW, KNOWN) == {}


def test_cabo_wan2_desconectado():
    wan = [{"name": "WAN1", "status": 1}, {"name": "WAN/LAN2", "status": 0}]
    p = collect(Fake(wan=wan), GW, KNOWN)
    assert list(p) == ["wan_link:WAN/LAN2"]
    assert "Terrestre" in p["wan_link:WAN/LAN2"]
    _sem_dado_sensivel(p)


def test_archer_no_switch():
    c = {"mac": "AA:AA:AA:AA:AA:99", "wireless": False, "ip": "192.168.0.77",
         "switchName": "ES205GP", "port": 5, "name": "Archer"}
    p = collect(Fake(clients=[c]), GW, KNOWN)
    assert list(p) == ["wired:AA:AA:AA:AA:AA:99"]
    assert "porta 5" in p["wired:AA:AA:AA:AA:AA:99"]
    _sem_dado_sensivel(p)


def test_wifi_nao_alerta():
    assert collect(Fake(clients=[{"mac": "AA:AA:AA:AA:AA:98", "wireless": True}]), GW, KNOWN) == {}


def test_roteador_offline_para_aqui():
    p = collect(Fake(router_status=0, wan=[{"name": "WAN1", "status": 0}]), GW, KNOWN)
    assert list(p) == ["router_offline"]


def test_new_problems_so_novos():
    assert new_problems({"a": "x"}, {"a": "x", "b": "y"}) == {"b": "y"}
    assert new_problems({"a": "x"}, {}) == {}
