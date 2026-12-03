import numpy as np
import torch
from PIL import Image, ImageDraw
from pathlib import Path
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
from torch.utils.data import DataLoader
from torchvision import datasets

from api.modelo import CLASSES, modelo  # mesmo carregamento usado pela API
from preprocessamento import TRANSFORM_VAL, carregar_imagem

dataset = datasets.ImageFolder("data/processado/teste", transform=TRANSFORM_VAL, loader=carregar_imagem)
assert dataset.classes == CLASSES, f"Classes diferentes: {dataset.classes} vs {CLASSES}"
idx_v = CLASSES.index("valida")

reais, probs_v = [], []
with torch.no_grad():
    for imgs, rots in DataLoader(dataset, batch_size=16, shuffle=False):
        p = torch.softmax(modelo(imgs), dim=1)
        probs_v.extend(p[:, idx_v].tolist())
        reais.extend(rots.tolist())
reais, probs_v = np.array(reais), np.array(probs_v)
previsoes = np.where(probs_v >= 0.5, idx_v, 1 - idx_v)
eh_valida = reais == idx_v

print("\nRELATÓRIO DE CLASSIFICAÇÃO")
print(classification_report(reais, previsoes, target_names=dataset.classes, digits=4))
print("MATRIZ DE CONFUSÃO\n", confusion_matrix(reais, previsoes))
print(f"\nAcurácia: {(reais == previsoes).mean():.2%} em {len(reais)} imagens")
print(f"ROC-AUC (válida): {roc_auc_score(eh_valida, probs_v):.4f}")

print("\nESCOLHA DO LIMIAR (aprova se P(válida) >= limiar)")
for t in (0.5, 0.6, 0.7, 0.8, 0.9, 0.95):
    aprov = probs_v >= t
    tp, fp = (aprov & eh_valida).sum(), (aprov & ~eh_valida).sum()
    prec = tp / aprov.sum() if aprov.sum() else float("nan")
    print(f"{t:.2f} | aprovadas {aprov.sum():3d} | aprovações indevidas {fp:3d} | "
          f"precisão {prec:.2%} | recall {tp / eh_valida.sum():.2%}")

erros = [(dataset.samples[i][0], dataset.classes[reais[i]], dataset.classes[previsoes[i]],
          probs_v[i]) for i in np.where(reais != previsoes)[0]]
print("\nIMAGENS CLASSIFICADAS INCORRETAMENTE")
for caminho, real, prev, p in erros:
    print(f"{caminho} | real: {real} | previsto: {prev} | P(válida)={p:.2%}")

if erros:
    linhas = (len(erros) + 2) // 3
    folha = Image.new("RGB", (1000, 370 * linhas + 20), "white")
    d = ImageDraw.Draw(folha)
    for i, (caminho, real, prev, _) in enumerate(erros):
        im = carregar_imagem(caminho); im.thumbnail((300, 300))
        x, y = 20 + (i % 3) * 330, 20 + (i // 3) * 370
        folha.paste(im, (x, y))
        d.text((x, y + 310), f"Real: {real} | Modelo: {prev}", fill="black")
        d.text((x, y + 330), Path(caminho).name, fill="black")
    folha.save("erros_teste.jpg")
    print("\nFolha salva em erros_teste.jpg")
