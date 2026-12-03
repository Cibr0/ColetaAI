import io

import pytest
from PIL import Image

try:
    from fastapi.testclient import TestClient
    from api.main import app
except FileNotFoundError:
    pytest.skip("modelo .pth ausente", allow_module_level=True)

client = TestClient(app)


def _jpeg(tamanho=(64, 64)):
    buf = io.BytesIO()
    Image.new("RGB", tamanho, (120, 90, 60)).save(buf, "JPEG")
    return buf.getvalue()


def test_health():
    assert client.get("/health").json() == {"status": "healthy"}


def test_rejeita_vazio():
    r = client.post("/validar-foto", files={"imagem": ("a.jpg", b"", "image/jpeg")})
    assert r.status_code == 400


def test_rejeita_nao_imagem():
    r = client.post("/validar-foto", files={"imagem": ("a.txt", b"ola", "text/plain")})
    assert r.status_code == 415


def test_classifica_imagem_valida():
    r = client.post("/validar-foto", files={"imagem": ("a.jpg", _jpeg(), "image/jpeg")})
    assert r.status_code == 200
    d = r.json()
    assert d["classificacao"] in ("valida", "invalida")
    assert abs(sum(d["probabilidades"].values()) - 1) < 0.01
