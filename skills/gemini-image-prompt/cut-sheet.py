"""ます目に並んだ絵を、1 つずつ切り出してそろえる。
使い方：python3 cut-sheet.py <画像> <出力フォルダ> <名前,名前,…> [--grid 横x縦] [--size 192 か 幅x高さ]
        [--transparent | --fill] [--format webp|png] [--check <一覧画像の場所>]
名前は左上から右へ、上の段から順に。使わないますは - と書く。--grid を省けるのは 9・4・1 個のとき。
元の画像の背景が本当に透明なら、自動で見分けて、透明のまま切り出す（--transparent は要らない）。
--transparent：透明でない画像の、無地の背景を透明にする（背景は、絵に使っていない鮮やかな緑 #00FF00 かマゼンタ #FF00FF で作っておく）。
--fill：ますいっぱいの絵（背景・場面）。仕切りを除き、ほしい縦横比に中央で切る。"""
import argparse
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

GRID = {9: (3, 3), 4: (2, 2), 1: (1, 1)}
PAD = 0.06    # 絵のまわりの余白
NEAR = 20     # 背景とみなす色の差


def find_cuts(ink, n):
    """等分の線の近く（ますの 2 割以内）で、いちばん絵の少ない帯の中央を切れ目にする。"""
    length = len(ink)
    cuts = [0]
    for i in range(1, n):
        mid, reach = length * i / n, length / n * 0.2
        lo, hi = int(mid - reach), int(mid + reach) + 1
        part = ink[lo:hi]
        low = np.flatnonzero(part <= part.min() + 0.002)
        runs = np.split(low, np.flatnonzero(np.diff(low) > 1) + 1)
        # 広い帯を選ぶ。同じ広さなら等分の線に近いほう
        run = max(runs, key=lambda r: (len(r), -abs(lo + r.mean() - mid)))
        cuts.append(int(round(lo + run.mean())))
    return cuts + [length]


def background(rgb):
    """ふちの色の中央値を、背景の色とする。"""
    edge = np.concatenate([rgb[:3].reshape(-1, 3), rgb[-3:].reshape(-1, 3), rgb[:, :3].reshape(-1, 3), rgb[:, -3:].reshape(-1, 3)])
    return np.median(edge, axis=0)


def bbox(mask):
    """小さなごみを除いて、絵を囲む。無ければ None。"""
    mask = ndimage.binary_opening(mask, np.ones((2, 2)))
    ys, xs = np.flatnonzero(mask.any(1)), np.flatnonzero(mask.any(0))
    return None if len(ys) == 0 else (xs[0], ys[0], xs[-1] + 1, ys[-1] + 1)


def key_amount(rgb, bg):
    """背景が鮮やかな緑かマゼンタなら、その色がどれだけ混ざっているか（0〜1）。ほかの色なら None。"""
    if bg[1] - max(bg[0], bg[2]) > 120:
        return np.clip((rgb[..., 1] - np.maximum(rgb[..., 0], rgb[..., 2])) / (bg[1] - max(bg[0], bg[2])), 0, 1)
    if min(bg[0], bg[2]) - bg[1] > 120:
        return np.clip((np.minimum(rgb[..., 0], rgb[..., 2]) - rgb[..., 1]) / (min(bg[0], bg[2]) - bg[1]), 0, 1)
    return None


def remove_background(rgb, bg):
    """背景を透明にし、ふちに混ざった背景の色を抜く。
    緑・マゼンタの背景は、絵の中の穴も抜く。白などの背景は、外側とつながった所だけ抜く（絵の中の白は残す）。"""
    mix = key_amount(rgb, bg)
    if mix is not None:
        out = mix > 0.85
        near = ndimage.binary_dilation(out, iterations=3)
        t = np.where(out, 0, np.where(near, 1 - mix, 1))   # 背景から離れた所は、似た色でも残す
    else:
        label, _ = ndimage.label(np.abs(rgb - bg).max(2) <= NEAR)
        sides = np.unique(np.concatenate([label[0], label[-1], label[:, 0], label[:, -1]]))
        out = np.isin(label, sides[sides > 0])
        near = ndimage.binary_dilation(out, iterations=2)
        # まわり 5px でいちばん背景から遠い色を絵の色とみて、混ざり具合を求める
        dist = np.abs(rgb - bg).max(2)
        t = np.where(out, 0, np.where(near, dist / np.maximum(ndimage.maximum_filter(dist, 5), 1), 1))
    t = np.where(t > 0.95, 1, t)
    a = t[..., None]
    color = np.where(a > 0.05, (rgb - bg * (1 - a)) / np.maximum(a, 0.05), rgb)
    return np.dstack([color, t * 255]).round().clip(0, 255).astype(np.uint8)


def cut_clear(cell, size):
    """背景が透明な画像（RGBA）から絵を囲み、透明のまま中央に置く。影やガラスの半透明も残す。"""
    box = bbox(cell[..., 3] > 8)
    if box is None:
        return None, False, 0
    h, w = cell.shape[:2]
    touches = box[0] <= 1 or box[1] <= 1 or box[2] >= w - 1 or box[3] >= h - 1
    canvas, at, grow = frame(box, size)
    pic = Image.new('RGBA', canvas, (0, 0, 0, 0))
    pic.paste(Image.fromarray(cell).crop(box), at)
    return resize(pic, size), touches, grow


def frame(box, size):
    """余白を足した台の大きさ、絵を置く位置、何倍に引き伸ばすか。"""
    bw, bh = box[2] - box[0], box[3] - box[1]
    k = max(bw * (1 + PAD * 2) / size[0], bh * (1 + PAD * 2) / size[1])   # 出力 1px が元の何 px か
    canvas = (max(bw, round(size[0] * k)), max(bh, round(size[1] * k)))
    return canvas, ((canvas[0] - bw) // 2, (canvas[1] - bh) // 2), 1 / k


def resize(im, size):
    """透明のふちに黒がにじまないように縮める。"""
    return im.convert('RGBa').resize(size, Image.LANCZOS).convert('RGBA') if im.mode == 'RGBA' else im.resize(size, Image.LANCZOS)


def cut_item(cell, bg, size, transparent):
    """背景から離れた所だけを囲み、中央に置く。戻り値：絵、端に届いたか、何倍に引き伸ばしたか。"""
    dist = np.abs(cell - bg).max(2)
    box = bbox(dist > NEAR)
    if box is None:
        return None, False, 0
    h, w = dist.shape
    touches = box[0] <= 1 or box[1] <= 1 or box[2] >= w - 1 or box[3] >= h - 1
    canvas, at, grow = frame(box, size)
    if transparent:
        pic = Image.new('RGBA', canvas, (0, 0, 0, 0))
        rgba = remove_background(cell, bg)
        pic.paste(Image.fromarray(rgba, 'RGBA').crop(box), at)
    else:
        # ほぼ背景の所は背景の色に寄せる（そのままだと、薄い影の切れ目が四角く見える）
        t = np.clip((dist - 10) * 4 / 255, 0, 1)[..., None]
        flat = (bg + (cell - bg) * t).round().clip(0, 255).astype(np.uint8)
        pic = Image.new('RGB', canvas, tuple(int(v) for v in bg))
        pic.paste(Image.fromarray(flat).crop(box), at)
    return resize(pic, size), touches, grow


def cut_fill(cell, bg, size, alone):
    """仕切りを除き、ほしい縦横比に中央で切る。1 枚 1 絵（alone）は仕切りが無いので、ふちを削らない。"""
    box = (0, 0, cell.shape[1], cell.shape[0]) if alone else bbox(np.abs(cell - bg).max(2) > NEAR)
    if box is None:
        return None, False, 0
    inset = 0 if alone else max(2, round(min(box[2] - box[0], box[3] - box[1]) * 0.01))   # ふちのにじみ
    pic = Image.fromarray(cell.astype(np.uint8)).crop((box[0] + inset, box[1] + inset, box[2] - inset, box[3] - inset))
    k = min(pic.width / size[0], pic.height / size[1])
    w, h = round(size[0] * k), round(size[1] * k)
    x, y = (pic.width - w) // 2, (pic.height - h) // 2
    return pic.crop((x, y, x + w, y + h)).resize(size, Image.LANCZOS), False, 1 / k


def pair(text, what):
    try:
        v = [int(x) for x in text.lower().split('x')]
    except ValueError:
        v = []
    if what == '--size' and len(v) == 1:
        v *= 2
    if len(v) != 2 or min(v) < 1:
        sys.exit(f'{what} の書き方が違う：{text}')
    return tuple(v)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('image')
    p.add_argument('out')
    p.add_argument('names')
    p.add_argument('--grid')
    p.add_argument('--size', default='192')
    mode = p.add_mutually_exclusive_group()
    mode.add_argument('--transparent', action='store_true')
    mode.add_argument('--fill', action='store_true')
    p.add_argument('--format', choices=['webp', 'png'], default='webp')
    p.add_argument('--check')
    a = p.parse_args()
    names = [n.strip() for n in a.names.split(',')]
    size = pair(a.size, '--size')
    if a.grid:
        cols, rows = pair(a.grid, '--grid')
    elif len(names) in GRID:
        cols, rows = GRID[len(names)]
    else:
        sys.exit(f'--grid 横x縦 を付ける（名前は {len(names)} 個）')
    if len(names) != cols * rows:
        sys.exit(f'ますは {cols * rows} 個、名前は {len(names)} 個。使わないますは - と書く')
    real = [n for n in names if n != '-']
    if not real or len(set(real)) != len(real) or not all(n and os.path.basename(n) == n for n in real):
        sys.exit('名前が重なっているか、空か、/ が入っている')
    src = Image.open(a.image).convert('RGBA')
    im = Image.new('RGB', src.size, (255, 255, 255))
    im.paste(src, mask=src.getchannel('A'))
    rgb = np.asarray(im).astype(float)
    bg = background(rgb)
    rgba = np.asarray(src)
    clear = not a.fill and (rgba[..., 3] < 8).mean() > 0.05
    print(f'元の画像 {im.width}x{im.height}・' + ('背景は本当に透明' if clear else '背景は透明でない。色 #' + ''.join(f'{int(v):02x}' for v in bg)))
    edge = np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]])
    if not clear and not a.fill and (np.abs(edge - bg).max(1) <= NEAR).mean() < 0.8:
        sys.exit('NG 背景が無地でない（透明のつもりの市松模様や、ぼかしが描き込まれている）。作り直してもらう')
    ink = rgba[..., 3] > 8 if clear else np.abs(rgb - bg).max(2) > NEAR
    xs, ys = find_cuts(ink.mean(0), cols), find_cuts(ink.mean(1), rows)
    done, bad, most = [], 0, 0
    for i, name in enumerate(names):
        r, c = divmod(i, cols)
        cell = rgb[ys[r]:ys[r + 1], xs[c]:xs[c + 1]]
        if name == '-':
            if bbox(ink[ys[r]:ys[r + 1], xs[c]:xs[c + 1]]):
                print(f'NG {i + 1} 番目：使わないますに絵がある（並びのずれか、よけいな絵）')
                bad += 1
            continue
        pic, touches, grow = cut_clear(rgba[ys[r]:ys[r + 1], xs[c]:xs[c + 1]], size) if clear else cut_fill(cell, bg, size, cols * rows == 1) if a.fill else cut_item(cell, bg, size, a.transparent)
        if pic is None:
            print(f'NG {name}：ます目に絵が無い')
            bad += 1
            continue
        if touches:
            print(f'注意 {name}：絵がます目の端に届いている（はみ出し・切れを目で見る）')
        if grow > 1.15:   # これより小さい引き伸ばしは、見た目でほとんど分からない
            print(f'注意 {name}：元の絵が小さく、{grow:.1f} 倍に引き伸ばした（ぼける）')
        most = max(most, grow)
        done.append((name, pic))
    if bad:
        sys.exit(1)   # 並びがずれているおそれがあるので、1 つも書き出さない
    os.makedirs(a.out, exist_ok=True)
    for name, pic in done:
        path = os.path.join(a.out, f'{name}.{a.format}')
        pic.save(path, **({'quality': 88, 'method': 6} if a.format == 'webp' else {'optimize': True}))
    if a.check:
        n = min(len(done), cols)
        w, h = size[0] + 16, size[1] + 32
        sheet = Image.new('RGB', (n * w, -(-len(done) // n) * h), (225, 225, 225))
        draw = ImageDraw.Draw(sheet)
        for i, (name, pic) in enumerate(done):
            x, y = i % n * w + 8, i // n * h + 4
            if pic.mode == 'RGBA':   # 左半分は白、右半分は黒の上に置き、ふちの残りを見つけやすくする
                draw.rectangle((x, y, x + size[0] // 2, y + size[1]), fill=(255, 255, 255))
                draw.rectangle((x + size[0] // 2, y, x + size[0], y + size[1]), fill=(24, 24, 24))
            sheet.paste(pic, (x, y), pic if pic.mode == 'RGBA' else None)
            draw.text((x, y + size[1] + 6), name, fill=(0, 0, 0))
        sheet.save(a.check)
    print(f'{len(done)} 個を {a.out} に書き出した（引き伸ばしは最大 {most:.2f} 倍。1 以下なら縮めただけ）')


main()
