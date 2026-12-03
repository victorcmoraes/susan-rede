# susan-rede

Checagem a cada 5 minutos (GitHub Actions) da rede do barco Susan, pelo Omada Open API.

- **Wi-Fi do voucher só no mar.** Com a Starlink terrestre sem internet, o Wi-Fi do voucher liga na hora. Com a terrestre com internet por 3 checagens seguidas (~15 min), ele desliga e quem estava nele cai.
- **Alerta de bypass.** Cabo de WAN fora do roteador, roteador offline ou equipamento cabeado desconhecido: a execução falha e o GitHub manda e-mail. Só avisa problema novo.

## Modo (`Settings → Secrets and variables → Actions → Variables → WIFI_MODO`)

| Valor | O que faz |
|---|---|
| `observar` (padrão) | Só loga o que faria. |
| `auto` | Liga e desliga sozinho. |
| `ligado` | Força o Wi-Fi do voucher ligado. Use se o script der problema. |
| `desligado` | Força desligado. |

Depois de mudar, rode `Actions → susan → Run workflow` para aplicar na hora.

## Configuração

Tudo sensível fica em secrets: `OMADA_BASE_URL`, `OMADA_ID`, `OMADA_SITE_ID`, `OMADA_CLIENT_ID`, `OMADA_CLIENT_SECRET`, `OMADA_GATEWAY_MAC`, `OMADA_AP_MAC`, `SSID_VOUCHER_ID`, `KNOWN_WIRED_JSON` (`{"MAC": "descrição"}`). O log é público e não mostra MAC, IP nem IDs.

Testes: `python -m pytest`.
