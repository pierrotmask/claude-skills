"""白い背景に並んだ絵（3×3・2×2・1 個）を、1 つずつ切り出してそろえる。
使い方：python3 cut-sheet.py <画像> <出力フォルダ> <名前,名前,…> [--size 192] [--check <一覧画像の場所>]
名前は左上から右へ、上の段から順に。ます目は名前の数で決まる（9・4・1 個だけ）。"""
import argparse
import os
import sys

from PIL import Image, ImageChops, ImageDraw

GRID = {9: 3, 4: 2, 1: 1}
PAD = 0.06   # 絵のまわりの余白
EDGE = 4     # ます目の端の、線やにじみを避ける幅


def cut(cell, size):
    """白から離れた所だけを囲み、白地の正方形の中央に置く。絵が無ければ None。"""
    white = Image.new('RGB', cell.size, (255, 255, 255))
    diff = ImageChops.difference(cell, white).convert('L')
    box = diff.point(lambda v: 255 if v > 20 else 0).getbbox()
    if box is None:
        return None, False
    touches = box[0] == 0 or box[1] == 0 or box[2] == cell.width or box[3] == cell.height
    # ほぼ白い所は真っ白に寄せる（そのままだと、薄い影の切れ目が四角く見える）
    mask = diff.point(lambda v: 0 if v < 10 else min(255, (v - 10) * 4)).crop(box)
    part = cell.crop(box)
    side = int(max(part.size) * (1 + PAD * 2))
    square = Image.new('RGB', (side, side), (255, 255, 255))
    square.paste(part, ((side - part.width) // 2, (side - part.height) // 2), mask)
    return square.resize((size, size), Image.LANCZOS), touches


def main():
    p = argparse.ArgumentParser()
    p.add_argument('image')
    p.add_argument('out')
    p.add_argument('names')
    p.add_argument('--size', type=int, default=192)
    p.add_argument('--check')
    a = p.parse_args()
    names = [n.strip() for n in a.names.split(',')]
    if len(names) not in GRID:
        sys.exit(f'名前は 9・4・1 個のどれか（今は {len(names)} 個）')
    if len(set(names)) != len(names) or not all(n and os.path.basename(n) == n for n in names):
        sys.exit('名前が重なっているか、空か、/ が入っている')
    n = GRID[len(names)]
    src = Image.open(a.image).convert('RGBA')
    im = Image.new('RGB', src.size, (255, 255, 255))
    im.paste(src, mask=src.getchannel('A'))
    w, h = im.size
    done, bad = [], 0
    for i, name in enumerate(names):
        r, c = divmod(i, n)
        cell = im.crop((c * w // n + EDGE, r * h // n + EDGE, (c + 1) * w // n - EDGE, (r + 1) * h // n - EDGE))
        pic, touches = cut(cell, a.size)
        if pic is None:
            print(f'NG {name}：ます目に絵が無い')
            bad += 1
            continue
        if touches:
            print(f'注意 {name}：絵がます目の端に届いている（はみ出し・切れを目で見る）')
        done.append((name, pic))
    if bad:
        sys.exit(1)   # 並びがずれているおそれがあるので、1 つも書き出さない
    os.makedirs(a.out, exist_ok=True)
    for name, pic in done:
        pic.save(os.path.join(a.out, f'{name}.webp'), 'WEBP', quality=88, method=6)
    if a.check:
        sheet = Image.new('RGB', (n * (a.size + 16), n * (a.size + 32)), (225, 225, 225))
        draw = ImageDraw.Draw(sheet)
        for i, (name, pic) in enumerate(done):
            r, c = divmod(i, n)
            x, y = c * (a.size + 16) + 8, r * (a.size + 32) + 4
            sheet.paste(pic, (x, y))
            draw.text((x, y + a.size + 6), name, fill=(0, 0, 0))
        sheet.save(a.check)
    print(f'{len(done)} 個を {a.out} に書き出した')


main()
