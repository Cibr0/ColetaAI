"""Gera data/processado/{treino,validacao,teste}/{valida,invalida}.

Fontes: TACO (divisão por BLOCOS de imagens consecutivas, para reduzir cenas parecidas
entre treino e teste), WasteInsight (válidas, só treino) e fotos próprias:
  data/proprias/{valida,invalida}/        -> 80% treino, 20% validação
  data/proprias_teste/{valida,invalida}/  -> 100% teste (nunca entram no treino)
"""
import csv
import random
import shutil
from collections import Counter
from pathlib import Path

random.seed(42)

BASE = Path("data")
DESTINO = BASE / "processado"
EXT = {".jpg", ".jpeg", ".png", ".webp", ".jfif"}
TAM_BLOCO = 8

if DESTINO.exists():
    shutil.rmtree(DESTINO)  # evita misturar execuções antigas

with open("classificacoes_final.csv", encoding="utf-8-sig") as f:
    registros = [r for r in csv.DictReader(f) if r["classification"] in ("valida", "invalida")]

grupos = {"treino": [], "validacao": [], "teste": []}  # (origem, classe, nome_destino)

# TACO: blocos consecutivos (mesmo batch) ficam na mesma divisão
def chave(r):
    pasta, arq = r["filename"].replace("\\", "/").split("/")
    return (int(pasta.split("_")[1]), arq)

taco = sorted((r for r in registros if r["dataset"] == "TACO"), key=chave)
blocos = [taco[i:i + TAM_BLOCO] for i in range(0, len(taco), TAM_BLOCO)]
random.shuffle(blocos)
n = len(blocos)
a, b = round(n * 0.70), round(n * 0.85)
for divisao, lote in (("treino", blocos[:a]), ("validacao", blocos[a:b]), ("teste", blocos[b:])):
    for bloco in lote:
        for r in bloco:
            origem = BASE / "TACO" / r["filename"]
            nome = f"TACO_{r['review_sheet']}_{r['image_id']}{origem.suffix}"
            grupos[divisao].append((origem, r["classification"], nome))

# WasteInsight: só válidas, só treino
for r in registros:
    if r["dataset"] == "WasteInsight" and r["review_sheet"].startswith("train") \
            and r["classification"] == "valida":
        origem = BASE / "WasteInsight" / "train" / r["filename"]
        nome = f"WasteInsight_{r['review_sheet']}_{r['image_id']}{origem.suffix}"
        grupos["treino"].append((origem, "valida", nome))


def fotos(pasta, classe):
    d = BASE / pasta / classe
    return sorted(p for p in d.iterdir() if p.suffix.lower() in EXT) if d.is_dir() else []

# Fotos próprias
for classe in ("valida", "invalida"):
    lista = fotos("proprias", classe)
    random.shuffle(lista)
    k = round(len(lista) * 0.8)
    for p in lista[:k]:
        grupos["treino"].append((p, classe, f"PROPRIA_{classe}_{p.name}"))
    for p in lista[k:]:
        grupos["validacao"].append((p, classe, f"PROPRIA_{classe}_{p.name}"))
    for p in fotos("proprias_teste", classe):
        grupos["teste"].append((p, classe, f"PROPRIA_TESTE_{classe}_{p.name}"))

if not any(n.startswith("PROPRIA_TESTE") for _, _, n in grupos["teste"]):
    print("AVISO: sem fotos em data/proprias_teste/. O teste mede só o TACO, não o seu caso real.")

for divisao, itens in grupos.items():
    for origem, classe, nome in itens:
        destino = DESTINO / divisao / classe / nome
        destino.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(origem, destino)
    print(f"\n{divisao.upper()}: {len(itens)} imagens", dict(Counter(c for _, c, _ in itens)))

print("\nDataset preparado em:", DESTINO)
