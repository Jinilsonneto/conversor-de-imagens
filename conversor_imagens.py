"""
🖼️ Conversor de Imagens em Lote
================================
Converte todas as imagens de uma pasta de um formato para outro.
Suporta: .gif, .png, .jpg, .jpeg, .bmp, .webp, .tiff, .ico

Como usar:
  python conversor_imagens.py

Dependências:
  pip install Pillow
"""

import os
import sys
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    print("❌ Pillow não está instalado. Rode: pip install Pillow")
    sys.exit(1)

# ──────────────────────────────────────────────
# CONFIGURAÇÕES — edite aqui se quiser
# ──────────────────────────────────────────────
PASTA_ENTRADA   = ""          # Ex: "C:/fotos/gifs" — deixe vazio para perguntar
PASTA_SAIDA     = ""          # Ex: "C:/fotos/png"  — deixe vazio para criar automaticamente
FORMATO_ENTRADA = ""          # Ex: "gif"           — deixe vazio para perguntar
FORMATO_SAIDA   = ""          # Ex: "png"           — deixe vazio para perguntar
QUALIDADE_JPG   = 90          # Qualidade do JPEG (1–100)
# ──────────────────────────────────────────────


FORMATOS_SUPORTADOS = ["gif", "png", "jpg", "jpeg", "bmp", "webp", "tiff", "ico"]


def perguntar(prompt, opcoes=None):
    """Solicita entrada do usuário até receber uma opção válida."""
    while True:
        try:
            resposta = input(prompt).strip().lower()
            if not opcoes or resposta in opcoes:
                return resposta
            print(f"  ⚠️  Opção inválida. Escolha entre: {', '.join(opcoes)}")
        except (EOFError, KeyboardInterrupt):
            print("\n\nOperação cancelada pelo usuário.")
            sys.exit(0)


def converter_imagem(caminho_entrada: Path, caminho_saida: Path, formato_saida: str) -> bool:
    """Converte uma única imagem e retorna True se deu certo."""
    try:
        with Image.open(caminho_entrada) as img:
            # GIFs animados: pega apenas o primeiro frame
            if hasattr(img, "n_frames") and img.n_frames > 1:
                img.seek(0)

            # Normalizar modo da imagem baseado no formato de saída
            if formato_saida in ("jpg", "jpeg"):
                # JPEG não suporta transparência, precisa converter para RGB
                if img.mode in ("RGBA", "LA"):
                    # Criar fundo branco e compositar a imagem com transparência
                    fundo = Image.new("RGB", img.size, (255, 255, 255))
                    fundo.paste(img, mask=img.split()[-1])
                    img = fundo
                elif img.mode == "P":
                    # Converter palette para RGBA primeiro, depois lidar com transparência
                    img = img.convert("RGBA")
                    fundo = Image.new("RGB", img.size, (255, 255, 255))
                    fundo.paste(img, mask=img.split()[-1])
                    img = fundo
                elif img.mode != "RGB":
                    img = img.convert("RGB")
                
                img.save(caminho_saida, quality=QUALIDADE_JPG, optimize=True, progressive=True)
            
            elif formato_saida == "png":
                # PNG suporta transparência, manter modo original ou converter P para RGBA
                if img.mode == "P":
                    img = img.convert("RGBA")
                img.save(caminho_saida, optimize=True)
            
            elif formato_saida == "webp":
                # WebP suporta transparência
                if img.mode == "P":
                    img = img.convert("RGBA")
                img.save(caminho_saida, quality=QUALIDADE_JPG, method=6)
            
            else:
                # Outros formatos (bmp, tiff, ico, gif)
                if img.mode == "P" and formato_saida not in ("gif",):
                    img = img.convert("RGBA")
                img.save(caminho_saida)

        return True
    
    except FileNotFoundError:
        print(f"    ❌ Erro: Arquivo não encontrado")
        return False
    except PermissionError:
        print(f"    ❌ Erro: Permissão negada")
        return False
    except Exception as e:
        print(f"    ❌ Erro: {type(e).__name__} - {e}")
        return False


def main():
    print("\n" + "═" * 50)
    print("  🖼️  Conversor de Imagens em Lote")
    print("═" * 50 + "\n")

    # ── Pasta de entrada
    if PASTA_ENTRADA:
        pasta_entrada = Path(PASTA_ENTRADA)
    else:
        try:
            pasta_entrada = input("📂 Pasta com as imagens originais: ").strip().strip('"')
        except (EOFError, KeyboardInterrupt):
            print("\n\nOperação cancelada pelo usuário.")
            sys.exit(0)
    
    pasta_entrada = Path(pasta_entrada)
    if not pasta_entrada.is_dir():
        print(f"❌ Pasta não encontrada: {pasta_entrada}")
        sys.exit(1)

    # ── Formato de entrada
    fmt_entrada = FORMATO_ENTRADA or perguntar(
        f"🔄 Formato de entrada {FORMATOS_SUPORTADOS}: ",
        FORMATOS_SUPORTADOS
    )
    fmt_entrada = fmt_entrada.lstrip(".")

    # ── Formato de saída
    fmt_saida = FORMATO_SAIDA or perguntar(
        f"💾 Formato de saída {FORMATOS_SUPORTADOS}: ",
        FORMATOS_SUPORTADOS
    )
    fmt_saida = fmt_saida.lstrip(".")

    # ── Pasta de saída
    pasta_saida_padrao = pasta_entrada.parent / f"{pasta_entrada.name}_{fmt_saida}"
    if PASTA_SAIDA:
        pasta_saida = Path(PASTA_SAIDA)
    else:
        try:
            resposta = input(f"📁 Pasta de saída [{pasta_saida_padrao}]: ").strip().strip('"')
            pasta_saida = Path(resposta) if resposta else pasta_saida_padrao
        except (EOFError, KeyboardInterrupt):
            print("\n\nOperação cancelada pelo usuário.")
            sys.exit(0)

    pasta_saida.mkdir(parents=True, exist_ok=True)

    # ── Listar arquivos
    arquivos = sorted(pasta_entrada.glob(f"*.{fmt_entrada}"))
    if not arquivos:
        arquivos = sorted(pasta_entrada.glob(f"*.{fmt_entrada.upper()}"))

    if not arquivos:
        print(f"\n⚠️  Nenhum arquivo .{fmt_entrada} encontrado em {pasta_entrada}")
        sys.exit(0)

    print(f"\n✅ {len(arquivos)} arquivo(s) .{fmt_entrada} encontrado(s).")
    print(f"📤 Salvando .{fmt_saida} em: {pasta_saida}\n")

    # ── Converter
    ok = 0
    erros = 0
    for i, arq in enumerate(arquivos, 1):
        destino = pasta_saida / (arq.stem + f".{fmt_saida}")
        print(f"  [{i:>4}/{len(arquivos)}] {arq.name} → {destino.name}", end=" ")
        if converter_imagem(arq, destino, fmt_saida):
            print("✔")
            ok += 1
        else:
            erros += 1

    # ── Resultado
    print("\n" + "─" * 50)
    print(f"  ✅ Convertidos com sucesso : {ok}")
    if erros:
        print(f"  ❌ Erros                  : {erros}")
    print(f"  📁 Imagens salvas em      : {pasta_saida}")
    print("─" * 50 + "\n")


if __name__ == "__main__":
    main()
