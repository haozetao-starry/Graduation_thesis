from copy import deepcopy

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml.ns import qn
from docx.shared import Cm, Pt


WORK_FILE = "thesis_work.docx"
OUTPUT_FILE = "电路模型探究装置设计与实现.docx"


def insert_paragraph_after(paragraph, text="", style=None):
    new_p = deepcopy(paragraph._p)
    for child in list(new_p):
        new_p.remove(child)
    paragraph._p.addnext(new_p)
    parent = paragraph._parent
    target = None
    for p in parent.paragraphs:
        if p._p is new_p:
            target = p
            break
    if target is None:
        raise RuntimeError("Failed to locate inserted paragraph")
    if style:
        target.style = style
    if text:
        target.add_run(text)
    return target


def set_run_font(run, east_asia, western, size, bold=False):
    run.font.name = western
    run._element.rPr.rFonts.set(qn("w:eastAsia"), east_asia)
    run.font.size = Pt(size)
    run.bold = bold


def style_body(paragraph):
    fmt = paragraph.paragraph_format
    fmt.first_line_indent = Cm(0.85)
    fmt.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    fmt.space_before = Pt(0)
    fmt.space_after = Pt(0)
    paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    for run in paragraph.runs:
        set_run_font(run, "宋体", "Times New Roman", 12)


def style_equation(paragraph):
    fmt = paragraph.paragraph_format
    fmt.first_line_indent = Cm(0)
    fmt.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    fmt.space_before = Pt(0)
    fmt.space_after = Pt(0)
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in paragraph.runs:
        set_run_font(run, "Times New Roman", "Times New Roman", 12)


def style_caption(paragraph):
    fmt = paragraph.paragraph_format
    fmt.first_line_indent = Cm(0)
    fmt.line_spacing_rule = WD_LINE_SPACING.SINGLE
    fmt.space_before = Pt(3)
    fmt.space_after = Pt(3)
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in paragraph.runs:
        set_run_font(run, "宋体", "Times New Roman", 10.5)


def insert_picture_after(paragraph, image_path, caption_text, width_cm=14.5):
    pic_para = insert_paragraph_after(paragraph, "")
    pic_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pic_para.paragraph_format.first_line_indent = Cm(0)
    pic_para.paragraph_format.space_before = Pt(6)
    pic_para.paragraph_format.space_after = Pt(3)
    run = pic_para.add_run()
    run.add_picture(image_path, width=Cm(width_cm))

    cap_para = insert_paragraph_after(pic_para, caption_text)
    style_caption(cap_para)
    return cap_para


def main():
    doc = Document(WORK_FILE)
    body_style = doc.paragraphs[70].style
    paragraphs = doc.paragraphs
    text_map = {p.text.strip(): p for p in paragraphs if p.text.strip()}

    # 2.1 hardware block diagram
    p = text_map["系统的基本信号链路为：FPGA内部DDS生成扫频激励数据，经AD9708数模转换后施加到未知电路模型输入端；未知二级RLC无源滤波网络对激励信号产生响应后，其输出经AD9280采样并送入FPGA内部缓存；随后FPGA调用频域分析与参数辨识功能模块，对未知电路特性进行提取和估计，并将结果显示在OLED上，同时用于后续等效输出信号生成。该结构实现了激励、采集、分析和复现输出的闭环设计。"]
    p = insert_picture_after(p, "thesis_assets/hardware_block.png", "图2-1 电路模型探究装置硬件总体框图")

    # 2.3 schematic + formulas
    base = text_map["在系统工作过程中，未知电路模型模块通过输入端接受来自AD9708输出的扫频激励信号，通过输出端将响应信号送至AD9280进行采样。装置不依赖人工逐点测试，而是通过自动扫频、响应采集和参数估计完成对该未知无源滤波网络的类型判别与模型重建，因此未知电路模型模块在整个系统中承担着被激励、被分析和被复现的核心对象角色。"]
    base = insert_picture_after(base, "thesis_assets/rlc_schematic.png", "图2-2 未知RLC无源网络原理示意图")
    p1 = insert_paragraph_after(base, "为了统一描述未知二级RLC无源滤波网络的动态特性，可将其传递函数表示为二阶有理式：", body_style)
    style_body(p1)
    p2 = insert_paragraph_after(p1, "H(s) = Y(s) / X(s) = (b2 s^2 + b1 s + b0) / (a2 s^2 + a1 s + a0)    （2-1）", body_style)
    style_equation(p2)
    p3 = insert_paragraph_after(p2, "式中，a2、a1、a0和b2、b1、b0为由待测RLC网络结构与元件参数共同决定的系数。为了保证采样结果能够完整表征待测网络的频率响应，还应满足采样定理要求：", body_style)
    style_body(p3)
    p4 = insert_paragraph_after(p3, "f_s ≥ 2 f_max    （2-2）", body_style)
    style_equation(p4)

    # 3.1 software flow
    sbase = text_map["该流程设计强调自动化与实时性。在系统启动后，用户仅需完成必要参数设定，装置即可自动完成对未知二级RLC无源滤波器的激励、响应采集、频域分析与参数辨识，并根据结果进一步实现等效输出复现。通过将各功能模块划分清晰，可提高系统的可维护性和后续扩展性。"]
    sbase = insert_picture_after(sbase, "thesis_assets/software_flow.png", "图3-1 未知电路模型探究软件流程图", width_cm=12.8)

    # 3.2 DDS formula
    p = text_map["为减小频率漂移和时序偏差对后续分析结果的影响，DDS模块与AD采样控制模块采用统一系统时钟驱动。通过这种方式，可使激励输出与响应采集在统一时序基准下运行，提高采样结果与激励频点之间的对应关系，为幅频与相频特性提取提供可靠条件。"]
    p1 = insert_paragraph_after(p, "在DDS设计中，输出频率与频率控制字之间满足如下关系：", body_style)
    style_body(p1)
    p2 = insert_paragraph_after(p1, "f_out = (K / 2^N) · f_clk    （3-1）", body_style)
    style_equation(p2)
    p3 = insert_paragraph_after(p2, "其中，K为频率控制字，N为相位累加器位宽，f_clk为系统时钟频率。通过改变K的取值，可实现扫频激励的步进控制。", body_style)
    style_body(p3)

    # 3.4 FFT formulas
    p = text_map["在实现思路上，FFT模块可基于IP核完成，以降低底层复杂度并提高设计效率。通过对采样点数、窗函数和频率分辨率进行合理配置，系统能够获得较稳定的频域特征数据，为RLS递推估计和幅相融合校验提供输入依据。"]
    p1 = insert_paragraph_after(p, "对FFT输出的复数频域数据，可进一步计算幅值与相位：", body_style)
    style_body(p1)
    p2 = insert_paragraph_after(p1, "A(k) = √(Re^2(k) + Im^2(k))    （3-2）", body_style)
    style_equation(p2)
    p3 = insert_paragraph_after(p2, "φ(k) = atan2(Im(k), Re(k))    （3-3）", body_style)
    style_equation(p3)

    # 3.5 RLS formulas
    p = text_map["在具体流程上，系统先根据FFT获得的幅频和相频特征构造辨识输入，再由RLS模块递推求解等效模型参数。若拟合误差超过预设阈值，可重新触发采集或继续迭代更新，以提升参数估计精度。同时，幅频—相频融合法作为辅助校验手段，用于验证辨识结果与滤波器类型是否一致，从而提高参数判断的可靠性。"]
    p1 = insert_paragraph_after(p, "RLS算法的核心更新过程可写为：", body_style)
    style_body(p1)
    p2 = insert_paragraph_after(p1, "K(n) = P(n-1)x(n) / [ λ + x^T(n)P(n-1)x(n) ]    （3-4）", body_style)
    style_equation(p2)
    p3 = insert_paragraph_after(p2, "θ(n) = θ(n-1) + K(n)[ d(n) - x^T(n)θ(n-1) ]    （3-5）", body_style)
    style_equation(p3)
    p4 = insert_paragraph_after(p3, "P(n) = λ^-1 [ P(n-1) - K(n)x^T(n)P(n-1) ]    （3-6）", body_style)
    style_equation(p4)
    p5 = insert_paragraph_after(p4, "式中，x(n)为输入向量，d(n)为期望输出，θ(n)为待估参数向量，P(n)为协方差矩阵，λ为遗忘因子。通过递推更新，可实现未知滤波网络参数的在线估计。", body_style)
    style_body(p5)

    doc.save(WORK_FILE)
    doc.save(OUTPUT_FILE)


if __name__ == "__main__":
    main()
