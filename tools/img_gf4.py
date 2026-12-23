"""Redraw the English text of the Geneforge 4 pictures in Japanese (BIZ UDPGothic, SIL OFL).
usage: python -I tools/img_gf4.py     (reads ../_backup_original/Data, writes img_out/)"""
import os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)) + '/../'
SRC, OUT, FONT = H + '../_backup_original/Data/', H + 'img_out/', H + 'work/fonts/BIZUDPGothic-Bold.ttf'
MINCHO = H + 'work/fonts/BIZUDMincho-Regular.ttf'
FILES = {f.upper(): f for f in os.listdir(SRC)}
INK = (52, 8, 6)
W = (255, 255, 255)

def font(s): return ImageFont.truetype(FONT, s)

def mask_text(size, x, y, w, h, text, px, align='l'):
    """one line, vertically centred in (x,y,w,h); the size goes down until it fits the width"""
    while px > 8 and font(px).getlength(text) > w: px -= 1
    f = font(px); m = Image.new('L', size, 0)
    tw = f.getlength(text); x += {'l': 0, 'c': (w - tw) / 2, 'r': w - tw}[align]
    a, d = f.getmetrics()
    ImageDraw.Draw(m).text((round(x), round(y + (h - a - d) / 2)), text, font=f, fill=255)
    return m, px

def grad(size, y0, y1, stops):
    g = np.zeros((size[1], size[0], 3), np.uint8); n = len(stops) - 1
    for y in range(size[1]):
        t = min(.9999, max(0, (y - y0) / max(1, y1 - y0))) * n; i = int(t)
        g[y] = [stops[i][k] + (stops[i + 1][k] - stops[i][k]) * (t - i) for k in range(3)]
    return Image.fromarray(g)

def to_pal(rgb, pimg):
    pal = np.array((pimg.getpalette() + [0] * 768)[:768], np.int32).reshape(-1, 3)
    used = np.unique(np.array(pimg)); cand = pal[used]
    a = np.array(rgb.convert('RGB'), np.int32).reshape(-1, 3)
    c, inv = np.unique(a, axis=0, return_inverse=True)
    idx = used[((c[:, None] - cand[None]) ** 2).sum(2).argmin(1)]
    # pure white is the transparent colour: only pure white may map to it
    nw = [i for i, u in enumerate(used) if tuple(pal[u]) != W]
    idx2 = used[nw][((c[:, None] - cand[nw][None]) ** 2).sum(2).argmin(1)]
    iswhite = (c == 255).all(1); idx = np.where(iswhite, idx, idx2)
    o = Image.fromarray(idx[inv.reshape(-1)].reshape(rgb.size[1], rgb.size[0]).astype(np.uint8), 'P')
    o.putpalette(pimg.getpalette()); return o

def load(n):
    p = Image.open(SRC + FILES[f'G{n}.BMP']); return p, p.convert('RGB')

def save(n, im, pimg):
    out = to_pal(im, pimg) if pimg.mode == 'P' else im.convert(pimg.mode)  # 'L': gray pictures must stay 8 bit
    assert out.size == pimg.size and out.mode == pimg.mode
    out.save(OUT + FILES[f'G{n}.BMP'])

def paste(im, colour, m):
    im.paste(colour if isinstance(colour, Image.Image) else Image.new('RGB', im.size, colour), (0, 0), m)

# ---- help panels: letters inside the boxes are wiped (arrows stay), then lines (x, y, w, text, px[, align])
def wipe(im, box):
    """remove the small dark red letters inside box; larger drawings and gray arrows stay"""
    a = np.array(im); t = a.astype(int); ink = ((t[:, :, 0] < 175) & (t[:, :, 1] < 125) & (t[:, :, 2] < 125) & (t[:, :, 0] - t[:, :, 1] > 12)).astype(np.uint8)
    x0, y0, x1, y1 = box; z = np.zeros_like(ink); z[y0:y1, x0:x1] = 1
    g = (np.abs(t[:, :, 0] - t[:, :, 1]) < 9) & (t.sum(2) < 690)              # gray: an arrow
    m = cv2.dilate(ink & z, np.ones((5, 5), np.uint8)) & z & (1 - (g & (cv2.dilate(ink, np.ones((3, 3), np.uint8)) == 0)).astype(np.uint8))
    a[m == 1] = 255; im.paste(Image.fromarray(a))

T, S = 20, 13
def L(x, y, w, *t, px=S, step=16, al='l'): return [(x, y + step * i, w, u, px, al) for i, u in enumerate(t) if u]
ef = ((23,82,['呪い','祝福','減速','加速','毒']),(106,166,['気絶','魅了','酸','恐怖','守護']),
      (190,277,['精神防護','針の盾','エッセンスの盾','エッセンスの鎧','防護','再生']),(300,390,['耐性','増強','厚い皮膚','幻惑','弱体化']))
P = {
 166: ([(100,2,250,24),(23,126,140,148)] + [(x,26,b,148) for x,b,_ in ef], [(110,4,130,'魔法の効果',16,'c')] + sum((L(x+1,27,b-x-2,*t,px=12 if x==190 else 13,step=20) for x,b,t in ef), []) + L(24,127,110,'雷のオーラ')),
 167: ([(180,18,337,115)], L(187,24,146,'A - 地形画面','B - メッセージ欄','C - ボタン','D - 隊の一覧','E - 自動マップ',px=14,step=17)),
 185: ([(170,28,337,105)], L(175,32,158,'A - 地面のアイテム','B - 装備中のアイテム','C - クイック使用枠','D - 持ち物',px=14,step=17)),
 168: ([(44,8,119,40),(46,46,119,92),(163,2,228,42),(163,46,228,92),(267,8,360,40),(267,48,360,92)],
       L(47,15,70,'拾う') + L(47,52,70,'日誌・特別な','品・クエスト',px=11,step=14) + L(165,8,60,'相手を','攻撃',step=15) + L(165,52,60,'近接','攻撃',step=15) + L(269,15,88,'創造体を作る') + L(269,54,88,'クイック呪文','（未設定）',step=15)),
 169: ([(0,0,156,16),(20,113,124,130)], L(3,1,150,'ふだんの攻撃ボタン:') + L(28,113,48,'武器',al='c') + L(80,113,40,'呪文',al='c')),
 186: ([(0,0,240,27),(30,28,236,72),(30,72,200,92),(30,92,290,106)], L(8,4,225,'アイテムのクイック使用枠',px=18) + L(32,27,200,'クイック使用枠を使うには:','1. 武器や使えるアイテムを','持ち上げ、4つの枠の','どれかに置く。') + L(32,91,255,'2. ゲーム画面でアイテムをクリックする。')),
 188: ([(30,2,95,42),(125,2,190,42),(221,8,290,34),(31,54,94,78),(126,54,192,78)],
       L(33,2,62,'セーブ・','ロード・','終了',px=12,step=13) + L(128,6,60,'隊形を','変える',step=15) + L(223,12,66,'戦闘開始') + L(33,56,60,'操作説明') + L(128,56,60,'戦闘終了')),
 190: ([(0,0,290,30),(60,40,238,140)], L(11,6,270,'アイテムを拾う・使う',px=T) + L(65,40,168,'1. 拾うには、ここの','アイテムをクリックする。','2. 装備するには、ここに','置く。','3. しまうには、背負い袋の','ここに置く。')),
 191: ([(0,0,290,30),(40,38,276,90),(4,108,205,144)], L(4,6,270,'アイテムを置く・使う',px=T) + L(46,40,214,'1. 地面に置くには、クリックして','持ち上げ、','2. 「地面」の欄に置く。') + L(9,110,195,'水晶やポッドなどを使うには、','「使う」ボタンを押す。')),
 192: ([(0,0,140,30),(155,4,300,28),(4,28,196,45),(228,56,316,94),(6,116,62,132),(48,133,98,148),(99,116,160,132),(140,133,197,148)],
       L(3,5,150,'呪文を唱える',px=T) + L(162,10,140,'呪文を唱えるには……') + L(8,29,186,'1. 呪文のボタンを押す。') + L(234,60,78,'2. 唱える','呪文を選ぶ。') +
       L(8,117,54,'戦闘',al='c') + L(50,133,48,'精神',al='c') + L(102,117,56,'祝福',al='c') + L(142,133,54,'治癒',al='c')),
 193: ([(0,0,170,30),(0,150,188,185),(189,150,334,185),(335,150,500,185)], L(7,6,160,'創造体を作る',px=T) + L(6,152,180,'創造体を作るには……','1. 創造のボタンを押す。') + L(193,152,140,'2. 種類を選ぶ。','OKを押す。') + L(340,152,155,'3. 必要なら能力を伸ばす。','OKを押す。')),
 196: ([(0,0,145,29),(4,29,139,127),(240,8,442,42)], L(6,6,135,'隊の一覧',px=T) + L(8,29,130,'キャラクターを','クリック（か1-8キー）','して選ぶ。') + L(8,93,128,'0キーを押すと、','全員を選べる。') + L(246,11,190,'枠で囲むと、一度に何人もの','キャラクターを選べる。')),
 197: ([(0,0,140,29),(4,28,142,62),(155,50,292,100)], L(8,5,130,'日誌',px=T) + L(8,29,132,'このボタンを押すと','日誌が開く。') + L(159,51,130,'クエスト、メモ、','特別なアイテムを','すべて見られる。')),
 210: ([(0,0,195,29),(4,29,162,77),(150,62,262,110),(4,140,145,157)], L(6,6,185,'ゲームのセーブ',px=T) + L(7,29,150,'セーブするには……','1. ディスクのボタン','（かEscキー）を押す。') + L(155,63,105,'3. 名前を入れ、','OKボタンを','押す。') + L(7,141,135,'2. 「セーブ」を選ぶ。')),
 211: ([(0,0,232,29),(0,29,104,96),(92,138,256,170)], L(4,4,225,'新しい区域に入る',px=T) + L(4,30,98,'別の区域へ','移るには……','1. 影のついた','地面に乗る。') + L(98,138,150,'2. 行き先をクリックする。','3. 「移動」を押す。',px=12)),
 212: ([(0,0,240,28),(2,29,178,95),(2,148,160,164)], L(4,4,232,'新しいゲームを始める',px=T) + L(5,29,170,'手早く始めるには……','','1. 好みの種別の人物を','クリックする。') + L(5,148,152,'2. OKボタンを押す。')),
 213: ([(0,0,236,28),(2,28,175,43),(172,88,296,170),(14,136,166,170)], L(4,4,228,'技能を伸ばす',px=T) + L(4,28,168,'人物を鍛えるには……') + L(177,88,116,'2. 「+」を押して','伸ばす。') + L(177,120,90,'3. OKを','押すと、','変更が決まる。') + L(19,137,145,'1. 人物の情報ボタンを','押す。')),
 215: ([(0,0,172,29),(62,31,172,82)], L(7,5,162,'戦闘を終える',px=T) + L(67,32,102,'平和のボタンを','押すと、戦闘を','終えられる。')),
 216: ([(0,0,172,25),(4,25,222,59),(38,129,82,147),(82,129,132,147),(186,122,414,140),(8,145,424,162)], L(7,2,165,'攻撃のしかた',px=T) + L(8,26,212,'1. ふだん使う攻撃を選ぶ','（武器か呪文）。') + L(38,130,46,'武器',al='c') + L(88,130,42,'呪文',al='c') +
       L(190,122,220,'2. 敵をクリックして攻撃する。') + L(12,145,405,'注意: 攻撃呪文を一度唱えるまで、既定の攻撃呪文は表示されない。',px=12)),
 217: ([(0,0,225,24),(2,97,182,115),(18,114,310,131),(18,130,424,163)], L(4,0,216,'クイック呪文ボタン',px=T) + L(5,98,180,'呪文を登録するには:') + L(24,114,280,'1. 4つのクイック呪文ボタンのどれかを押す。') + L(24,130,390,'2. 覚えている呪文の一覧が出る。') + L(38,146,380,'1つ選ぶと、その呪文をすぐに唱えられる。')),
 218: ([(0,6,165,42),(0,56,165,124)], L(5,9,155,'魔法の金床を','使うには:') + L(5,57,152,'1. 合成するアイテムを','鍛造台に置く。','2. 「合成」を押す。','3. うまくいくよう祈る。')),
 219: ([(10,3,180,30),(48,31,180,82)], L(15,5,160,'アイテムを拾う',px=T) + L(53,33,125,'持ち物ボタンか','「g」キーを押すと、','アイテムを拾える。')),
}
def panels():
    for n, (clear, lines) in P.items():
        pimg, im = load(n)
        for b in clear: wipe(im, b)
        if n == 218:                      # screenshot part: "On Forge:" and the Combine button
            erase(im, (196, 6, 285, 24), True, 3, 150)
            m, _ = mask_text(im.size, 200, 7, 80, 18, '鍛造台:', 15); paste(im, INK, m); button(im, (216, 131, 262, 145), 13)
        for l in lines:
            m, px = mask_text(im.size, l[0], l[1], l[2], 16 if l[4] < 16 else 24, l[3], l[4], l[5])
            if px < l[4]: print('small', n, l[4], px, l[3])
            paste(im, INK, m)
        save(n, im, pimg)

def button(im, box, px, text='合成', light=(255, 176, 44), dark=(46, 26, 14)):
    """replace the light 'Combine' letters inside box"""
    x0, y0, x1, y1 = box; a = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR); ms = np.zeros(a.shape[:2], np.uint8)
    s = a[y0:y1, x0:x1].astype(int); g = s[:, :, 1]
    ms[y0:y1, x0:x1] = (((s[:, :, 2] - s[:, :, 0]) > 45) | (s.sum(2) < 250)) * 255
    ms = cv2.dilate(ms, np.ones((3, 3), np.uint8)); keep = np.zeros_like(ms); keep[y0:y1, x0:x1] = 255
    im.paste(Image.fromarray(cv2.cvtColor(cv2.inpaint(a, ms & keep, 3, cv2.INPAINT_TELEA), cv2.COLOR_BGR2RGB)))
    m, _ = mask_text(im.size, x0, y0, x1 - x0, y1 - y0, text, px, 'c')
    paste(im, dark, ImageChopsOffset(m, 1, 1)); paste(im, light, m)

def ImageChopsOffset(m, dx, dy):
    o = Image.new('L', m.size, 0); o.paste(m, (dx, dy)); return o


# ---- headings: brown embossed letters with a light sand edge, on white (white is transparent)
HEAD = {150:'創造体を作る',151:'キャラクターの作成',152:'能力値',153:'特殊能力',155:'ゲームのセーブ',156:'ゲームのロード',159:'記録',160:'ジーンフォージ4 操作説明',164:'製品登録'}
def emboss(im, x, y, w, h, t, px, align='l'):
    m, _ = mask_text(im.size, x, y, w, h, t, px, align); b = m.getbbox()
    paste(im, (206, 184, 164), m.filter(ImageFilter.MaxFilter(3)).point(lambda v: 255 if v > 90 else 0))
    paste(im, grad(im.size, b[1], b[3], [(104, 78, 56), (62, 40, 26), (40, 24, 14)]), m)
def headings():
    for n, t in HEAD.items():
        pimg, im = load(n); w, h = im.size; im = Image.new('RGB', im.size, W); emboss(im, 9, 0, w - 14, h, t, 25); save(n, im, pimg)
    pimg, im = load(220); ImageDraw.Draw(im).rectangle((0, 0, 300, 27), fill=W)
    m, _ = mask_text(im.size, 7, 2, 320, 25, '反乱は続く……', 21); b = m.getbbox()
    paste(im, grad(im.size, b[1], b[3], [(150,70,80), (50,12,16)]), m); save(220, im, pimg)

def glossy(im, x, y, w, h, t, px, align='c', edge=(28, 8, 0)):
    m, _ = mask_text(im.size, x, y, w, h, t, px, align)
    e = m.filter(ImageFilter.MaxFilter(3)); b = m.getbbox()
    paste(im, edge, e.point(lambda v: 255 if v > 90 else 0))
    paste(im, grad(im.size, b[1], b[3], [(250,196,96), (240,150,44), (214,100,24)]), m)

def menu():
    pimg, im = load(158); Y = (0, 46, 92, 140, 187); d = ImageDraw.Draw(im)
    for r, (a, b) in enumerate((('新しいゲーム','設定'),('ゲームのロード','操作説明'),('購入方法','クレジット'),('製品登録','終了'))):
        for x0, x1, t in ((1, 257, a), (260, 515, b)):
            d.rectangle((x0, Y[r] + 1, x1, Y[r + 1] - 2), fill=W); glossy(im, x0 + 4, Y[r] + 4, x1 - x0 - 8, 38, t, 29)
    save(158, im, pimg)
    pimg, im = load(203); d = ImageDraw.Draw(im)
    for r in range(10): d.rectangle((225, r * 24 + 2, 445, r * 24 + (22 if r < 9 else 23)), fill=W)   # g の下端が次の枠に出ている
    for r, t in ((0,'ゲームに戻る'),(2,'セーブ'),(3,'ロード'),(5,'設定'),(6,'ジーンフォージ4について'),(8,'タイトルに戻る'),(9,'終了')):
        d.rectangle((225, r * 24 + 2, 445, r * 24 + 22), fill=W); emboss(im, 227, r * 24 + 1, 216, 22, t, 17, 'c')
    save(203, im, pimg)
    pimg, im = load(132)
    button(im, (515, 275, 552, 289), 13, '購入'); button(im, (514, 294, 558, 308), 13)
    y = 365; a = np.array(im); a[y:y + 14, 515:553] = np.median(a[y:y + 14, 512:515].reshape(-1, 3), 0); im = Image.fromarray(a)
    m, _ = mask_text(im.size, 515, y, 38, 14, '購入', 13, 'c'); paste(im, (128, 96, 58), m); save(132, im, pimg)
    pimg, im = load(133); ImageDraw.Draw(im).rectangle((0, 204, 96, 230), fill=W); glossy(im, 3, 204, 90, 25, '移動', 23, 'l', edge=(120, 20, 10)); save(133, im, pimg)

def erase(im, box, dark=False, grow=5, th=None):
    """inpaint letters (light, or dark on light ground) inside box"""
    x0, y0, x1, y1 = box; a = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR); g = a.astype(int).sum(2) // 3
    ms = np.zeros(a.shape[:2], np.uint8); r = g[y0:y1, x0:x1]
    ms[y0:y1, x0:x1] = ((r < (th or 95)) if dark else (r > (th or 185))) * 255
    ms = cv2.dilate(ms, np.ones((grow, grow), np.uint8))
    im.paste(Image.fromarray(cv2.cvtColor(cv2.inpaint(a, ms, 4, cv2.INPAINT_TELEA), cv2.COLOR_BGR2RGB)))

def label(im, cx, cy, t, px, col=(255, 255, 246), glow=(8, 22, 34)):
    w = font(px).getlength(t); m, _ = mask_text(im.size, cx - w / 2, cy - px, w + 4, px * 2, t, px)
    g = m.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.4)).point(lambda v: min(255, int(v * 1.5)))
    paste(im, glow, g); paste(im, col, m)

LEGEND = ((686, 9, '赤いエリア: 未制圧　　緑のエリア: 制圧済み'), (686, 26, '行き先をクリックし、「移動」を選んでください。'))
def maps():
    M = {231: [((690,135,882,225),['テレスティア','南東部'],(785,181),30),((481,133,597,197),['イリヤ州'],(540,166),21),((301,168,379,191),['ソーントン'],(340,180),13),((456,326,527,350),['ディラム'],(491,338),14),
               ((849,430,936,468),['サウスフォージ','城塞'],(892,449),13),((636,600,752,660),['見捨てられた地'],(694,631),21)],
         232: [((240,14,472,44),['バーウッド州'],(355,29),21),((862,116,992,172),['グレイゴースト','山脈'],(926,142),18),((533,110,610,148),['ポリフラ','廃墟'],(571,128),13),((383,186,442,222),['ヴァレヤ','廃墟'],(412,204),13),
               ((745,281,832,303),['キマ・ウス'],(789,292),13),((509,386,599,408),['クエッサ・ウス'],(554,397),13),((76,485,136,523),['グロッシュ','廃墟'],(106,504),13),((430,566,534,624),['アジラフの','沼地'],(482,595),19),((640,580,830,668),['テレスティア','北東部'],(735,626),30)]}
    for n, A in M.items():
        pimg, im = load(n)
        for box, t, (cx, cy), px in A:
            if t[0].startswith('キマ'): erase(im, box, False, 5, 236); erase(im, box, True, 3, 120)
            elif t[0] == 'バーウッド州': erase(im, box, False, 9, 175); sea(im, (228, 4, 484, 42))
            elif px >= 18: sea(im, (box[0] - 12, max(0, box[1] - 10), min(1024, box[2] + 12), box[3] + 10))
            else: erase(im, box, False, 5, 150)
            st = px * 1.15
            for i, u in enumerate(t): label(im, cx, cy + (i - (len(t) - 1) / 2) * st, u, px)
        sea(im, (672, 0, 1024, 56))
        for x, y, t in LEGEND: label(im, x + font(13).getlength(t) / 2, y + 8, t, 13)
        save(n, im, pimg)

def sea(im, box):
    """wipe a label on open sea: smooth surface fitted to the clean blue pixels around it"""
    x0, y0, x1, y1 = box; a = np.array(im); r = a[y0:y1, x0:x1].astype(float); h, w = r.shape[:2]
    t = r.astype(int); blue = (t[:, :, 2] - t[:, :, 0] > 90) & (t[:, :, 2] > 110)
    land = cv2.morphologyEx((~blue).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)); c, l, st, _ = cv2.connectedComponentsWithStats(land, connectivity=8)
    keep = np.zeros((h, w), bool)
    for k in range(1, c):
        x, y, ww, hh, ar = st[k]
        if (x == 0 or y == 0 or x + ww == w or y + hh == h) and ar > 60: keep |= l == k      # coast, not a letter
    keep = cv2.dilate(keep.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    txt = cv2.dilate((land & ~keep).astype(np.uint8), np.ones((13, 13), np.uint8)) > 0
    m = (txt & ~keep).astype(np.uint8) * 255
    f = cv2.inpaint(a[y0:y1, x0:x1], m, 7, cv2.INPAINT_TELEA); g = cv2.GaussianBlur(f, (0, 0), 7); n = np.random.default_rng(4).normal(0, 1.5, (h, w, 1))
    a[y0:y1, x0:x1] = np.where(m[:, :, None] > 0, np.clip(g + n, 0, 255), f).astype(np.uint8); im.paste(Image.fromarray(a))

# ---- creation surveys: (box, centre x, lines), in picture coordinates
SURVEY = {
 225: (['創造体調査　4128年　型番901','バトルアルファ［第92世代・第22設計］'], [
  ((8,60,270,104),0,'基体: 人型の素体。サーヴァイルと','共通の原料。介在要素は最小限'),((320,54,570,117),445,'用途: 戦闘。汎用性が高く、使い捨て可','全高: 14スパン','全重: 400ストーン'),
  ((5,160,106,237),55,'この型は','繁殖できる','厳しい制御が必要'),((225,140,352,200),288,'感覚: 中程度','聴覚は人間以下','視覚は人間以上'),((385,144,580,234),481,'精神は高度に洗練','3段階の命令を理解できる','理性で暴走を','防ぐこともある'),
  ((280,246,382,281),331,'権限: 中級'),((236,328,372,404),304,'腰布は必須ではない','ただし、繊細な部外者を','驚かせないため推奨'),((480,395,592,427),535,'簡単な道具を','使える'),((20,476,160,512),90,'移動方法:','標準的な二足歩行'),
  ((15,523,158,590),86,'等級6の創造体','設計・制御とも安定','よく解明されている'),((190,533,388,590),290,'外皮: 標準的な哺乳類','無毛の変種もある','（特徴的な模様に注意）'),((396,556,592,592),494,'体温:','標準的な哺乳類より高い')]),
 226: (['創造体調査　4128年　型番21154','ウィングボルト［第3世代・第9設計］'], [
  ((15,68,230,99),0,'基体: アーティラ','自然素材のコウモリを併用'),((322,82,526,156),424,'用途: 遠距離戦闘','生来のエネルギー放射','体は脆弱'),((330,168,524,242),428,'全長: 11スパン','翼幅: 8スパン','全重: 100ストーン','設計の変動が大きい'),
  ((66,250,160,282),114,'成体は','6～8の体節'),((98,340,150,356),124,'総排出腔'),((222,278,316,313),264,'権限: 師'),((404,284,592,344),498,'精神の洗練度は不明','暴走の兆候に注意'),((24,372,260,463),142,'移動方法: 標準的な飛行','ガス袋の補助あり','穴が開くと','動きは鈍るが止まらない'),
  ((372,438,456,486),413,'排熱口','清潔に、','湿らせておく'),((42,490,232,508),137,'体温: 高い'),((12,530,208,580),110,'等級3の創造体','設計の不安定は','すべて即座に報告せよ！'),((222,546,466,592),344,'外皮: 鱗。年に2回脱皮','（手入れはアーティラの','調査書を参照）'),((464,522,598,584),531,'尾の針は退化','失敗した設計の','名残')]),
 227: (['創造体調査　4128年　型番19701','ロトグロス［第18世代・第2設計］'], [
  ((8,60,270,104),0,'基体: 人型の素体。変異が大きい','自然素材の要素を混合'),((340,54,560,117),445,'用途: 戦闘。近接の突撃兵','全高: 13スパン','全重: 300ストーン'),((8,160,100,222),55,'どの変種も','繁殖できない'),((216,136,336,208),276,'権限: 師','警告: 怪力'),
  ((458,142,576,190),515,'感覚は鈍い','追加の誘導が必要'),((464,276,574,336),518,'酸の層があるため','鎧や衣服は','推奨しない'),((194,330,336,392),265,'粘液の保護層が','あっても、速い腐敗は','避けられない'),((2,366,122,426),62,'精神の洗練は最小限','暴走傾向は中程度'),
  ((438,414,588,448),513,'体温:','標準的な哺乳類'),((24,488,166,522),95,'移動方法:','標準的な二足歩行'),((8,528,144,592),75,'等級4の創造体','安全上の注意:','防護服を推奨'),((198,532,382,592),289,'外皮: 多層の設計','標準的な哺乳類','粘液の保護層、酸の被膜'),((444,496,596,588),517,'注意: 強烈な悪臭を','放つ設計。ほかの種の','近くでは慎重に','扱うこと')])}
def surveys():
    for n, (head, blocks) in SURVEY.items():
        pimg, im = load(n); a = np.array(im); tot = a.astype(int).sum(2); ink = (tot < 690).astype(np.uint8)
        cnt, lab, st, _ = cv2.connectedComponentsWithStats(ink, connectivity=8)
        big = np.zeros_like(ink)
        for k in range(1, cnt):
            if st[k][4] > 1500: big[lab == k] = 1
        big = cv2.dilate(big, np.ones((3, 3), np.uint8))
        for x0, y0, x1, y1 in [(0, 0, 600, 26), (20, 26, 598, 58)] + [b[0] for b in blocks]:
            r = a[y0:y1, x0:x1]; r[big[y0:y1, x0:x1] == 0] = 255
        im = Image.fromarray(a); d = ImageDraw.Draw(im); INKC = (62, 48, 30)
        d.text((8, 7), head[0], font=ImageFont.truetype(MINCHO, 15), fill=INKC); d.text((30, 28), head[1], font=ImageFont.truetype(MINCHO, 23), fill=INKC)
        for box, cx, *Ls in blocks:
            w = box[2] - box[0]; px = 15
            while px > 11 and max(ImageFont.truetype(MINCHO, px).getlength(t) for t in Ls) > w + 2: px -= 1
            f = ImageFont.truetype(MINCHO, px); s_ = px + 3; y = (box[1] + box[3]) / 2 - s_ * len(Ls) / 2 + 1
            for i, t in enumerate(Ls):
                x = cx - f.getlength(t) / 2 if cx else box[0] + 9; x = max(2, min(x, 598 - f.getlength(t))); d.text((round(x), round(y + s_ * i)), t, font=f, fill=INKC)
        save(n, im, pimg)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); panels(); headings(); menu(); maps(); surveys()
