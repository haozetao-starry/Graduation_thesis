from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


OUT_DIR = Path("thesis_assets")
OUT_DIR.mkdir(exist_ok=True)

FONT_DIR = Path(r"C:\Windows\Fonts")
FONT_SONG = str(FONT_DIR / "simsun.ttc")
FONT_HEI = str(FONT_DIR / "simhei.ttf")
FONT_TIMES = str(FONT_DIR / "times.ttf")


def cn_font(size, bold=False):
    path = FONT_HEI if bold else FONT_SONG
    return ImageFont.truetype(path, size)


def en_font(size, bold=False):
    path = FONT_TIMES if Path(FONT_TIMES).exists() else FONT_SONG
    return ImageFont.truetype(path, size)


def draw_centered(draw, xy, text, font, fill=(0, 0, 0)):
    bbox = draw.textbbox((0, 0), text, font=font)
    x = xy[0] - (bbox[2] - bbox[0]) / 2
    y = xy[1] - (bbox[3] - bbox[1]) / 2
    draw.text((x, y), text, font=font, fill=fill)


def arrow(draw, p1, p2, fill=(36, 73, 121), width=5):
    draw.line([p1, p2], fill=fill, width=width)
    import math
    angle = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
    size = 14
    a1 = angle + math.pi / 8
    a2 = angle - math.pi / 8
    p3 = (p2[0] - size * math.cos(a1), p2[1] - size * math.sin(a1))
    p4 = (p2[0] - size * math.cos(a2), p2[1] - size * math.sin(a2))
    draw.polygon([p2, p3, p4], fill=fill)


def box(draw, rect, text, fill, outline=(36, 73, 121), radius=18, font=None):
    draw.rounded_rectangle(rect, radius=radius, fill=fill, outline=outline, width=3)
    x1, y1, x2, y2 = rect
    draw_centered(draw, ((x1 + x2) / 2, (y1 + y2) / 2), text, font or cn_font(36, True))


def create_hardware_block():
    img = Image.new("RGB", (1800, 980), "white")
    draw = ImageDraw.Draw(img)
    title_font = cn_font(42, True)
    body_font = cn_font(28)
    draw_centered(draw, (900, 55), "电路模型探究装置硬件总体框图", title_font, (24, 24, 24))

    boxes = {
        "power": (90, 200, 370, 320),
        "fpga": (760, 160, 1080, 320),
        "dac": (440, 470, 700, 590),
        "unknown": (790, 470, 1110, 590),
        "adc": (1190, 470, 1450, 590),
        "oled": (1210, 180, 1510, 300),
    }
    box(draw, boxes["power"], "Type-C 5V\n电源模块", (231, 242, 255), font=cn_font(32, True))
    box(draw, boxes["fpga"], "Cyclone IV FPGA\nEP4CE15F17C8", (226, 239, 218), font=cn_font(30, True))
    box(draw, boxes["dac"], "DA模块\nAD9708", (255, 242, 204), font=cn_font(32, True))
    box(draw, boxes["unknown"], "未知二级RLC\n无源滤波网络", (244, 204, 204), font=cn_font(32, True))
    box(draw, boxes["adc"], "AD模块\nAD9280", (217, 210, 233), font=cn_font(32, True))
    box(draw, boxes["oled"], "0.96寸 OLED\n显示模块", (255, 229, 153), font=cn_font(30, True))

    arrow(draw, (370, 230), (760, 230))
    arrow(draw, (910, 320), (910, 470))
    arrow(draw, (700, 530), (790, 530))
    arrow(draw, (1110, 530), (1190, 530))
    arrow(draw, (1320, 470), (1320, 320))
    arrow(draw, (1190, 260), (1080, 260))
    arrow(draw, (1080, 220), (1510, 220))
    arrow(draw, (1080, 280), (1210, 280))

    draw.text((460, 410), "DDS扫频激励", font=body_font, fill=(36, 73, 121))
    draw.text((855, 625), "模拟激励 / 响应信号", font=body_font, fill=(36, 73, 121))
    draw.text((1200, 360), "采样数据回传", font=body_font, fill=(36, 73, 121))
    draw.text((1180, 120), "状态与结果显示", font=body_font, fill=(36, 73, 121))
    draw.text((165, 350), "5V输入\n3.3V稳压", font=body_font, fill=(80, 80, 80))

    img.save(OUT_DIR / "hardware_block.png")


def zigzag(draw, start_x, y, length=150, step=22, amp=18, width=4):
    points = [(start_x, y)]
    x = start_x
    up = True
    while x < start_x + length:
        x += step
        points.append((x, y - amp if up else y + amp))
        up = not up
    draw.line(points, fill=(0, 0, 0), width=width)


def coil(draw, start_x, y, loops=5, radius=18, width=4):
    x = start_x
    for _ in range(loops):
        draw.arc((x, y - radius, x + radius * 2, y + radius), 180, 0, fill=(0, 0, 0), width=width)
        x += radius * 2


def create_rlc_schematic():
    img = Image.new("RGB", (1600, 850), "white")
    draw = ImageDraw.Draw(img)
    title_font = cn_font(40, True)
    body_font = cn_font(30)
    draw_centered(draw, (800, 60), "未知RLC无源网络原理示意图", title_font)

    y = 300
    draw.line((120, y, 240, y), fill="black", width=5)
    zigzag(draw, 240, y, length=180)
    draw.text((295, 225), "R", font=body_font, fill="black")
    draw.line((420, y, 500, y), fill="black", width=5)
    coil(draw, 500, y, loops=5, radius=18, width=5)
    draw.text((575, 225), "L", font=body_font, fill="black")
    draw.line((680, y, 1120, y), fill="black", width=5)
    draw.ellipse((1080, y - 8, 1096, y + 8), fill="black")

    draw.line((900, y, 900, 430), fill="black", width=5)
    draw.line((860, 430, 940, 430), fill="black", width=5)
    draw.line((860, 470, 940, 470), fill="black", width=5)
    draw.line((900, 470, 900, 560), fill="black", width=5)
    draw.text((945, 435), "C", font=body_font, fill="black")

    draw.line((760, 560, 1040, 560), fill="black", width=5)
    draw.line((820, 590, 980, 590), fill="black", width=5)
    draw.line((870, 620, 930, 620), fill="black", width=5)

    draw.text((70, 245), "Vin", font=body_font, fill="black")
    draw.text((1125, 245), "Vout", font=body_font, fill="black")
    draw.text((490, 700), "图中仅给出用于论文说明的RLC二级无源网络示意结构", font=cn_font(24), fill=(80, 80, 80))
    draw.text((470, 740), "实际元件连接与参数以待测对象和系统辨识结果为准", font=cn_font(24), fill=(80, 80, 80))

    img.save(OUT_DIR / "rlc_schematic.png")


def create_software_flow():
    img = Image.new("RGB", (1800, 2200), "white")
    draw = ImageDraw.Draw(img)
    title_font = cn_font(42, True)
    box_font = cn_font(30, True)
    small_font = cn_font(24)
    draw_centered(draw, (900, 55), "未知电路模型探究软件流程图", title_font)

    boxes = [
        (540, 120, 1260, 220, "系统初始化"),
        (540, 270, 1260, 370, "参数配置与模式选择"),
        (540, 420, 1260, 520, "FPGA内部DDS产生扫频激励"),
        (540, 570, 1260, 670, "AD9708输出激励信号"),
        (540, 720, 1260, 820, "未知RLC网络响应"),
        (540, 870, 1260, 970, "AD9280采样并写入RAM"),
        (540, 1020, 1260, 1120, "FFT提取幅频与相频特征"),
        (540, 1170, 1260, 1270, "RLS参数估计"),
        (540, 1320, 1260, 1420, "幅频-相频融合法辅助判别"),
        (540, 1470, 1260, 1570, "误差检测与参数反馈"),
        (540, 1620, 1260, 1720, "生成等效输出波形"),
        (540, 1770, 1260, 1870, "OLED显示结果与系统状态"),
    ]

    fill_colors = [
        (226, 239, 218), (226, 239, 218), (231, 242, 255), (255, 242, 204),
        (244, 204, 204), (217, 210, 233), (226, 239, 218), (255, 229, 153),
        (255, 229, 153), (231, 242, 255), (255, 242, 204), (226, 239, 218),
    ]

    for rect, fill in zip(boxes, fill_colors):
        x1, y1, x2, y2, text = rect
        box(draw, (x1, y1, x2, y2), text, fill, font=box_font)

    for i in range(len(boxes) - 1):
        x1, y1, x2, y2, _ = boxes[i]
        nx1, ny1, nx2, ny2, _ = boxes[i + 1]
        arrow(draw, ((x1 + x2) / 2, y2), ((nx1 + nx2) / 2, ny1))

    draw.text((1280, 1490), "若误差超阈值\n则重新采样或继续迭代", font=small_font, fill=(36, 73, 121))
    draw.line((1260, 1520, 1440, 1520), fill=(36, 73, 121), width=4)
    draw.line((1440, 1520, 1440, 920), fill=(36, 73, 121), width=4)
    arrow(draw, (1440, 920), (1260, 920))

    img.save(OUT_DIR / "software_flow.png")


if __name__ == "__main__":
    create_hardware_block()
    create_rlc_schematic()
    create_software_flow()
