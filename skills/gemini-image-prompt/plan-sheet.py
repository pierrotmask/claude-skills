"""必要な枚数と大きさから、Gemini に頼む縦横比とます目（横×縦）を決める。
使い方：python3 plan-sheet.py <枚数> --size 幅x高さ（切り出した後に要る px） [--fill] [--max 20] [--res 1k|2k]
--fill は、ますいっぱいに描く絵（背景・場面）。付けないと、まわりに余白を取る 1 個ずつの絵。"""
import argparse
import sys

# Google の公式の表（2026 年末、SKILL.md の「出典」）。16:9 は 9:16 の縦横を入れ替えた値で、要検証
SHEETS = {
    '2k': {'1:1': (2048, 2048), '4:5': (1817, 2272), '5:4': (2272, 1817), '3:4': (1752, 2336), '4:3': (2336, 1752),
           '2:3': (1664, 2496), '3:2': (2496, 1664), '9:16': (1530, 2720), '16:9': (2720, 1530)},
    '1k': {'1:1': (1024, 1024), '4:5': (895, 1120), '5:4': (1120, 895), '3:4': (864, 1152), '4:3': (1152, 864), '2:3': (832, 1248), '3:2': (1248, 832),
           '9:16': (756, 1344), '16:9': (1344, 756)},
}


def usable(sheet, cols, rows, size, fill):
    """1 ますから、ほしい縦横比で取れる大きさが、必要な大きさの何倍か。"""
    keep = (1.0 if cols * rows == 1 else 0.94) if fill else 0.7   # 仕切りの分／余白（実物の 4×5 で、ますの 7 割だった）
    return min(sheet[0] / cols * keep / size[0], sheet[1] / rows * keep / size[1])


def waste(sheet, cols, rows, size):
    """ますとほしい絵の縦横比のずれ（1 = ぴったり）。"""
    r = (sheet[0] / cols) / (sheet[1] / rows) / (size[0] / size[1])
    return max(r, 1 / r)


def best(count, size, fill, most, res):
    """残りを 1 枚に最も多く入れられるます目。同じなら空きが少なく、形が合い、大きく取れる物。"""
    found = []
    for name, sheet in SHEETS[res].items():
        for cols in range(1, 6):
            for rows in range(1, 7):
                cells = cols * rows
                scale = usable(sheet, cols, rows, size, fill)
                shape = waste(sheet, cols, rows, size)
                if cells <= most and scale >= 1 and (cells == 1 or shape <= 1.2):
                    found.append((-min(cells, count), max(0, cells - count), round(shape, 2), -scale, name, cols, rows))
    return min(found) if found else None


def main():
    p = argparse.ArgumentParser()
    p.add_argument('count', type=int)
    p.add_argument('--size', required=True)
    p.add_argument('--fill', action='store_true')
    p.add_argument('--max', type=int, default=20)
    p.add_argument('--res', choices=SHEETS, default='1k')
    a = p.parse_args()
    try:
        w, h = (int(v) for v in a.size.lower().split('x'))
    except ValueError:
        sys.exit('--size は 192x192 の形で書く')
    if min(w, h, a.count, a.max) < 1:
        sys.exit('枚数・大きさ・--max は 1 以上')
    left, n = a.count, 0
    while left > 0:
        hit = best(left, (w, h), a.fill, a.max, a.res)
        if hit is None:
            sys.exit(f'{w}x{h} は {a.res} の 1 枚絵でも足りない。大きさを見直すか、拡大・描き直しを考える')
        name, cols, rows = hit[4:]
        put = min(left, cols * rows)
        n += 1
        sw, sh = SHEETS[a.res][name]
        print(f'{n} 枚目：縦横比 {name}・横 {cols} × 縦 {rows}・{put} 個（空き {cols * rows - put}）'
              f'・1 ます 約 {sw // cols}x{sh // rows}px・必要な大きさの {-hit[3]:.1f} 倍')
        left -= put


main()
