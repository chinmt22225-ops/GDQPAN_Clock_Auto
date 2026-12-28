# -*- coding: utf-8 -*-
"""
Tạo tài liệu kỹ thuật và hướng dẫn sử dụng phần mềm Android (.APK)
Phiên bản: GDQPAN-1.4.17-K471-Updated-R7.apk (versionCode 27)
Trung tâm Giáo dục Quốc phòng và An ninh - ĐHQG-HCM
"""

import os
import sys
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

import docx
from docx.shared import Inches, Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

ROOT = Path(r"d:\GDQPAN\Web Báo thức")
LOGO_PATH = ROOT / "mobile" / "www" / "assets" / "logo_gdqpan.png"
SCREENS_DIR = Path(r"C:\Users\ADMIN\.gemini\antigravity\brain\97dddf75-905c-47f7-8af8-8ac93dcfe16d\scratch\doc_screens")
OUTPUT_DOCX = ROOT / "THUYET_MINH_KY_THUAT_VA_HUONG_DAN_SU_DUNG_APK_GDQPAN_R7.docx"

COLOR_ARMY_GREEN = RGBColor(6, 76, 55)       # #064C37
COLOR_DARK_GREEN = RGBColor(10, 77, 60)      # #0A4D3C
COLOR_CRIMSON = RGBColor(192, 57, 43)        # #C0392B
COLOR_GOLD = RGBColor(168, 120, 14)          # #A8780E
COLOR_NAVY = RGBColor(27, 79, 114)           # #1B4F72
COLOR_CHARCOAL = RGBColor(44, 62, 80)        # #2C3E50
COLOR_DARK_TEXT = RGBColor(30, 41, 59)       # #1E293B
COLOR_MUTED = RGBColor(100, 116, 139)        # #64748B
COLOR_WHITE = RGBColor(255, 255, 255)

HEX_ARMY_GREEN = "064C37"
HEX_LIGHT_GREEN = "EAF7F0"
HEX_CRIMSON = "C0392B"
HEX_LIGHT_RED = "FDEDEC"
HEX_NAVY = "1B4F72"
HEX_LIGHT_BLUE = "EBF5FB"
HEX_GOLD = "B48214"
HEX_LIGHT_YELLOW = "FEF9E7"
HEX_BORDER_GRAY = "CBD5E1"
HEX_ZEBRA = "F8FAFC"


def set_cell_margins(cell, top=110, bottom=110, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)


def set_cell_shading(cell, color_hex):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_left_border_only(cell, color_hex="064C37", sz="30"):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'  <w:top w:val="none"/>'
        f'  <w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color_hex}"/>'
        f'  <w:bottom w:val="none"/>'
        f'  <w:right w:val="none"/>'
        f'</w:tcBorders>'
    )
    tcPr.append(tcBorders)


def set_table_borders(table, color_hex=HEX_BORDER_GRAY, sz="4"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color_hex}"/>'
        f'  <w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color_hex}"/>'
        f'  <w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color_hex}"/>'
        f'  <w:insideV w:val="single" w:sz="2" w:space="0" w:color="E2E8F0"/>'
        f'  <w:left w:val="none"/>'
        f'  <w:right w:val="none"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def format_run(run, font_name="Times New Roman", size_pt=11, bold=False, italic=False, color_rgb=COLOR_DARK_TEXT):
    run.font.name = font_name
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    if color_rgb:
        run.font.color.rgb = color_rgb


def add_page_number_field(paragraph):
    run_pre = paragraph.add_run("Trang ")
    format_run(run_pre, size_pt=9.5, italic=True, color_rgb=COLOR_MUTED)
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls('w'))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls('w'))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls('w'))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls('w'))
    r_num = paragraph.add_run()
    format_run(r_num, size_pt=9.5, bold=True, color_rgb=COLOR_ARMY_GREEN)
    r_num._r.append(fldChar1)
    r_num._r.append(instrText)
    r_num._r.append(fldChar2)
    r_num._r.append(fldChar3)


def add_part_banner(doc, part_label, part_title):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tbl.columns[0].width = Inches(6.5)
    cell = tbl.cell(0, 0)
    set_cell_shading(cell, HEX_ARMY_GREEN)
    set_cell_margins(cell, top=140, bottom=140, left=200, right=200)
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    r1 = p.add_run(part_label + "\n")
    format_run(r1, size_pt=10, bold=True, color_rgb=RGBColor(255, 225, 102))
    r2 = p.add_run(part_title)
    format_run(r2, size_pt=14, bold=True, color_rgb=COLOR_WHITE)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)
    sp.paragraph_format.keep_with_next = True


def add_h1(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.keep_with_next = True
    pPr = p._p.get_or_add_pPr()
    pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="8" w:space="3" w:color="{HEX_ARMY_GREEN}"/></w:pBdr>')
    pPr.append(pBdr)
    r = p.add_run(text)
    format_run(r, size_pt=13.5, bold=True, color_rgb=COLOR_ARMY_GREEN)
    return p


def add_h2(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    format_run(r, size_pt=12, bold=True, color_rgb=COLOR_CRIMSON)
    return p


def add_h3(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    format_run(r, size_pt=11.5, bold=True, color_rgb=COLOR_NAVY)
    return p


def add_p(doc, text, bold_prefix="", space_after=4):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.22
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        format_run(r_pre, size_pt=11, bold=True, color_rgb=COLOR_DARK_TEXT)
    r = p.add_run(text)
    format_run(r, size_pt=11, color_rgb=COLOR_DARK_TEXT)
    return p


def add_bullet(doc, text, bold_prefix=""):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.18
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        format_run(r_pre, size_pt=11, bold=True, color_rgb=COLOR_DARK_TEXT)
    r = p.add_run(text)
    format_run(r, size_pt=11, color_rgb=COLOR_DARK_TEXT)
    return p


def add_step(doc, step_num, title, desc):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.left_indent = Inches(0.18)
    p.paragraph_format.line_spacing = 1.2
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r_num = p.add_run(f"Bước {step_num} — {title}: ")
    format_run(r_num, size_pt=11, bold=True, color_rgb=COLOR_ARMY_GREEN)
    r_desc = p.add_run(desc)
    format_run(r_desc, size_pt=11, color_rgb=COLOR_DARK_TEXT)
    return p


def add_callout(doc, title, text, box_type="info"):
    styles = {
        "info": (HEX_NAVY, HEX_LIGHT_BLUE, COLOR_NAVY),
        "tip": (HEX_ARMY_GREEN, HEX_LIGHT_GREEN, COLOR_ARMY_GREEN),
        "warn": (HEX_CRIMSON, HEX_LIGHT_RED, COLOR_CRIMSON),
        "gold": (HEX_GOLD, HEX_LIGHT_YELLOW, COLOR_GOLD),
    }
    border_hex, bg_hex, title_rgb = styles.get(box_type, styles["info"])
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tbl.columns[0].width = Inches(6.5)
    cell = tbl.cell(0, 0)
    set_cell_left_border_only(cell, color_hex=border_hex, sz="30")
    set_cell_shading(cell, bg_hex)
    set_cell_margins(cell, top=110, bottom=110, left=180, right=180)
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.18
    r_t = p.add_run(f"{title}\n")
    format_run(r_t, size_pt=11, bold=True, color_rgb=title_rgb)
    r_b = p.add_run(text)
    format_run(r_b, size_pt=10.5, color_rgb=COLOR_DARK_TEXT)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)


def add_data_table(doc, headers, rows, col_widths):
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_table_borders(tbl)

    # Header row
    hdr_row = tbl.rows[0]
    trPr = hdr_row._tr.get_or_add_trPr()
    trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    for i, h in enumerate(headers):
        cell = hdr_row.cells[i]
        cell.width = Inches(col_widths[i])
        set_cell_shading(cell, HEX_ARMY_GREEN)
        set_cell_margins(cell, top=100, bottom=100, left=120, right=120)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        format_run(r, size_pt=10.5, bold=True, color_rgb=COLOR_WHITE)

    # Data rows
    for r_idx, row_data in enumerate(rows):
        row = tbl.rows[r_idx + 1]
        bg = HEX_ZEBRA if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row_data):
            cell = row.cells[c_idx]
            cell.width = Inches(col_widths[c_idx])
            set_cell_shading(cell, bg)
            set_cell_margins(cell, top=90, bottom=90, left=120, right=120)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            r = p.add_run(str(val))
            format_run(r, size_pt=10, bold=(c_idx == 0), color_rgb=COLOR_DARK_TEXT)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)


def add_screenshot_pair(doc, img1_name, cap1, img2_name, cap2, width_in=2.75):
    tbl = doc.add_table(rows=2, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    for idx, (img_name, cap) in enumerate([(img1_name, cap1), (img2_name, cap2)]):
        c_img = tbl.cell(0, idx)
        c_cap = tbl.cell(1, idx)
        c_img.width = Inches(3.25)
        c_cap.width = Inches(3.25)
        set_cell_margins(c_img, top=60, bottom=40, left=80, right=80)
        set_cell_margins(c_cap, top=20, bottom=80, left=80, right=80)
        p_img = c_img.paragraphs[0]
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.keep_with_next = True
        img_path = SCREENS_DIR / img_name
        if img_path.exists():
            p_img.add_run().add_picture(str(img_path), width=Inches(width_in))
        p_cap = c_cap.paragraphs[0]
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p_cap.add_run(cap)
        format_run(r, size_pt=9.5, italic=True, color_rgb=COLOR_MUTED)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)


def add_single_screenshot(doc, img_name, caption, width_in=2.9):
    img_path = SCREENS_DIR / img_name
    if not img_path.exists():
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(img_path), width=Inches(width_in))

    pc = doc.add_paragraph()
    pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pc.paragraph_format.space_after = Pt(6)
    r = pc.add_run(caption)
    format_run(r, size_pt=9.5, italic=True, color_rgb=COLOR_MUTED)


def build_cover(doc):
    section = doc.sections[0]
    section.different_first_page_header_footer = True

    p_top = doc.add_paragraph()
    p_top.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_top.paragraph_format.space_before = Pt(10)
    p_top.paragraph_format.space_after = Pt(4)
    r1 = p_top.add_run("ĐẠI HỌC QUỐC GIA THÀNH PHỐ HỒ CHÍ MINH\n")
    format_run(r1, size_pt=12, bold=True, color_rgb=COLOR_CHARCOAL)
    r2 = p_top.add_run("TRUNG TÂM GIÁO DỤC QUỐC PHÒNG VÀ AN NINH")
    format_run(r2, size_pt=14, bold=True, color_rgb=COLOR_ARMY_GREEN)

    p_slogan = doc.add_paragraph()
    p_slogan.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_slogan.paragraph_format.space_after = Pt(20)
    rs = p_slogan.add_run("“Đoàn kết - Kỷ cương - Chất lượng - Tiên phong”")
    format_run(rs, size_pt=11, italic=True, bold=True, color_rgb=COLOR_GOLD)

    if LOGO_PATH.exists():
        p_logo = doc.add_paragraph()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_logo.paragraph_format.space_after = Pt(20)
        p_logo.add_run().add_picture(str(LOGO_PATH), width=Inches(1.55))

    tbl_title = doc.add_table(rows=1, cols=1)
    tbl_title.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_title.autofit = False
    tbl_title.columns[0].width = Inches(6.4)
    c = tbl_title.cell(0, 0)
    set_cell_shading(c, HEX_ARMY_GREEN)
    set_cell_margins(c, top=220, bottom=220, left=220, right=220)
    pt = c.paragraphs[0]
    pt.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pt.paragraph_format.space_after = Pt(6)
    rt1 = pt.add_run("TÀI LIỆU KỸ THUẬT VÀ HƯỚNG DẪN SỬ DỤNG\nPHẦN MỀM DI ĐỘNG ANDROID (.APK)\n")
    format_run(rt1, size_pt=17, bold=True, color_rgb=COLOR_WHITE)
    rt2 = pt.add_run("HỆ THỐNG THÔNG BÁO & PHÁT THANH NỀ NẾP TỰ ĐỘNG GDQPAN")
    format_run(rt2, size_pt=12.5, bold=True, color_rgb=RGBColor(255, 225, 102))

    p_gap = doc.add_paragraph()
    p_gap.paragraph_format.space_after = Pt(18)

    add_data_table(
        doc,
        ["Thuộc tính phát hành", "Giá trị chi tiết"],
        [
            ["Tên gói cài đặt (.APK)", "GDQPAN-1.4.17-K471-Updated-R7.apk"],
            ["Mã định danh ứng dụng (Package ID)", "vn.gdqpan.app.mobile"],
            ["Phiên bản phần mềm (Version)", "1.4.17 (versionCode: 27)"],
            ["Nền tảng hỗ trợ", "Android 7.0 (API 24) đến Android 16 (API 36)"],
            ["Kiến trúc phần mềm", "Capacitor 8 + WebView + Native Android Services (Java)"],
            ["Chứng chỉ ký số (SHA-256)", "48c5c7c1c34172778c0026293f99c181897269ced8cb469b5d53817cfe442452 (V1 + V2)"],
            ["Chế độ vận hành", "Tự động ngoại tuyến (Offline-first) + Đồng bộ máy chủ"],
            ["Đối tượng sử dụng", "Quản trị viên kỹ thuật, Cán bộ trực ban, Chỉ huy đơn vị"],
        ],
        [2.5, 4.0],
    )

    p_note = doc.add_paragraph()
    p_note.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_note.paragraph_format.space_before = Pt(14)
    rn = p_note.add_run("Tài liệu cập nhật đồng bộ theo bản build R7 — Tháng 11/2026")
    format_run(rn, size_pt=10.5, italic=True, color_rgb=COLOR_MUTED)

    doc.add_page_break()


def configure_headers_footers(doc):
    section = doc.sections[0]
    section.top_margin = Inches(0.85)
    section.bottom_margin = Inches(0.8)
    section.left_margin = Inches(0.95)
    section.right_margin = Inches(0.95)

    hdr = section.header.paragraphs[0]
    hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    rh = hdr.add_run("GDQPAN — Tài liệu Kỹ thuật & Hướng dẫn sử dụng APK (v1.4.17-R7)")
    format_run(rh, size_pt=9, italic=True, color_rgb=COLOR_MUTED)

    ftr = section.footer.paragraphs[0]
    ftr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rf = ftr.add_run("Trung tâm Giáo dục Quốc phòng và An ninh — ĐHQG-HCM   |   ")
    format_run(rf, size_pt=9, color_rgb=COLOR_MUTED)
    add_page_number_field(ftr)


def build_document():
    doc = docx.Document()
    configure_headers_footers(doc)
    build_cover(doc)

    # ==================== PHẦN I ====================
    add_part_banner(doc, "PHẦN I", "TỔNG QUAN HỆ THỐNG & THÔNG SỐ BẢN PHÁT HÀNH APK R7")

    add_h1(doc, "1. Mục đích và phạm vi ứng dụng")
    add_p(
        doc,
        "Phần mềm di động Android GDQPAN là hệ thống điều khiển phát thanh, hiệu lệnh quân sự, báo thức sinh hoạt nề nếp tự động, phát nhạc truyền thống và tiếp sóng thời sự phục vụ công tác chỉ huy, điều hành trực ban tại Trung tâm Giáo dục Quốc phòng và An ninh — ĐHQG-HCM.",
    )
    add_p(
        doc,
        "Ứng dụng được đóng gói sẵn toàn bộ tài nguyên âm thanh hiệu lệnh, nhạc truyền thống và kho nhạc nền (323 tệp âm thanh tích hợp trong APK) để đảm bảo vận hành ổn định ngay cả khi thiết bị mất kết nối mạng Internet sau khi đã đăng nhập đồng bộ.",
    )

    add_h1(doc, "2. Các cải tiến trọng tâm trên phiên bản Updated-R7")
    add_bullet(doc, "Toàn bộ câu khẩu hiệu “Đoàn kết - Kỷ cương - Chất lượng - Tiên phong” trên banner đầu trang được căn chỉnh hiển thị trọn vẹn trên một dòng duy nhất ở mọi kích thước màn hình điện thoại (từ 320px trở lên), khắc phục lỗi rớt chữ “Tiên phong”.", "Chuẩn hóa hiển thị banner: ")
    add_bullet(doc, "Cả báo thức chạy nền (AlarmPlaybackService) lẫn trình phát trên ứng dụng (Tự thu âm, Ghép âm thanh, Lịch phát, Báo động khẩn) đều phát đúng 1 lần theo trọn độ dài tệp âm thanh rồi tự động dừng hoàn toàn, không lặp chuông vô hạn.", "Phát hết nhạc tự động ngắt: ")
    add_bullet(doc, "Loại bỏ hoàn toàn tab Đọc văn bản AI, nhập liệu văn bản đọc thêm ở Lịch phát và cấu hình giọng đọc AI ở phần Cài đặt / Tiện ích; tập trung hoàn toàn vào phát âm thanh hiệu lệnh chuẩn, bản tự thu âm và bản ghép âm thanh.", "Bỏ hoàn toàn giọng đọc AI: ")
    add_bullet(doc, "Bổ sung chức năng lưu trữ cả bản “Tự thu âm” và bản “Ghép âm thanh” vào kho cục bộ; hỗ trợ gán trực tiếp hoặc ghép thêm sau âm hiệu mặc định vào từng lịch phát mà không ghi đè hay làm hỏng âm thanh gốc.", "Nâng cấp Phòng thu & Lịch phát: ")
    add_bullet(doc, "Đưa mục “Lưu trữ Âm thanh Thu âm & Bản ghép” vào trong Cài đặt Hệ thống (loại bỏ khỏi form Lịch phát), hỗ trợ lọc loại bản ghi, nghe thử có thanh tiến trình, đổi tên trực tiếp, tải tệp .WAV về máy và xóa an toàn.", "Quản lý lưu trữ tại Cài đặt: ")
    add_bullet(doc, "Khắc phục lỗi nút “💾 CẬP NHẬT” không thay đổi trạng thái khi chỉnh sửa lịch phát ở R6; các thao tác cập nhật giờ, ngày phát, tên lệnh và âm thanh riêng hoạt động chính xác và tự đóng hộp thoại sau khi lưu.", "Hoàn thiện cập nhật lịch phát: ")

    add_h1(doc, "3. Thông số kỹ thuật gói cài đặt APK R7")
    add_data_table(
        doc,
        ["Hạng mục", "Thông số xác thực trên tệp APK R7"],
        [
            ["Tên tệp phát hành", "GDQPAN-1.4.17-K471-Updated-R7.apk"],
            ["Dung lượng tệp", "863.775.936 bytes (~823,8 MiB)"],
            ["SHA-256 tệp APK", "79240d8b1f0e36586fda4579587a7149379a514f184a27105e0ea5ca099c122b"],
            ["Application ID", "vn.gdqpan.app.mobile"],
            ["Version Name / Version Code", "1.4.17 / 27 (nâng cấp đè trực tiếp được từ R5 code 25 và R6 code 26)"],
            ["Min SDK / Target SDK", "API 24 (Android 7.0) / API 36 (Android 16)"],
            ["Sơ đồ chữ ký số", "APK Signature Scheme v1 (JAR) & v2 — ZipAlign 4-byte đạt chuẩn"],
            ["Tài nguyên âm thanh tích hợp", "323 tệp trong assets/public/Sound/ (hiệu lệnh, quốc ca, nhạc truyền thống & kho nhạc)"],
        ],
        [2.3, 4.2],
    )

    doc.add_page_break()

    # ==================== PHẦN II ====================
    add_part_banner(doc, "PHẦN II", "KIẾN TRÚC KỸ THUẬT & CƠ CHẾ HOẠT ĐỘNG NATIVE ANDROID")

    add_h1(doc, "1. Kiến trúc tổng thể (Capacitor Hybrid + Native Alarm Service)")
    add_p(
        doc,
        "Ứng dụng sử dụng mô hình hai tầng chặt chẽ: tầng Giao diện & Xử lý âm thanh WebAudio chạy trong Android WebView (Capacitor 8), kết hợp tầng Dịch vụ Native Android (Java) để đảm bảo báo thức luôn kích hoạt đúng từng giây ngay cả khi màn hình tắt, khóa máy hoặc ứng dụng bị đóng khỏi bộ nhớ gần đây.",
    )

    add_data_table(
        doc,
        ["Thành phần / Tệp nguồn", "Vai trò kỹ thuật"],
        [
            ["MainActivity.java", "Khởi tạo Capacitor Bridge, đăng ký các plugin nội bộ (GdqAlarm, GdqAccount, GdqSpeech) và kích hoạt RuntimePolicy."],
            ["AlarmStore.java", "Lưu trữ lịch phát và cài đặt vào SharedPreferences ('gdqpan-native-alarms'); tính toán lịch kế tiếp, đặt lịch bằng AlarmManager.setAlarmClock(), hỗ trợ báo lại 5 phút (snooze) và ghi log nền."],
            ["AlarmReceiver.java", "BroadcastReceiver nhận sự kiện vn.gdqpan.ALARM và các sự kiện hệ thống (BOOT_COMPLETED, TIME_SET, TIMEZONE_CHANGED, MY_PACKAGE_REPLACED) để nạp lại toàn bộ báo thức sau khi khởi động lại máy."],
            ["AlarmPlaybackService.java", "Foreground Service (mediaPlayback) giữ Partial WakeLock và AudioFocus (USAGE_ALARM); phát âm thanh báo thức đúng 1 lần theo độ dài tệp (nativeFile hoặc âm chuẩn trong assets/public/Sound/), phát xong tự động gọi finishCurrent() -> stopSelf() để kết thúc."],
            ["AlarmActivity.java", "Màn hình báo thức toàn màn hình hiển thị trên màn hình khóa (showWhenLocked, turnScreenOn), hiển thị đồng hồ, tên hiệu lệnh, nút DỪNG BÁO THỨC và nút BÁO LẠI (5 PHÚT). Tự đóng khi service dừng."],
            ["GdqAlarmPlugin.java", "Cầu nối JS-Native: đồng bộ lịch (sync), lưu tệp âm thanh lịch vào filesDir/schedule-audio (saveAudio), xuất tệp tải xuống vào thư mục Downloads qua MediaStore (saveDownload), kiểm tra/xin quyền Exact Alarm, Notifications, FullScreenIntent."],
            ["GdqAccountPlugin.java & account.js", "Quản lý phiên đăng nhập an toàn (lưu token phía native), đồng bộ dữ liệu dùng chung từ máy chủ (/api/shared), bảo toàn âm thanh thu/ghép đã gán cục bộ qua các lần làm mới nền."],
            ["RuntimePolicy.java", "Kiểm soát chính sách chạy nền ('Cho phép chạy nền') và trạng thái xác thực tài khoản; khi người dùng tắt chạy nền hoặc đăng xuất sẽ hủy lịch native và đóng luồng phát."],
            ["VtvActivity.java", "Activity riêng phát luồng truyền hình Thời sự VTV / video YouTube với nút quay lại GDQPAN; tự động tạm dừng khi có báo thức ưu tiên và khôi phục sau khi báo thức kết thúc."],
        ],
        [2.0, 4.5],
    )

    add_h1(doc, "2. Luồng xử lý báo thức nền & phát hết nhạc tự dừng")
    add_bullet(doc, "Khi người dùng (Admin) thêm, sửa, bật/tắt hoặc đồng bộ lịch, mobile-ui.js gọi hàm syncAlarms() xuất tệp âm thanh riêng (nếu có) sang bộ nhớ nội bộ Android thông qua GdqAlarm.saveAudio() và cập nhật AlarmStore.replace().", "1. Đồng bộ lịch sang Native: ")
    add_bullet(doc, "AlarmStore đặt từng lịch bằng AlarmManager.setAlarmClock(), cho phép đánh thức thiết bị khỏi chế độ tiết kiệm pin (Doze Mode) đúng thời điểm.", "2. Lập lịch chính xác: ")
    add_bullet(doc, "Đến giờ hẹn, AlarmReceiver kiểm tra lịch còn bật, kiểm tra khung giờ hợp lệ (với giờ tạm chỉ phát nếu nằm trong khoảng hợp lệ trước hạn dọn lịch 16:30), sau đó khởi chạy AlarmPlaybackService dưới dạng Foreground Service và mở AlarmActivity trên màn hình khóa.", "3. Kích hoạt báo thức: ")
    add_bullet(doc, "AlarmPlaybackService xin quyền phát AudioAttributes.USAGE_ALARM, tạm dừng VTV nếu đang mở, phát tệp âm thanh đã cấu hình đúng 1 lần (không loop, không đọc TTS). Ngay khi MediaPlayer kích hoạt onCompletionListener, service gọi finishCurrent() -> playNext() -> stopSelf(), giải phóng AudioFocus & WakeLock và tự đóng AlarmActivity.", "4. Phát 1 lần và tự ngắt: ")

    add_h1(doc, "3. Cấu trúc lưu trữ dữ liệu cục bộ trên thiết bị")
    add_data_table(
        doc,
        ["Kho lưu trữ", "Phạm vi dữ liệu lưu trữ"],
        [
            ["IndexedDB: GDQPAN_Audio_DB (v2)", "Lưu custom_audio (âm thanh tùy biến theo tên hiệu lệnh), schedule_audio (âm thanh riêng gán theo scheduleId) và songs (bài hát người dùng tải thêm)."],
            ["IndexedDB: GDQPAN_Saved_Recordings (v1)", "Lưu kho bản ghi Phòng thu với đầy đủ metadata: id, name, kind ('recorded' | 'merged'), blob (WAV), size, duration, createdAt."],
            ["localStorage", "Lưu gdqpan_schedules_k471_v1 (10 lịch cố định + lịch thêm), gdqpan_k471_temporary_schedules, gdqpan_settings_v2, gdqpan_session, gdqpan_activity_logs_v2."],
            ["Native filesDir/schedule-audio/", "Bản sao nhị phân âm thanh riêng của từng lịch (đặt tên theo UUID từ scheduleId) để AlarmPlaybackService phát được ngay cả khi WebView đã tắt."],
        ],
        [2.4, 4.1],
    )

    add_h1(doc, "4. Danh sách quyền hệ thống trong AndroidManifest.xml")
    add_data_table(
        doc,
        ["Quyền Android", "Mục đích kỹ thuật"],
        [
            ["SCHEDULE_EXACT_ALARM", "Đặt báo thức chính xác đến từng phút qua AlarmManager.setAlarmClock()."],
            ["USE_FULL_SCREEN_INTENT", "Hiển thị màn hình báo thức AlarmActivity khi điện thoại đang khóa màn hình."],
            ["POST_NOTIFICATIONS", "Hiển thị thông báo trạng thái Foreground Service khi báo thức đang reo (Android 13+)."],
            ["FOREGROUND_SERVICE / MEDIA_PLAYBACK", "Duy trì tiến trình phát âm thanh báo thức ổn định khi ứng dụng ở dưới nền."],
            ["WAKE_LOCK", "Giữ CPU thức trong thời gian phát âm thanh (tối đa giới hạn an toàn 15 phút)."],
            ["RECORD_AUDIO / MODIFY_AUDIO_SETTINGS", "Thu âm giọng nói từ micro trong Phòng thu."],
            ["RECEIVE_BOOT_COMPLETED", "Tự động nạp lại các lịch báo thức sau khi điện thoại khởi động lại."],
            ["INTERNET", "Đăng nhập tài khoản, đồng bộ dữ liệu máy chủ, phát thời sự VTV và nhạc từ liên kết trực tuyến."],
        ],
        [2.6, 3.9],
    )

    doc.add_page_break()

    # ==================== PHẦN III ====================
    add_part_banner(doc, "PHẦN III", "CÀI ĐẶT APK & THIẾT LẬP QUYỀN VẬN HÀNH TRÊN ANDROID")

    add_h1(doc, "1. Cài đặt hoặc nâng cấp phần mềm")
    add_step(doc, 1, "Chép tệp cài đặt", "Sao chép tệp GDQPAN-1.4.17-K471-Updated-R7.apk vào điện thoại Android (qua USB, Zalo, Google Drive hoặc liên kết nội bộ).")
    add_step(doc, 2, "Mở tệp APK", "Chạm vào tệp APK trong ứng dụng Quản lý tệp. Nếu hệ thống hỏi quyền “Cài đặt ứng dụng không rõ nguồn gốc”, hãy bật cho phép cho trình quản lý tệp đó.")
    add_step(doc, 3, "Xác nhận cài đặt / Cập nhật", "Nếu máy đã cài bản R5 hoặc R6 trước đó, hệ thống sẽ tự động hiện nút “Cập nhật” và giữ nguyên dữ liệu đã đăng nhập (do bản R7 dùng chung chứng chỉ ký và versionCode 27 cao hơn).")

    add_h1(doc, "2. Đăng nhập và phân quyền sử dụng")
    add_p(doc, "Ngay khi mở ứng dụng lần đầu, màn hình Đăng nhập sẽ hiển thị. Tài khoản được chia thành hai vai trò:")
    add_bullet(doc, "Được toàn quyền thêm/sửa/xóa lịch phát, đổi âm thanh hiệu lệnh, sử dụng Phòng thu (thu âm, ghép âm thanh), quản lý kho lưu trữ và bấm “Công bố dữ liệu chung” lên máy chủ.", "Tài khoản Quản trị (Admin): ")
    add_bullet(doc, "Xem lịch phát, đồng bộ dữ liệu từ máy chủ và nhận thông báo báo thức tự động theo cấu hình Admin đã công bố; các thao tác chỉnh sửa lịch/thu âm sẽ bị khóa để tránh sai lệch dữ liệu đơn vị.", "Tài khoản Người dùng (User): ")

    add_h1(doc, "3. Cấp quyền bắt buộc để báo thức chạy nền ổn định")
    add_p(doc, "Sau khi đăng nhập, vào tab “☰ Tiện ích” ở thanh điều hướng dưới cùng để kiểm tra khung “Báo thức khi khóa màn hình”:")
    add_bullet(doc, "Bấm “Cấp quyền báo thức” -> Cho phép Thông báo (Notifications) và Báo thức & Nhắc nhở (Alarms & Reminders / Exact Alarm).", "Quyền Thông báo & Báo thức chính xác: ")
    add_bullet(doc, "Bấm “Cho phép màn hình báo thức” -> Bật cho phép hiển thị toàn màn hình (Full-screen intent) trên Android 14+.", "Quyền Màn hình báo thức: ")
    add_bullet(doc, "Đảm bảo ô “Tự động phát lịch” được tích chọn và trong Cài đặt -> Tài khoản & đồng bộ, ô “Cho phép chạy nền” đang được bật.", "Tự động phát & Chạy nền: ")

    add_callout(
        doc,
        "Khuyến nghị quan trọng cho điện thoại Android (Xiaomi, OPPO, Vivo, Samsung)",
        "Trên một số dòng máy có chế độ tiết kiệm pin nghiêm ngặt, hãy vào Cài đặt Android -> Ứng dụng -> GDQPAN -> Pin và chọn “Không hạn chế” (Unrestricted) để hệ điều hành không đóng tiến trình báo thức chạy nền qua đêm.",
        box_type="warn",
    )

    doc.add_page_break()

    # ==================== PHẦN IV ====================
    add_part_banner(doc, "PHẦN IV", "HƯỚNG DẪN SỬ DỤNG CHI TIẾT CÁC CHỨC NĂNG")

    add_h1(doc, "1. Trang chủ và Thanh điều khiển phát thanh")
    add_p(
        doc,
        "Màn hình Trang chủ hiển thị logo đơn vị, khẩu hiệu “Đoàn kết - Kỷ cương - Chất lượng - Tiên phong” gọn trên một dòng, đồng hồ LED thời gian thực, thanh trượt Âm lượng tổng, thẻ “Lịch phát tiếp theo” (đếm ngược số phút tới hiệu lệnh kế tiếp) và 4 thẻ truy cập nhanh.",
    )
    add_screenshot_pair(
        doc,
        "01-home.png", "Hình 1: Giao diện Trang chủ (banner 1 dòng, đồng hồ & điều hướng)",
        "02-daily.png", "Hình 2: Mục Hiệu lệnh (Nghi lễ, Báo động & 9 chế độ sinh hoạt)",
    )
    add_p(
        doc,
        "Thanh điều hướng dưới cùng gồm 5 tab cố định: Trang chủ, Hiệu lệnh, Nhạc, Lịch phát, Tiện ích. Khi có bất kỳ âm thanh nào đang phát, thanh điều khiển nổi sẽ xuất hiện ngay phía trên thanh điều hướng với nút Tạm dừng/Tiếp tục, nút Dừng (■) và thanh tua tiến trình.",
    )

    add_h1(doc, "2. Hiệu lệnh & Phát khẩn cấp")
    add_bullet(doc, "Mở tab “📢 Hiệu lệnh”, chạm trực tiếp vào nút tương ứng (Quốc ca không lời, Duyệt đội ngũ, Tập hợp, Báo thức, Ăn, Điểm danh, Ngủ...). Âm thanh phát 1 lần theo độ dài tệp rồi tự động tắt.", "Phát hiệu lệnh thủ công: ")
    add_bullet(doc, "Chạm vào biểu tượng bánh răng ⚙ nhỏ trên nút hiệu lệnh (hoặc vào Cài đặt) để thay đổi tệp MP3/WAV riêng cho nút đó hoặc khôi phục lại âm mặc định.", "Tùy biến âm thanh từng nút: ")
    add_bullet(doc, "Các nút mang tính chất báo động khẩn cấp đều có hộp thoại xác nhận trước khi phát để tránh chạm nhầm. Khi xác nhận, còi báo động phát hết tệp rồi tự động dừng.", "Báo động khẩn cấp: ")

    add_h1(doc, "3. Nhạc, Nhạc tùy chọn và Thời sự VTV")
    add_p(
        doc,
        "Trong mục “♫ Nhạc”, người dùng có thể chọn danh mục bài hát (Nhạc truyền thống quân đội, Nhạc quê hương, Nhạc theo tháng...), bấm phát bài hát kèm tùy chọn Hẹn giờ tự tắt hoặc phát trọn bài. Từ Trang chủ có thể mở nhanh “Nhạc tùy chọn” để dán đường dẫn MP3 trực tiếp hoặc link video YouTube.",
    )
    add_single_screenshot(doc, "03-music.png", "Hình 3: Thư viện Nhạc theo danh mục và danh sách bài hát", width_in=2.75)

    add_h1(doc, "4. Phòng thu (Tự thu âm & Ghép âm thanh)")
    add_p(
        doc,
        "Mở từ nút “🎙 Phòng thu” trên Trang chủ hoặc trong mục Tiện ích. Giao diện Phòng thu đã lược bỏ hoàn toàn phần giọng đọc AI, chỉ giữ hai công cụ chuyên biệt là Tự Thu Âm và Ghép Âm Thanh.",
    )
    add_screenshot_pair(
        doc,
        "04-studio-record.png", "Hình 4: Tab Tự Thu Âm (thu micro & lưu vào kho)",
        "05-studio-merge.png", "Hình 5: Tab Ghép Âm Thanh (ghép nhiều đoạn & xuất/lưu)",
    )

    add_h2(doc, "4.1. Tab Tự Thu Âm")
    add_step(doc, 1, "Chuẩn bị", "Nếu muốn vừa nói vừa phát nhạc nền, tích chọn “🎵 Vừa nói vừa phát âm thanh nền”, chọn nguồn nhạc và đeo tai nghe để tránh tiếng vọng từ loa ngoài vào micro.")
    add_step(doc, 2, "Thu âm", "Bấm “🎙 BẮT ĐẦU THU ÂM” (cấp quyền Micro nếu được hỏi). Đồng hồ và thước đo âm lượng hiển thị trực tiếp. Bấm “⏹ DỪNG THU ÂM” khi kết thúc.")
    add_step(doc, 3, "Nghe lại & Lưu kho", "Bấm “▶ PHÁT BẢN THU” để nghe kiểm tra (phát đúng 1 lần theo độ dài bản thu rồi tự ngắt). Bấm “💾 LƯU BẢN THU”, đặt tên gợi nhớ để lưu vào Kho lưu trữ (quản lý trong Cài đặt) và dùng cho Lịch phát.")

    add_h2(doc, "4.2. Tab Ghép Âm Thanh")
    add_step(doc, 1, "Chọn đoạn mở đầu (Bước 1)", "Chọn chuông hiệu báo giờ, âm hiệu lệnh chuẩn (báo thức, tập hợp, quốc ca...) hoặc tải tệp mở đầu từ máy.")
    add_step(doc, 2, "Thêm nội dung vào hàng đợi (Bước 2)", "Chọn “📁 Tải file âm thanh từ máy” hoặc “🎙 Bản tự thu âm”, sau đó bấm “+ Thêm đoạn vào hàng đợi”. Có thể sắp xếp thứ tự lên/xuống hoặc xóa từng đoạn.")
    add_step(doc, 3, "Chèn nhạc nền & Xuất/Lưu (Bước 3)", "Tùy chọn bật nhạc nền và chỉnh tỷ lệ âm lượng giữa Nội dung chính với Âm thanh nền. Bấm “▶ PHÁT BẢN GHÉP” để nghe thử 1 lần, bấm “💾 LƯU BẢN GHÉP” để lưu vào kho sử dụng cho Lịch phát, hoặc bấm “⬇ XUẤT .WAV” để lưu tệp về thư mục Downloads của điện thoại.")

    doc.add_page_break()

    add_h1(doc, "5. Lịch phát tự động và gán âm thanh thu/ghép")
    add_p(
        doc,
        "Tab “📅 Lịch phát” hiển thị toàn bộ 10 khung giờ cố định trong ngày cùng các giờ tạm do trực ban bổ sung. Mỗi dòng hiển thị giờ phát, tên hiệu lệnh, nhãn tệp âm thanh riêng (nếu có) và công tắc Bật/Tắt nhanh.",
    )
    add_screenshot_pair(
        doc,
        "06-schedule-list.png", "Hình 6: Danh sách Lịch phát tự động & nút Thêm giờ tạm",
        "07-schedule-edit.png", "Hình 7: Hộp thoại Sửa lịch phát & gán âm thanh từ kho",
    )

    add_h2(doc, "5.1. Thêm giờ tạm và chỉnh sửa lịch phát")
    add_bullet(doc, "Bấm “+ Thêm giờ tạm”, chọn giờ phát (trước mốc dọn lịch 16:30 kế tiếp), chọn Nội dung phát và bấm “Lưu thay đổi”. Giờ tạm phát đúng 1 lần và tự động xóa lúc 16:30 kế tiếp.", "Thêm giờ tạm: ")
    add_bullet(doc, "Chạm trực tiếp vào dòng lịch muốn sửa -> hộp thoại “Sửa lịch phát” mở ra. Chỉnh lại Giờ phát, Nội dung phát, Ngày phát (đối với lịch cố định) hoặc Âm thanh riêng, sau đó bấm “💾 CẬP NHẬT”. Hệ thống sẽ lưu thay đổi, đồng bộ sang báo thức native Android và tự động đóng hộp thoại.", "Chỉnh sửa & Cập nhật lịch: ")

    add_h2(doc, "5.2. Gán “Tự thu âm” hoặc “Ghép âm thanh” vào Lịch phát")
    add_p(doc, "Trong hộp thoại Thêm/Sửa lịch phát, mở mục “▼ Âm thanh riêng (tùy chọn)”:")
    add_bullet(doc, "Mở danh sách “Chọn từ kho Tự thu âm / Ghép âm thanh” (được chia sẵn hai nhóm rõ ràng: 🎙 Tự thu âm và 🔗 Ghép âm thanh).", "Cách 1 — Dùng bản lưu trong kho: ")
    add_bullet(doc, "Mặc định hệ thống sẽ phát nguyên bản ghi đã chọn. Nếu muốn phát âm hiệu lệnh chuẩn (kèn/chuông mặc định của hiệu lệnh đó) trước rồi mới phát tiếp bản thu, tích chọn “Ghép thêm sau âm hiệu mặc định của hiệu lệnh”. Hệ thống luôn lấy âm thanh gốc sạch của hiệu lệnh, không bao giờ ghép chồng lên bản cũ khi sửa lại lịch.", "Tùy chọn ghép sau âm hiệu: ")
    add_bullet(doc, "Chạm “📁 Chọn tệp từ máy...” để chọn tệp MP3/WAV/M4A bất kỳ trong bộ nhớ điện thoại.", "Cách 2 — Chọn tệp từ điện thoại: ")
    add_bullet(doc, "Nếu muốn lịch quay lại dùng âm thanh mặc định của hiệu lệnh, chỉ cần bấm “✕ Hủy tệp riêng” rồi bấm “💾 CẬP NHẬT”. Âm thanh gốc mặc định của hệ thống luôn được bảo toàn.", "Khôi phục về âm mặc định: ")

    add_callout(
        doc,
        "Lưu ý với mục “Thông báo khác”",
        "Vì phần mềm đã bỏ hoàn toàn giọng đọc AI, khi chọn Nội dung phát là “Thông báo khác”, bạn bắt buộc phải chọn kèm một tệp âm thanh từ máy hoặc một bản Tự thu âm / Ghép âm thanh thì mới có thể lưu lịch.",
        box_type="info",
    )

    add_h1(doc, "6. Tiện ích, Cài đặt Hệ thống & Quản lý Lưu trữ Âm thanh")
    add_p(
        doc,
        "Tab “☰ Tiện ích” tập trung các chức năng quản trị: kiểm tra quyền báo thức khóa màn hình, nút bật/tắt Tự động phát lịch, mở Thời sự VTV / Phòng thu, và thanh công cụ hệ thống (⚙ Cài đặt Hệ thống, ▤ Nhật ký hoạt động, 🔔 Phát khẩn cấp, nút Dừng toàn bộ).",
    )
    add_screenshot_pair(
        doc,
        "08-more.png", "Hình 8: Mục Tiện ích & các nút mở Cài đặt, Nhật ký, Khẩn cấp",
        "09-settings-storage.png", "Hình 9: Giao diện Quản lý Lưu trữ Âm thanh Thu âm trong Cài đặt",
    )

    add_h2(doc, "6.1. Quản lý lưu trữ các âm thanh thu âm (trong Cài đặt Hệ thống)")
    add_p(
        doc,
        "Khi bấm “⚙ CÀI ĐẶT HỆ THỐNG”, khối “🗄 Lưu trữ Âm thanh Thu âm & Bản ghép” nằm ngay phía trên để dễ truy cập:",
    )
    add_bullet(doc, "Hiển thị tổng số bản ghi và tổng dung lượng bộ nhớ đang dùng; có 3 nút lọc nhanh: Tất cả, 🎙 Tự thu âm, 🔗 Ghép âm thanh.", "Thống kê & Lọc phân loại: ")
    add_bullet(doc, "Mỗi bản ghi là một thẻ riêng hiển thị nhãn phân loại màu sắc, thời lượng (phút:giây), dung lượng, ngày giờ tạo và 4 thao tác đầy đủ:", "Thao tác trên từng bản ghi: ")
    add_bullet(doc, "Phát kiểm tra ngay trên thẻ kèm thanh tiến trình và bộ đếm thời gian thực (tự dừng khi hết bài hoặc bấm ⏹ Dừng).", "▶ Nghe thử: ")
    add_bullet(doc, "Chỉnh sửa tên bản ghi trực tiếp ngay trên thẻ với nút Lưu / Hủy thuận tiện trên cảm ứng.", "✏️ Đổi tên: ")
    add_bullet(doc, "Xuất tệp .WAV trực tiếp vào thư mục Downloads của điện thoại.", "⬇ Tải về: ")
    add_bullet(doc, "Xóa bản ghi khỏi kho lưu trữ (có hộp thoại xác nhận; các lịch phát đã gán bản thu trước đó vẫn giữ bản sao âm thanh riêng để không bị gián đoạn phát).", "🗑 Xóa: ")

    add_h2(doc, "6.2. Các cài đặt khác trong Cài đặt Hệ thống")
    add_bullet(doc, "Đồng bộ dữ liệu máy chủ, Công bố dữ liệu chung (Admin) và bật/tắt “Cho phép chạy nền”.", "Tài khoản & Đồng bộ: ")
    add_bullet(doc, "Đổi tệp âm thanh mặc định cho từng nút hiệu lệnh hoặc khôi phục lại âm gốc trong Sound/.", "Tùy biến Âm thanh Hiệu lệnh: ")
    add_bullet(doc, "Khôi phục lại các nút hiệu lệnh mặc định nếu đã lỡ ẩn khỏi giao diện.", "Quản lý Nút đã ẩn: ")
    add_bullet(doc, "Xuất toàn bộ lịch phát và cài đặt ra tệp .JSON để dự phòng hoặc nhập sang thiết bị khác.", "Sao lưu & Khôi phục (.JSON): ")

    doc.add_page_break()

    # ==================== PHẦN V ====================
    add_part_banner(doc, "PHẦN V", "XỬ LÝ SỰ CỐ THƯỜNG GẶP & BẢO TRÌ VẬN HÀNH")

    add_data_table(
        doc,
        ["Tình huống / Lỗi gặp phải", "Nguyên nhân phổ biến", "Cách khắc phục chuẩn"],
        [
            [
                "Đến giờ nhưng điện thoại không reo khi khóa màn hình",
                "Thiếu quyền Báo thức chính xác, quyền Toàn màn hình hoặc bị chế độ tiết kiệm pin chặn chạy nền.",
                "Vào Tiện ích -> bấm “Cấp quyền báo thức” & “Cho phép màn hình báo thức”; bật “Tự động phát lịch”; tắt tối ưu hóa pin cho ứng dụng GDQPAN.",
            ],
            [
                "Không thấy nút thêm/sửa lịch hoặc bị báo “Chỉ admin được chỉnh”",
                "Đang đăng nhập bằng tài khoản Người dùng thường (User) hoặc chưa đăng nhập.",
                "Đăng xuất và đăng nhập lại bằng tài khoản Admin do đơn vị cấp, sau đó đồng bộ dữ liệu.",
            ],
            [
                "Không lưu được lịch “Thông báo khác”",
                "Mục này không có âm thanh mặc định và hệ thống đã bỏ giọng đọc AI.",
                "Mở “Âm thanh riêng (tùy chọn)” bên dưới để chọn bản Tự thu âm, Bản ghép âm thanh hoặc tệp MP3/WAV từ máy.",
            ],
            [
                "Thu âm bị lẫn tiếng nhạc nền vang vọng",
                "Thu âm trực tiếp bằng loa ngoài khi bật tính năng “Vừa nói vừa phát âm thanh nền”.",
                "Đeo tai nghe có dây/micro khi thu âm kèm nhạc nền để micro chỉ thu giọng nói.",
            ],
            [
                "Muốn kiểm tra xem lịch báo thức có chạy lúc trực ban không",
                "Cần đối chiếu thời điểm hệ thống kích hoạt báo thức nền.",
                "Vào Tiện ích -> mở “▤ NHẬT KÝ HOẠT ĐỘNG” để xem chi tiết thời gian kích hoạt và kết quả phát từng hiệu lệnh.",
            ],
        ],
        [1.9, 2.0, 2.6],
    )

    add_callout(
        doc,
        "Ghi chú bảo trì kỹ thuật (dành cho bộ phận IT / Phát triển)",
        "Mã nguồn web mobile nằm tại thư mục mobile/www/ (bộ script áp dụng bản vá: mobile/apply-1.4.17-update.cjs và mobile/patch-account-recordings.cjs); mã native Android nằm tại mobile/android/app/src/main/java/vn/gdqpan/app/. Khi build lại APK bằng Gradle, cần đảm bảo giữ nguyên chứng chỉ ký debug.keystore và đầy đủ 172 tệp nhạc trong assets/public/Sound/bundled-music/ để không mất kho nhạc ngoại tuyến và đảm bảo cài đè được trên các thiết bị đang dùng bản R5/R6.",
        box_type="tip",
    )

    doc.save(str(OUTPUT_DOCX))
    print("Generated DOCX successfully:", OUTPUT_DOCX)
    print("Size (bytes):", OUTPUT_DOCX.stat().st_size)


if __name__ == "__main__":
    build_document()
