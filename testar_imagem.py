from pathlib import Path

import torch

from api.modelo import CLASSES, modelo
from preprocessamento import TRANSFORM_VAL, carregar_imagem

caminho = input("Digite o caminho da imagem: ").strip().strip('"')
if not Path(caminho).is_file():
    raise SystemExit("Imagem não encontrada!")

tensor = TRANSFORM_VAL(carregar_imagem(caminho)).unsqueeze(0)
with torch.no_grad():
    probs = torch.softmax(modelo(tensor), dim=1)[0]

print("\nRESULTADO")
print(f"Classificação: {CLASSES[probs.argmax().item()]}")
for i, classe in enumerate(CLASSES):
    print(f"{classe}: {probs[i].item():.2%}")
