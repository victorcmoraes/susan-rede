"""Liga o Wi-Fi do voucher no mar e desliga na costa, usando a Starlink terrestre como sinal."""

MODES = ("auto", "observar", "ligado", "desligado")
STABLE_CHECKS = 3  # checagens seguidas com a terrestre online para desligar


def normalize_mode(mode):
    mode = (mode or "").strip().lower()
    return mode if mode in MODES else "observar"


def desired_state(mode, online, streak):
    """Estado que o Wi-Fi deveria ter (True/False) ou None se não há base para decidir."""
    mode = normalize_mode(mode)
    if mode == "ligado":
        return True
    if mode == "desligado":
        return False
    if online is False:
        return True
    if online is True and streak >= STABLE_CHECKS:
        return False
    return None


def decide(mode, online, enabled, streak):
    """Retorna (estado a aplicar ou None para não mexer, novo streak)."""
    if online is True:
        streak += 1
    elif online is False:
        streak = 0
    want = desired_state(mode, online, streak)
    if normalize_mode(mode) == "observar" or want is None or want == enabled:
        return None, streak
    return want, streak


def terrestre_online(api, gateway_mac):
    """Resultado da online detection do roteador na WAN/LAN2.

    Não usar internetState: em 03/12 ele ficou 1 por horas com a terrestre morta e o roteador já em failover.
    """
    for port in api.get(f"gateways/{gateway_mac}/wan-status") or []:
        if port.get("name") == "WAN/LAN2":
            detection = port.get("onlineDetection")
            return None if detection is None else detection == 1
    return None


def ssid_enabled(api, ssid_id):
    """Estado do SSID no site. Não usar o override do AP: ele continua True com a rede desligada."""
    for wlan in api.get("wireless-network/wlans") or []:
        page = api.get(f"wireless-network/wlans/{wlan.get('wlanId')}/ssids?page=1&pageSize=100") or {}
        for item in page.get("data", []) if isinstance(page, dict) else page:
            if item.get("ssidId") == ssid_id:
                return bool(item.get("ssidEnable"))
    return None


def set_ssid(api, ssid_id, enable):
    api.patch(f"wireless-network/ssids/{ssid_id}/enable", {"ssidEnable": bool(enable)})
