from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt


def rgb(hex_color: str) -> RGBColor:
    value = hex_color.strip().lstrip("#")
    return RGBColor(int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16))


C_BG_DARK = rgb("0B1F33")
C_BG_MID = rgb("123A5C")
C_BG_LIGHT = rgb("F5F9FC")
C_CARD = rgb("FFFFFF")
C_PRIMARY = rgb("0B5A84")
C_SECONDARY = rgb("1C7293")
C_ACCENT = rgb("FFB703")
C_TEXT_DARK = rgb("1D2B38")
C_TEXT_LIGHT = rgb("FFFFFF")
C_TEXT_MUTED = rgb("5E6C79")
C_RISK = rgb("B42318")
C_OK = rgb("027A48")


def add_bg(slide, dark: bool = False) -> None:
    if dark:
        bg = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5)
        )
        bg.fill.solid()
        bg.fill.fore_color.rgb = C_BG_DARK
        bg.line.fill.background()

        band = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(0), Inches(5.6), Inches(13.333), Inches(1.9)
        )
        band.fill.solid()
        band.fill.fore_color.rgb = C_BG_MID
        band.fill.transparency = 15
        band.line.fill.background()

        dot1 = slide.shapes.add_shape(
            MSO_SHAPE.OVAL, Inches(10.6), Inches(0.5), Inches(2.2), Inches(2.2)
        )
        dot1.fill.solid()
        dot1.fill.fore_color.rgb = C_SECONDARY
        dot1.fill.transparency = 35
        dot1.line.fill.background()

        dot2 = slide.shapes.add_shape(
            MSO_SHAPE.OVAL, Inches(11.4), Inches(1.1), Inches(1.2), Inches(1.2)
        )
        dot2.fill.solid()
        dot2.fill.fore_color.rgb = C_ACCENT
        dot2.fill.transparency = 10
        dot2.line.fill.background()
    else:
        bg = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5)
        )
        bg.fill.solid()
        bg.fill.fore_color.rgb = C_BG_LIGHT
        bg.line.fill.background()

        top = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.48)
        )
        top.fill.solid()
        top.fill.fore_color.rgb = C_PRIMARY
        top.line.fill.background()


def add_title(slide, title: str, subtitle: str | None = None, dark: bool = False) -> None:
    color = C_TEXT_LIGHT if dark else C_TEXT_DARK
    sub_color = rgb("D2E4F3") if dark else C_TEXT_MUTED

    t = slide.shapes.add_textbox(Inches(0.8), Inches(0.62), Inches(11.5), Inches(0.9))
    tf = t.text_frame
    tf.clear()
    p = tf.paragraphs[0]
    p.text = title
    p.font.name = "Georgia"
    p.font.bold = True
    p.font.size = Pt(38)
    p.font.color.rgb = color

    if subtitle:
        st = slide.shapes.add_textbox(Inches(0.82), Inches(1.52), Inches(11.3), Inches(0.8))
        stf = st.text_frame
        stf.clear()
        sp = stf.paragraphs[0]
        sp.text = subtitle
        sp.font.name = "Calibri"
        sp.font.size = Pt(17)
        sp.font.color.rgb = sub_color


def add_footer(slide, idx: int) -> None:
    box = slide.shapes.add_textbox(Inches(11.75), Inches(7.08), Inches(1.2), Inches(0.3))
    tf = box.text_frame
    tf.clear()
    p = tf.paragraphs[0]
    p.text = f"{idx:02d}"
    p.font.name = "Calibri"
    p.font.size = Pt(11)
    p.font.bold = True
    p.font.color.rgb = C_TEXT_MUTED
    p.alignment = PP_ALIGN.RIGHT


def add_card(slide, x: float, y: float, w: float, h: float, title: str, body: list[str]) -> None:
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    card.fill.solid()
    card.fill.fore_color.rgb = C_CARD
    card.line.color.rgb = rgb("D5E5F1")
    card.line.width = Pt(1.0)
    card.shadow.inherit = False

    t = slide.shapes.add_textbox(Inches(x + 0.25), Inches(y + 0.16), Inches(w - 0.5), Inches(0.4))
    tf = t.text_frame
    tf.clear()
    p = tf.paragraphs[0]
    p.text = title
    p.font.name = "Georgia"
    p.font.bold = True
    p.font.size = Pt(18)
    p.font.color.rgb = C_PRIMARY

    b = slide.shapes.add_textbox(Inches(x + 0.28), Inches(y + 0.62), Inches(w - 0.56), Inches(h - 0.8))
    btf = b.text_frame
    btf.clear()
    for i, line in enumerate(body):
        bp = btf.paragraphs[0] if i == 0 else btf.add_paragraph()
        bp.text = line
        bp.font.name = "Calibri"
        bp.font.size = Pt(14)
        bp.font.color.rgb = C_TEXT_DARK
        bp.level = 0


def add_chip(slide, x: float, y: float, text: str, fill: RGBColor, font: RGBColor = C_TEXT_LIGHT) -> None:
    chip = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(2.0), Inches(0.46))
    chip.fill.solid()
    chip.fill.fore_color.rgb = fill
    chip.line.fill.background()
    tf = chip.text_frame
    tf.clear()
    p = tf.paragraphs[0]
    p.text = text
    p.font.name = "Calibri"
    p.font.bold = True
    p.font.size = Pt(12)
    p.font.color.rgb = font
    p.alignment = PP_ALIGN.CENTER


def build(output_path: Path) -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # Slide 1: cover
    s1 = prs.slides.add_slide(blank)
    add_bg(s1, dark=True)
    add_title(s1, "运营商套餐智能助手", "项目知识分享：聚焦 Agent 原理与工程化落地", dark=True)
    add_chip(s1, 0.82, 2.45, "Routing-First Agent", C_SECONDARY)
    add_chip(s1, 3.0, 2.45, "业务可控执行", C_PRIMARY)
    add_chip(s1, 5.18, 2.45, "LLM 语义理解", C_ACCENT, C_TEXT_DARK)
    desc = s1.shapes.add_textbox(Inches(0.82), Inches(3.2), Inches(8.8), Inches(2.2))
    tf = desc.text_frame
    tf.clear()
    lines = [
        "目标：在客服主流程中实现“高频确定化 + 长尾智能化”",
        "范围：套餐、用量、权益、变更、投诉、续费提醒",
        "结论：当前架构适合可控生产化，但需补齐工具调用与观测闭环",
    ]
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.font.name = "Calibri"
        p.font.size = Pt(17)
        p.font.color.rgb = C_TEXT_LIGHT
    add_footer(s1, 1)

    # Slide 2: agenda
    s2 = prs.slides.add_slide(blank)
    add_bg(s2, dark=False)
    add_title(s2, "分享议程", "先看业务，再看 Agent，再看边界与演进")
    add_card(s2, 0.8, 1.9, 4.0, 4.5, "Part 01 业务场景", [
        "项目覆盖哪些客服流程？",
        "为什么要引入 Agent？",
        "业务价值如何体现？",
    ])
    add_card(s2, 4.95, 1.9, 4.0, 4.5, "Part 02 原理拆解", [
        "路由优先的混合架构",
        "意图识别 -> 领域执行 -> 兜底",
        "记忆机制与用户画像注入",
    ])
    add_card(s2, 9.1, 1.9, 3.45, 4.5, "Part 03 演进路径", [
        "当前能力边界与风险",
        "P0/P1/P2 改造优先级",
        "如何走向生产级 Agent",
    ])
    add_footer(s2, 2)

    # Slide 3: business map
    s3 = prs.slides.add_slide(blank)
    add_bg(s3, dark=False)
    add_title(s3, "业务全景与价值")
    add_card(s3, 0.8, 1.65, 4.0, 2.2, "用户高频诉求", [
        "套餐查询与推荐",
        "用量查看与超额预警",
        "权益领取与过期补偿",
    ])
    add_card(s3, 0.8, 4.0, 4.0, 2.2, "复杂服务诉求", [
        "套餐变更资格与差价解释",
        "扣费争议与网络投诉处理",
        "必要时无缝转人工",
    ])
    add_card(s3, 5.05, 1.65, 3.55, 4.55, "业务收益", [
        "减少重复人工问答",
        "缩短办理路径",
        "统一口径与规则",
        "为后续自动化运营打底",
    ])
    process = s3.shapes.add_shape(MSO_SHAPE.CHEVRON, Inches(8.85), Inches(2.15), Inches(3.7), Inches(0.9))
    process.fill.solid()
    process.fill.fore_color.rgb = C_SECONDARY
    process.line.fill.background()
    pt = process.text_frame.paragraphs[0]
    pt.text = "查询 -> 分析 -> 执行 -> 反馈"
    pt.font.name = "Calibri"
    pt.font.bold = True
    pt.font.size = Pt(14)
    pt.font.color.rgb = C_TEXT_LIGHT
    pt.alignment = PP_ALIGN.CENTER

    stat = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(8.85), Inches(3.35), Inches(3.7), Inches(2.85))
    stat.fill.solid()
    stat.fill.fore_color.rgb = rgb("ECF5FA")
    stat.line.color.rgb = rgb("C3DCEE")
    stf = stat.text_frame
    stf.clear()
    summary = [
        "已定义业务域：6 + 1 兜底",
        "细分意图：19（含预留）",
        "挂载工具：6（未挂载2）",
    ]
    for i, line in enumerate(summary):
        p = stf.paragraphs[0] if i == 0 else stf.add_paragraph()
        p.text = line
        p.font.name = "Calibri"
        p.font.size = Pt(15)
        p.font.bold = True
        p.font.color.rgb = C_TEXT_DARK
    add_footer(s3, 3)

    # Slide 4: architecture
    s4 = prs.slides.add_slide(blank)
    add_bg(s4, dark=False)
    add_title(s4, "Agent 架构总览（Routing-First）")
    layer_x = [0.8, 3.0, 5.2, 7.4, 9.6, 11.2]
    layer_w = [2.0, 2.0, 2.0, 2.0, 1.4, 1.2]
    layer_titles = ["前端", "Chat API", "Intent Router", "Domain Handler", "服务层", "存储"]
    for i, name in enumerate(layer_titles):
        box = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(layer_x[i]), Inches(2.4), Inches(layer_w[i]), Inches(2.6))
        box.fill.solid()
        box.fill.fore_color.rgb = C_CARD
        box.line.color.rgb = rgb("CFE2F2")
        tf = box.text_frame
        tf.clear()
        p = tf.paragraphs[0]
        p.text = name
        p.font.name = "Georgia"
        p.font.bold = True
        p.font.size = Pt(15)
        p.font.color.rgb = C_PRIMARY
        p.alignment = PP_ALIGN.CENTER

    details = [
        "React / Chat",
        "/api/v1/chat",
        "domain + intent / (LLM@T=0)",
        "package/usage/benefit / change/complaint/reminder",
        "functions + services",
        "MySQL / Redis",
    ]
    for i, txt in enumerate(details):
        d = s4.shapes.add_textbox(Inches(layer_x[i] + 0.15), Inches(3.0), Inches(layer_w[i] - 0.3), Inches(1.8))
        dtf = d.text_frame
        dtf.clear()
        p = dtf.paragraphs[0]
        p.text = txt
        p.font.name = "Calibri"
        p.font.size = Pt(13)
        p.font.color.rgb = C_TEXT_DARK
        p.alignment = PP_ALIGN.CENTER

    for i in range(len(layer_titles) - 1):
        conn = s4.shapes.add_connector(
            MSO_CONNECTOR.STRAIGHT,
            Inches(layer_x[i] + layer_w[i]),
            Inches(3.7),
            Inches(layer_x[i + 1]),
            Inches(3.7),
        )
        conn.line.color.rgb = C_SECONDARY
        conn.line.width = Pt(1.5)
        conn.line.end_arrowhead = True

    note = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(5.35), Inches(12.0), Inches(1.45))
    note.fill.solid()
    note.fill.fore_color.rgb = rgb("EAF4FB")
    note.line.color.rgb = rgb("BCD7EA")
    ntf = note.text_frame
    ntf.clear()
    n = ntf.paragraphs[0]
    n.text = "关键特点：优先走确定性业务函数；仅在未命中场景时走通用 LLM 兜底。"
    n.font.name = "Calibri"
    n.font.size = Pt(15)
    n.font.bold = True
    n.font.color.rgb = C_PRIMARY
    add_footer(s4, 4)

    # Slide 5: lifecycle
    s5 = prs.slides.add_slide(blank)
    add_bg(s5, dark=False)
    add_title(s5, "一次请求的生命周期")
    steps = [
        "1 接收消息并校验 user_id",
        "2 初始化 session 与 TelecomAgent",
        "3 LLM 识别 domain + intent",
        "4 命中业务域后执行 handle_*",
        "5 查库/算费/建单/补偿",
        "6 生成结构化中文回复",
        "7 写入 Redis 会话记忆",
        "8 返回 response + suggestions",
    ]
    for i, text in enumerate(steps):
        col = i % 2
        row = i // 2
        x = 0.95 + col * 6.2
        y = 1.7 + row * 1.35
        block = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(5.7), Inches(1.0))
        block.fill.solid()
        block.fill.fore_color.rgb = C_CARD
        block.line.color.rgb = rgb("CEDFED")
        tf = block.text_frame
        tf.clear()
        p = tf.paragraphs[0]
        p.text = text
        p.font.name = "Calibri"
        p.font.bold = True
        p.font.size = Pt(14)
        p.font.color.rgb = C_TEXT_DARK
    add_footer(s5, 5)

    # Slide 6: principle 1
    s6 = prs.slides.add_slide(blank)
    add_bg(s6, dark=False)
    add_title(s6, "原理一：LLM 负责识别，函数负责执行")
    left = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.8), Inches(5.9), Inches(4.9))
    left.fill.solid()
    left.fill.fore_color.rgb = rgb("EAF4FB")
    left.line.color.rgb = rgb("BCD7EA")
    ltf = left.text_frame
    ltf.clear()
    l_lines = [
        "LLM 负责：",
        "• 全局意图识别（domain + intent）",
        "• 投诉分类（类型/情绪/紧急度）",
        "• 长尾问题兜底回复",
        "",
        "特点：",
        "• 语义理解强",
        "• 温度 0 提升一致性",
        "• 失败可降级到 other",
    ]
    for i, line in enumerate(l_lines):
        p = ltf.paragraphs[0] if i == 0 else ltf.add_paragraph()
        p.text = line
        p.font.name = "Calibri"
        p.font.bold = i in {0, 5}
        p.font.size = Pt(15 if i in {0, 5} else 14)
        p.font.color.rgb = C_TEXT_DARK

    right = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.95), Inches(1.8), Inches(5.6), Inches(4.9))
    right.fill.solid()
    right.fill.fore_color.rgb = C_CARD
    right.line.color.rgb = rgb("CEDFED")
    rtf = right.text_frame
    rtf.clear()
    r_lines = [
        "函数/服务负责：",
        "• 查询当前套餐、用量、权益",
        "• 变更资格与差价计算",
        "• 投诉建单与自动补偿",
        "",
        "结果：",
        "• 核心动作可控、可审计",
        "• 降低模型幻觉对业务风险",
        "• 便于做规则迭代",
    ]
    for i, line in enumerate(r_lines):
        p = rtf.paragraphs[0] if i == 0 else rtf.add_paragraph()
        p.text = line
        p.font.name = "Calibri"
        p.font.bold = i in {0, 5}
        p.font.size = Pt(15 if i in {0, 5} else 14)
        p.font.color.rgb = C_TEXT_DARK
    add_footer(s6, 6)

    # Slide 7: principle 2
    s7 = prs.slides.add_slide(blank)
    add_bg(s7, dark=False)
    add_title(s7, "原理二：会话记忆 + 画像注入 + 兜底对话")
    add_card(s7, 0.8, 1.75, 4.0, 4.9, "记忆机制", [
        "Redis 按 session_id 存储对话",
        "默认只取最近 10 条历史",
        "会话 TTL 默认 1 小时",
        "目标是多轮连贯，而非长期学习",
    ])
    add_card(s7, 4.95, 1.75, 4.0, 4.9, "画像注入", [
        "兜底分支拼接用户画像 JSON",
        "包含用户状态、估算价值、待领权益",
        "帮助 LLM 生成更贴近业务的答复",
    ])
    add_card(s7, 9.1, 1.75, 3.45, 4.9, "兜底机制", [
        "未命中 handler 时才触发",
        "System Prompt 约束语气与规则",
        "输出后仍走 need_human 检测",
    ])
    add_footer(s7, 7)

    # Slide 8: walkthrough usage
    s8 = prs.slides.add_slide(blank)
    add_bg(s8, dark=False)
    add_title(s8, "场景走读 A：用量查询")
    timeline = [
        ("用户输入", "“我这个月用了多少流量？”"),
        ("意图识别", "domain=usage, type=query_usage"),
        ("数据获取", "get_realtime_usage + 当前套餐配额"),
        ("个性化回复", "按 age_group 调整文案风格"),
        ("结果返回", "response + suggestions + memory"),
    ]
    for i, (head, body) in enumerate(timeline):
        y = 1.8 + i * 1.05
        bubble = s8.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.1), Inches(y), Inches(11.1), Inches(0.8))
        bubble.fill.solid()
        bubble.fill.fore_color.rgb = C_CARD
        bubble.line.color.rgb = rgb("CFE2F2")
        t = bubble.text_frame
        t.clear()
        p = t.paragraphs[0]
        p.text = f"{head}：{body}"
        p.font.name = "Calibri"
        p.font.size = Pt(14)
        p.font.color.rgb = C_TEXT_DARK
        p.font.bold = True if i == 0 else False
    add_footer(s8, 8)

    # Slide 9: walkthrough complaint
    s9 = prs.slides.add_slide(blank)
    add_bg(s9, dark=False)
    add_title(s9, "场景走读 B：投诉与退款")
    left2 = s9.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.7), Inches(6.0), Inches(4.9))
    left2.fill.solid()
    left2.fill.fore_color.rgb = C_CARD
    left2.line.color.rgb = rgb("CEDFED")
    l2 = left2.text_frame
    l2.clear()
    content = [
        "输入：\"你们重复扣费了，给我退钱\"",
        "",
        "1) classify_complaint 做投诉分类",
        "2) 情绪高危则优先转人工",
        "3) 否则进入 billing_dispute 规则",
        "4) 命中异常 -> 自动退款 + 补偿",
        "5) 未命中异常 -> 创建工单并回传编号",
    ]
    for i, line in enumerate(content):
        p = l2.paragraphs[0] if i == 0 else l2.add_paragraph()
        p.text = line
        p.font.name = "Calibri"
        p.font.size = Pt(14)
        p.font.color.rgb = C_TEXT_DARK
        p.font.bold = i == 0

    risk = s9.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.1), Inches(1.7), Inches(5.45), Inches(2.2))
    risk.fill.solid()
    risk.fill.fore_color.rgb = rgb("FFF1F3")
    risk.line.color.rgb = rgb("F5C4CC")
    rtf = risk.text_frame
    rtf.clear()
    rp = rtf.paragraphs[0]
    rp.text = "风险提醒"
    rp.font.name = "Georgia"
    rp.font.bold = True
    rp.font.size = Pt(18)
    rp.font.color.rgb = C_RISK
    for line in ["扣费核查当前基于规则示例，不是完整计费对账系统。", "对外需明确“示例能力”与“生产能力”边界。"]:
        p = rtf.add_paragraph()
        p.text = f"• {line}"
        p.font.name = "Calibri"
        p.font.size = Pt(13)
        p.font.color.rgb = C_TEXT_DARK

    good = s9.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.1), Inches(4.2), Inches(5.45), Inches(2.4))
    good.fill.solid()
    good.fill.fore_color.rgb = rgb("ECFDF3")
    good.line.color.rgb = rgb("B7E0C2")
    gtf = good.text_frame
    gtf.clear()
    gp = gtf.paragraphs[0]
    gp.text = "收益"
    gp.font.name = "Georgia"
    gp.font.bold = True
    gp.font.size = Pt(18)
    gp.font.color.rgb = C_OK
    for line in ["愤怒投诉可快速识别并转人工，降低升级风险。", "常见扣费争议可自动闭环，减少一线人工负载。"]:
        p = gtf.add_paragraph()
        p.text = f"• {line}"
        p.font.name = "Calibri"
        p.font.size = Pt(13)
        p.font.color.rgb = C_TEXT_DARK
    add_footer(s9, 9)

    # Slide 10: boundaries
    s10 = prs.slides.add_slide(blank)
    add_bg(s10, dark=False)
    add_title(s10, "当前能力边界与技术债")
    add_card(s10, 0.8, 1.75, 4.1, 4.9, "未闭环能力", [
        "query_detail / compare 已识别未专门处理",
        "change_history 仍为占位实现",
        "部分投诉/退款逻辑是示例规则",
    ])
    add_card(s10, 5.05, 1.75, 4.1, 4.9, "架构欠账", [
        "tools 已初始化但未在兜底分支调用",
        "JSON 结构解析失败回退较粗糙",
        "缺少在线评估与观测仪表盘",
    ])
    add_card(s10, 9.3, 1.75, 3.25, 4.9, "运维风险", [
        "意图误判导致错路由",
        "随机模拟逻辑影响可预测性",
        "生产上线需灰度 + 回归集",
    ])
    add_footer(s10, 10)

    # Slide 11: roadmap
    s11 = prs.slides.add_slide(blank)
    add_bg(s11, dark=False)
    add_title(s11, "演进路线图（P0 / P1 / P2）")
    add_card(s11, 0.8, 1.8, 3.9, 4.8, "P0 立即补齐", [
        "补齐套餐详情与对比 handler",
        "加 JSON 校验与重试回退",
        "基于场景清单做自动回归",
    ])
    add_card(s11, 4.95, 1.8, 3.9, 4.8, "P1 稳定增强", [
        "兜底分支接入真实 Tool Calling",
        "建设意图准确率与转人工率指标",
        "接入真实计费/工单系统",
    ])
    add_card(s11, 9.1, 1.8, 3.45, 4.8, "P2 能力升级", [
        "跨会话偏好记忆（合规前提）",
        "策略配置化与A/B实验",
        "持续优化Prompt与成本效率",
    ])
    arrow1 = s11.shapes.add_connector(
        MSO_CONNECTOR.STRAIGHT, Inches(4.72), Inches(4.25), Inches(4.95), Inches(4.25)
    )
    arrow1.line.color.rgb = C_SECONDARY
    arrow1.line.end_arrowhead = True
    arrow2 = s11.shapes.add_connector(
        MSO_CONNECTOR.STRAIGHT, Inches(8.88), Inches(4.25), Inches(9.1), Inches(4.25)
    )
    arrow2.line.color.rgb = C_SECONDARY
    arrow2.line.end_arrowhead = True
    add_footer(s11, 11)

    # Slide 12: summary
    s12 = prs.slides.add_slide(blank)
    add_bg(s12, dark=True)
    add_title(s12, "总结", "这不是“全自动幻想型 Agent”，而是“业务可控型 Agent”", dark=True)
    panel = s12.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.9), Inches(2.05), Inches(11.8), Inches(3.85))
    panel.fill.solid()
    panel.fill.fore_color.rgb = rgb("163B5C")
    panel.fill.transparency = 8
    panel.line.color.rgb = rgb("3E6F95")
    tf = panel.text_frame
    tf.clear()
    bullets = [
        "架构范式：Routing-First + 规则执行 + LLM兜底",
        "当前优势：主流程稳定、规则可控、扩展成本可预估",
        "核心缺口：未闭环意图、工具调用未打通、观测体系不足",
        "下一步：先补闭环与评估，再做智能化深水区升级",
    ]
    for i, line in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.font.name = "Calibri"
        p.font.size = Pt(18 if i == 0 else 16)
        p.font.bold = True if i == 0 else False
        p.font.color.rgb = C_TEXT_LIGHT
    q = s12.shapes.add_textbox(Inches(0.9), Inches(6.35), Inches(8.0), Inches(0.7))
    qtf = q.text_frame
    qtf.clear()
    qp = qtf.paragraphs[0]
    qp.text = "Q&A | 可现场演示：usage / benefit / complaint 三条链路"
    qp.font.name = "Georgia"
    qp.font.size = Pt(18)
    qp.font.bold = True
    qp.font.color.rgb = rgb("FFE4A3")
    add_footer(s12, 12)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(output_path))


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    out = root / "docs" / "telecom-agent-knowledge-sharing.pptx"
    build(out)
    print(f"Generated: {out}")
