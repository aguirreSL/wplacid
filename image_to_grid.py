# Script to convert an image to a pixel grid with resolution reduction
from PIL import Image
import json
import sys

def average_color(block):
    r, g, b = 0, 0, 0
    count = 0
    for pixel in block:
        pr, pg, pb = pixel[:3]
        r += pr
        g += pg
        b += pb
        count += 1
    return (r // count, g // count, b // count)

def image_to_grid(image_path, block_size=10, output_path=None):
    img = Image.open(image_path).convert('RGB')
    width, height = img.size
    pixels = img.load()
    grid = []
    for y in range(0, height, block_size):
        row = []
        for x in range(0, width, block_size):
            block = []
            for by in range(block_size):
                for bx in range(block_size):
                    px = x + bx
                    py = y + by
                    if px < width and py < height:
                        block.append(pixels[px, py])
            avg = average_color(block)
            row.append(avg)
        grid.append(row)
    if output_path:
        with open(output_path, 'w') as f:
            json.dump(grid, f)
    else:
        print(json.dumps(grid))

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python image_to_grid.py <image_path> [block_size] [output_path]")
        sys.exit(1)
    image_path = sys.argv[1]
    block_size = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    output_path = sys.argv[3] if len(sys.argv) > 3 else None
    image_to_grid(image_path, block_size, output_path)
#!/usr/bin/env python3
"""
Script para converter uma imagem em grid de pixels para o WPlacid

- Lê uma imagem (PNG/JPG) de draw/static/draw/
- Reduz a resolução (ex: cada bloco NxN vira 1 pixel)
- Gera matriz ou lista de coordenadas + cor

Uso:
    python image_to_grid.py --image draw/static/draw/sua_imagem.png --block 8 --output grid.json
"""
import os
import sys
import argparse
import json
from PIL import Image

DEFAULT_IMAGE_DIR = "draw/static/draw/"

# Paleta de cores do WPlacid (exemplo)
PALETTE = [
    (255, 105, 180), # pink xet
    (0, 255, 255),   # cyan
    (255, 255, 255), # branco
    (0, 0, 0),       # preto
    (255, 0, 0),     # vermelho
    (0, 255, 0),     # verde
    (0, 0, 255),     # azul
    # ... adicione mais se quiser
]

# Função para encontrar cor mais próxima na paleta
def closest_color(rgb):
    return min(PALETTE, key=lambda c: sum((a-b)**2 for a, b in zip(c, rgb)))

def image_to_grid(image_path, block_size=8, output_path=None):
    img = Image.open(image_path).convert('RGB')
    w, h = img.size
    grid = []
    for y in range(0, h, block_size):
        for x in range(0, w, block_size):
            block = img.crop((x, y, x+block_size, y+block_size))
            pixels = list(block.getdata())
            avg = tuple(sum(c)//len(c) for c in zip(*pixels))
            color = closest_color(avg)
            grid.append({
                "x": x//block_size,
                "y": y//block_size,
                "color": '#%02x%02x%02x' % color
            })
    if output_path:
        with open(output_path, 'w') as f:
            json.dump(grid, f, indent=2)
    return grid

def main():
    parser = argparse.ArgumentParser(description='Converter imagem para grid de pixels WPlacid')
    parser.add_argument('--image', required=True, help='Caminho da imagem (PNG/JPG)')
    parser.add_argument('--block', type=int, default=8, help='Tamanho do bloco (resolução)')
    parser.add_argument('--output', help='Arquivo de saída (JSON)')
    args = parser.parse_args()
    
    grid = image_to_grid(args.image, args.block, args.output)
    print(f'Grid gerado com {len(grid)} pixels. Exemplo:')
    print(grid[:10])

if __name__ == "__main__":
    main()
