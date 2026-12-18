"""Gera as imagens do instalador (Inno Setup) a partir da identidade visual
do Vizzo em `assets/`: painel lateral das telas de boas-vindas
e conclusão, e a imagem pequena do topo das demais telas.

Rodar da raiz do repositório, só quando a marca mudar:

    python scripts\\gerar_imagens_instalador.py

Saída em `assets/instalador/`, em várias escalas para ficar nítido em
qualquer DPI (o Inno escolhe a mais próxima)."""
import os

from PIL import Image, ImageDraw, ImageEnhance

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(RAIZ, "assets")
SAIDA = os.path.join(ASSETS, "instalador")

FUNDO = (8, 26, 32)          # #081A20, fundo das telas do Vizzo
PETROLEO = (16, 71, 92)      # #10475C, azul primário da marca
DOURADO = (188, 169, 133)    # #BCA985, dourado primário da marca

ESCALAS = [1.0, 1.25, 1.5, 1.75, 2.0, 2.25, 2.5]
LATERAL = (164, 314)         # tamanho de referência do Inno (100% DPI)
PEQUENA = (58, 58)


def _abrir(nome):
    return Image.open(os.path.join(ASSETS, nome))


def _cobrir(img, largura, altura, foco_x=0.5):
    """Redimensiona cobrindo a área e recorta (como `object-fit: cover`)."""
    escala = max(largura / img.width, altura / img.height)
    img = img.resize((round(img.width * escala), round(img.height * escala)), Image.LANCZOS)
    x = round((img.width - largura) * foco_x)
    y = (img.height - altura) // 2
    return img.crop((x, y, x + largura, y + altura))


def _degrade_vertical(largura, altura, cor, alfa_topo, alfa_base):
    camada = Image.new("RGBA", (largura, altura), cor + (0,))
    desenho = ImageDraw.Draw(camada)
    for y in range(altura):
        a = round(alfa_topo + (alfa_base - alfa_topo) * y / max(1, altura - 1))
        desenho.line([(0, y), (largura, y)], fill=cor + (a,))
    return camada


def _logo(nome, largura):
    logo = _abrir(nome).convert("RGBA")
    return logo.resize((largura, round(logo.height * largura / logo.width)), Image.LANCZOS)


def painel_lateral(escala):
    """Fachada da Cadari escurecida, logo do Vizzo no alto e da Cadari embaixo,
    com um filete dourado na borda direita."""
    largura, altura = round(LATERAL[0] * escala), round(LATERAL[1] * escala)
    foto = _cobrir(_abrir("fundo_login.jpg").convert("RGB"), largura, altura, foco_x=0.35)
    foto = ImageEnhance.Brightness(foto).enhance(0.55).convert("RGBA")
    foto.alpha_composite(_degrade_vertical(largura, altura, FUNDO, 150, 235))

    vizzo = _logo("logo_vizzo_login.png", round(largura * 0.74))
    foto.alpha_composite(vizzo, ((largura - vizzo.width) // 2, round(altura * 0.12)))
    cadari = _logo("logo_cadari_branco.png", round(largura * 0.52))
    foto.alpha_composite(cadari, ((largura - cadari.width) // 2, altura - cadari.height - round(altura * 0.06)))

    ImageDraw.Draw(foto).rectangle([largura - max(2, round(3 * escala)), 0, largura, altura], fill=DOURADO + (255,))
    return foto.convert("RGB")


def imagem_pequena(escala):
    """Ícone do Vizzo sobre o fundo escuro das telas."""
    lado = round(PEQUENA[0] * escala)
    img = Image.new("RGBA", (lado, lado), FUNDO + (255,))
    icone = _abrir("icone_cadari_vizzo.png").convert("RGBA")
    icone.thumbnail((round(lado * 0.82), round(lado * 0.82)), Image.LANCZOS)
    img.alpha_composite(icone, ((lado - icone.width) // 2, (lado - icone.height) // 2))
    return img.convert("RGB")


def gerar():
    os.makedirs(SAIDA, exist_ok=True)
    for escala in ESCALAS:
        sufixo = f"{round(escala * 100)}"
        painel_lateral(escala).save(os.path.join(SAIDA, f"lateral_{sufixo}.png"), optimize=True)
        imagem_pequena(escala).save(os.path.join(SAIDA, f"pequena_{sufixo}.png"), optimize=True)
    print("Imagens geradas em", SAIDA)


if __name__ == "__main__":
    gerar()
