import random
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader
from torchvision import datasets, models
from torchvision.models import MobileNet_V3_Small_Weights

from preprocessamento import TRANSFORM_TREINO, TRANSFORM_VAL, carregar_imagem

SEED = 42
random.seed(SEED); np.random.seed(SEED); torch.manual_seed(SEED)

BASE = Path("data/processado")
EPOCAS = 12
BATCH_SIZE = 16
DISPOSITIVO = torch.device("cpu")
TRANSF = {"treino": TRANSFORM_TREINO, "validacao": TRANSFORM_VAL}

imagens_ds = {f: datasets.ImageFolder(BASE / f, transform=t, loader=carregar_imagem)
              for f, t in TRANSF.items()}
carregadores = {f: DataLoader(ds, batch_size=BATCH_SIZE, shuffle=(f == "treino"), num_workers=0)
                for f, ds in imagens_ds.items()}
print("Classes:", imagens_ds["treino"].classes)

modelo = models.mobilenet_v3_small(weights=MobileNet_V3_Small_Weights.DEFAULT)
modelo.classifier[3] = nn.Linear(modelo.classifier[3].in_features, 2)
modelo = modelo.to(DISPOSITIVO)

criterio = nn.CrossEntropyLoss()
otimizador = torch.optim.AdamW(modelo.parameters(), lr=1e-4, weight_decay=1e-2)

melhor_perda = float("inf")
Path("models").mkdir(exist_ok=True)

for epoca in range(EPOCAS):
    print(f"\nÉpoca {epoca + 1}/{EPOCAS}")
    for fase in ("treino", "validacao"):
        modelo.train() if fase == "treino" else modelo.eval()
        perda_total = acertos = total = 0
        with torch.set_grad_enabled(fase == "treino"):
            for imgs, rots in carregadores[fase]:
                imgs, rots = imgs.to(DISPOSITIVO), rots.to(DISPOSITIVO)
                if fase == "treino":
                    otimizador.zero_grad()
                saidas = modelo(imgs)
                perda = criterio(saidas, rots)
                if fase == "treino":
                    perda.backward()
                    otimizador.step()
                perda_total += perda.item() * imgs.size(0)
                acertos += (saidas.argmax(1) == rots).sum().item()
                total += rots.size(0)
        perda_media, acc = perda_total / total, acertos / total
        print(f"{fase.capitalize()} - Perda: {perda_media:.4f} | Acurácia: {acc:.2%}")
        # Escolhe o checkpoint pela menor perda de validação (mais estável que acurácia em ~100 imagens)
        if fase == "validacao" and perda_media < melhor_perda:
            melhor_perda = perda_media
            torch.save({"modelo": modelo.state_dict(),
                        "classes": imagens_ds["treino"].classes},
                       "models/mobilenetv3_coletacerta.pth")
            print("  -> checkpoint salvo")

print(f"\nTreinamento concluído. Melhor perda de validação: {melhor_perda:.4f}")
print("Modelo em models/mobilenetv3_coletacerta.pth")
