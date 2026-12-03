import http.client

import pytest

from susan import omada
from susan.omada import Omada, OmadaError


@pytest.mark.parametrize("exc", [ConnectionResetError(), http.client.IncompleteRead(b"")])
def test_falha_de_rede_no_meio_vira_omada_error(monkeypatch, exc):
    def boom(*a, **k):
        raise exc
    monkeypatch.setattr(omada.urllib.request, "urlopen", boom)
    with pytest.raises(OmadaError):
        Omada("https://x", "o", "s", "id", "secret")
