"""Uma checagem: alerta de bypass + Wi-Fi do voucher. Roda a cada 5 min no GitHub Actions."""
import json
import os
import sys

from susan import alerta, wifi
from susan.omada import Omada, OmadaError

MAX_ERRORS = 3
STATE_FILE = "state.json"
ACTION = {True: "ligar", False: "desligar", None: "nada"}


def _label(value, yes, no):
    return "sem info" if value is None else (yes if value else no)


def run(api_factory, env, state):
    """Retorna (novo estado, código de saída). Nunca loga MAC, IP, ID nem resposta da API."""
    streak = state.get("streak", 0)
    errors = state.get("errors", 0)
    prev = state.get("problems", {})
    mode = wifi.normalize_mode(env.get("WIFI_MODO"))
    try:
        api = api_factory()
        known = json.loads(env.get("KNOWN_WIRED_JSON") or "{}")
        problems = alerta.collect(api, env["OMADA_GATEWAY_MAC"], known)
        # Com o roteador offline o status da WAN é velho e o AP não recebe ordem: não mexe.
        online = None if "router_offline" in problems else wifi.terrestre_online(api, env["OMADA_GATEWAY_MAC"])
        enabled = wifi.ssid_enabled(api, env["OMADA_AP_MAC"], env["SSID_VOUCHER_ID"])
        want, streak = wifi.decide(mode, online, enabled, streak)
        if mode == "observar":
            would, _ = wifi.decide("auto", online, enabled, state.get("streak", 0))
            action = f"faria: {ACTION[would]}"
        else:
            action = f"ação: {ACTION[want]}"
            if want is not None:
                wifi.set_ssid(api, env["SSID_VOUCHER_ID"], want)
    except OmadaError as e:
        errors += 1
        print(f"Omada sem resposta ({errors}/{MAX_ERRORS}): {e}")
        return {"streak": streak, "errors": errors, "problems": prev}, int(errors >= MAX_ERRORS)

    print(f"modo: {mode} | terrestre: {_label(online, 'com internet', 'sem internet')} | "
          f"Wi-Fi voucher: {_label(enabled, 'ligado', 'desligado')} | {action} | checagens com terrestre: {streak}")
    new = alerta.new_problems(prev, problems)
    for text in new.values():
        print(f"ALERTA: {text}")
    if problems:
        print(f"problemas em aberto: {len(problems)}")
    return {"streak": streak, "errors": 0, "problems": problems}, int(bool(new))


def main():
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            state = json.load(f)
    except (OSError, ValueError):
        state = {}
    state, code = run(Omada.from_env, os.environ, state)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f)
    sys.exit(code)


if __name__ == "__main__":
    main()
