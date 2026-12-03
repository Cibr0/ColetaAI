"""Pré-processamento único: treino, avaliação, testar_imagem.py e API usam o mesmo código."""
from PIL import Image, ImageOps
from torchvision import transforms

MEDIA = [0.485, 0.456, 0.406]
DESVIO = [0.229, 0.224, 0.225]


def para_rgb(imagem: Image.Image) -> Image.Image:
    """Corrige a rotação EXIF (fotos de celular) e converte para RGB."""
    return ImageOps.exif_transpose(imagem).convert("RGB")


def carregar_imagem(caminho) -> Image.Image:
    with Image.open(caminho) as img:
        return para_rgb(img)


TRANSFORM_VAL = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(MEDIA, DESVIO),
])

TRANSFORM_TREINO = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.RandomHorizontalFlip(),
    transforms.RandomRotation(10),
    transforms.ColorJitter(brightness=0.3, contrast=0.3, saturation=0.2),
    transforms.ToTensor(),
    transforms.Normalize(MEDIA, DESVIO),
])
