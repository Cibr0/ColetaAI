"""Carregamento do modelo treinado e inferência."""
import os
from pathlib import Path

import torch
import torch.nn as nn
from torchvision import models

RAIZ = Path(__file__).resolve().parent.parent
NOME = "mobilenetv3_coletacerta.pth"
DISPOSITIVO = torch.device("cpu")


def _localizar_modelo() -> Path:
    candidatos = []
    if os.getenv("MODEL_PATH"):
        candidatos.append(Path(os.environ["MODEL_PATH"]))
    candidatos += [RAIZ / "models" / NOME, RAIZ / NOME]
    for c in candidatos:
        if c.is_file():
            return c
    raise FileNotFoundError(
        "Modelo não encontrado. Coloque o arquivo em models/ ou defina MODEL_PATH. "
        "Procurado em: " + ", ".join(str(c) for c in candidatos)
    )


def _carregar_modelo():
    checkpoint = torch.load(_localizar_modelo(), map_location=DISPOSITIVO, weights_only=True)
    m = models.mobilenet_v3_small(weights=None)
    m.classifier[3] = nn.Linear(m.classifier[3].in_features, 2)
    m.load_state_dict(checkpoint["modelo"])
    m.to(DISPOSITIVO).eval()
    classes = checkpoint["classes"]
    assert set(classes) == {"valida", "invalida"}, f"Classes inesperadas: {classes}"
    return m, classes


# Executado uma única vez, na inicialização
modelo, CLASSES = _carregar_modelo()


def classificar(tensor: torch.Tensor) -> dict:
    with torch.no_grad():
        probs = torch.softmax(modelo(tensor.to(DISPOSITIVO)), dim=1)[0]
    return {
        "classificacao": CLASSES[probs.argmax().item()],
        "probabilidades": {c: round(probs[i].item(), 4) for i, c in enumerate(CLASSES)},
    }
