"""Cliente mínimo da Omada Open API (stdlib)."""
import http.client
import json
import os
import urllib.error
import urllib.request


class OmadaError(Exception):
    """Falha ao falar com o Omada. A mensagem nunca inclui credenciais."""


class Omada:
    def __init__(self, base, omadac_id, site_id, client_id, client_secret):
        self.base = base.rstrip("/")
        self.oid = omadac_id
        self.site = site_id
        self._token = self._authorize(client_id, client_secret)

    @classmethod
    def from_env(cls):
        try:
            return cls(*(os.environ[k].strip() for k in (
                "OMADA_BASE_URL", "OMADA_ID", "OMADA_SITE_ID", "OMADA_CLIENT_ID", "OMADA_CLIENT_SECRET")))
        except KeyError as e:
            raise OmadaError(f"variável de ambiente ausente: {e.args[0]}") from None

    def _request(self, method, url, body=None, auth=True):
        headers = {"Content-Type": "application/json"}
        if auth:
            headers["Authorization"] = f"AccessToken={self._token}"
        req = urllib.request.Request(url, method=method, headers=headers,
                                     data=json.dumps(body).encode() if body is not None else None)
        try:
            data = json.loads(urllib.request.urlopen(req, timeout=30).read())
        except (OSError, http.client.HTTPException, ValueError) as e:
            raise OmadaError(f"{method} falhou: {type(e).__name__}") from None
        if data.get("errorCode") != 0:
            raise OmadaError(f"{method} errorCode {data.get('errorCode')}")
        return data.get("result")

    def _authorize(self, client_id, client_secret):
        url = f"{self.base}/openapi/authorize/token?grant_type=client_credentials"
        body = {"omadacId": self.oid, "client_id": client_id, "client_secret": client_secret}
        return self._request("POST", url, body, auth=False)["accessToken"]

    def _url(self, path, version):
        return f"{self.base}/openapi/{version}/{self.oid}/sites/{self.site}/{path}"

    def get(self, path, version="v1"):
        return self._request("GET", self._url(path, version))

    def patch(self, path, body, version="v1"):
        self._request("PATCH", self._url(path, version), body)
