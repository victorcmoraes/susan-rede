"""Detecta bypass: cabo de WAN fora, roteador offline, equipamento cabeado desconhecido.

Os textos não trazem MAC nem IP, porque o log do Actions é público. Detalhes ficam no Omada.
"""
import time

ROUTER_STALE_SECONDS = 15 * 60
WAN_NAMES = {
    "WAN1": "Starlink Marítima",
    "WAN/LAN2": "Starlink Terrestre",
    "WAN/LAN3": "VSAT",
}


def collect(api, gateway_mac, known_wired):
    """Retorna {chave estável: texto} com o que está errado agora."""
    known = {k.upper() for k in known_wired}
    devices = (api.get("devices?page=1&pageSize=50") or {}).get("data", [])
    router = next((d for d in devices if d.get("type") == "gateway"), None)
    fresh = router and time.time() - router.get("lastSeen", 0) / 1000 < ROUTER_STALE_SECONDS
    if not (router and router.get("status") == 1 and fresh):
        return {"router_offline": "roteador do Susan offline no Omada (sem internet, desligado ou desconectado)"}

    problems = {}
    for port in api.get(f"gateways/{gateway_mac}/wan-status") or []:
        name = port.get("name")
        if name in WAN_NAMES and port.get("status") != 1:
            problems[f"wan_link:{name}"] = f"cabo da {name} ({WAN_NAMES[name]}) desconectado do roteador"

    for c in (api.get("clients?page=1&pageSize=200") or {}).get("data", []):
        mac = (c.get("mac") or "").upper()
        if c.get("wireless") or not mac or mac in known:
            continue
        where = c.get("switchName") or "rede"
        port = c.get("port")
        problems[f"wired:{mac}"] = (f"equipamento cabeado desconhecido em {where}"
                                    f"{f' porta {port}' if port else ''}")
    return problems


def new_problems(prev, cur):
    return {k: v for k, v in cur.items() if k not in prev}
