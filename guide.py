import docx
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

# --- دوال ضبط اتجاه العربي والإنجليزي على مستوى الفقرة والحرف ---
def set_rtl_paragraph(p, align=WD_ALIGN_PARAGRAPH.RIGHT):
    p.alignment = align
    pPr = p._p.get_or_add_pPr()
    bidi = OxmlElement('w:bidi')
    pPr.append(bidi)

def format_run_bidi(run, is_english=False, is_code=False, bold=False, size=12, color=None):
    rPr = run._r.get_or_add_rPr()
    run.bold = bold
    run.font.size = Pt(size)
    if color:
        run.font.color.rgb = color

    if is_code:
        run.font.name = 'Consolas'
        rPr.rFonts.set(qn('w:ascii'), 'Consolas')
        rPr.rFonts.set(qn('w:hAnsi'), 'Consolas')
        rPr.rFonts.set(qn('w:cs'), 'Consolas')
        if not color:
            run.font.color.rgb = RGBColor(0x99, 0x1B, 0x1B)
    elif is_english:
        run.font.name = 'Segoe UI'
        rPr.rFonts.set(qn('w:ascii'), 'Segoe UI')
        rPr.rFonts.set(qn('w:hAnsi'), 'Segoe UI')
        rPr.rFonts.set(qn('w:cs'), 'Segoe UI')
        if not color:
            run.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)
    else:
        run.font.name = 'Arial'
        rPr.rFonts.set(qn('w:ascii'), 'Arial')
        rPr.rFonts.set(qn('w:hAnsi'), 'Arial')
        rPr.rFonts.set(qn('w:cs'), 'Arial')
        rtl = OxmlElement('w:rtl')
        rPr.append(rtl)
        if not color:
            run.font.color.rgb = RGBColor(0x1F, 0x29, 0x37)

def set_table_rtl(table):
    tblPr = table._tbl.tblPr
    bidiVisual = OxmlElement('w:bidiVisual')
    tblPr.append(bidiVisual)

def shade_cell(cell, color_hex):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)

def set_cell_margins(cell, top=110, bottom=110, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def populate_segments(p, segments):
    for text, kind in segments:
        if kind in ('en', 'code'):
            clean_text = f"\u200E{text}\u200E"
            r = p.add_run(clean_text)
            format_run_bidi(r, is_english=(kind == 'en'), is_code=(kind == 'code'), bold=(kind == 'en'), size=11.5)
        elif kind == 'bold_ar':
            r = p.add_run(text)
            format_run_bidi(r, bold=True, size=12)
        else:
            r = p.add_run(text)
            format_run_bidi(r, bold=False, size=12)

def add_p(doc, segments, space_after=6, indent=0):
    p = doc.add_paragraph()
    set_rtl_paragraph(p)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.35
    if indent:
        p.paragraph_format.right_indent = Inches(indent)
    populate_segments(p, segments)
    return p

def add_callout_box(doc, title_ar, title_en, body_segments, bg_hex="EFF6FF", border_hex="2563EB"):
    tbl = doc.add_table(rows=1, cols=1)
    set_table_rtl(tbl)
    cell = tbl.rows[0].cells[0]
    shade_cell(cell, bg_hex)
    set_cell_margins(cell, top=130, bottom=130, left=170, right=170)
    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'<w:right w:val="single" w:sz="24" w:space="0" w:color="{border_hex}"/>'
        f'<w:top w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f'<w:left w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f'</w:tcBorders>'
    )
    tcPr.append(borders)

    p = cell.paragraphs[0]
    set_rtl_paragraph(p)
    p.paragraph_format.space_after = Pt(4)
    r1 = p.add_run(title_ar + " ")
    format_run_bidi(r1, bold=True, size=12.5, color=RGBColor(0x0F, 0x3D, 0x68))
    if title_en:
        r2 = p.add_run(f"\u200E({title_en})\u200E")
        format_run_bidi(r2, is_english=True, bold=True, size=11.5, color=RGBColor(0x1D, 0x4E, 0xD8))

    p2 = cell.add_paragraph()
    set_rtl_paragraph(p2)
    p2.paragraph_format.space_after = Pt(0)
    p2.paragraph_format.line_spacing = 1.35
    populate_segments(p2, body_segments)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)

def add_chapter(doc, num_title, en_subtitle):
    p = doc.add_paragraph()
    set_rtl_paragraph(p)
    p.paragraph_format.space_before = Pt(16)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    pPr = p._p.get_or_add_pPr()
    pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="12" w:space="4" w:color="0F3D68"/></w:pBdr>')
    pPr.append(pBdr)

    r1 = p.add_run(num_title + "  ")
    format_run_bidi(r1, bold=True, size=15, color=RGBColor(0x0B, 0x25, 0x45))
    r2 = p.add_run(f"\u200E[{en_subtitle}]\u200E")
    format_run_bidi(r2, is_english=True, bold=True, size=12, color=RGBColor(0x25, 0x63, 0xEB))

def add_h2(doc, title_ar, title_en=""):
    p = doc.add_paragraph()
    set_rtl_paragraph(p)
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r1 = p.add_run(title_ar + " ")
    format_run_bidi(r1, bold=True, size=13, color=RGBColor(0x1D, 0x5B, 0x96))
    if title_en:
        r2 = p.add_run(f"\u200E({title_en})\u200E")
        format_run_bidi(r2, is_english=True, bold=True, size=11.5, color=RGBColor(0x25, 0x63, 0xEB))

def add_table(doc, headers, rows, en_cols=None, code_cols=None):
    en_cols = en_cols or []
    code_cols = code_cols or []
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.style = 'Table Grid'
    set_table_rtl(tbl)

    for idx, h in enumerate(headers):
        cell = tbl.rows[0].cells[idx]
        shade_cell(cell, "0F3D68")
        set_cell_margins(cell)
        p = cell.paragraphs[0]
        set_rtl_paragraph(p)
        r = p.add_run(h)
        format_run_bidi(r, bold=True, size=11.5, color=RGBColor(0xFF, 0xFF, 0xFF))

    for r_i, row in enumerate(rows, start=1):
        bg = "F8FAFC" if r_i % 2 == 1 else "FFFFFF"
        for c_i, val in enumerate(row):
            cell = tbl.rows[r_i].cells[c_i]
            shade_cell(cell, bg)
            set_cell_margins(cell)
            p = cell.paragraphs[0]
            p.paragraph_format.line_spacing = 1.25
            if c_i in code_cols:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                r = p.add_run(val)
                format_run_bidi(r, is_code=True, size=10)
            elif c_i in en_cols:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                r = p.add_run(val)
                format_run_bidi(r, is_english=True, bold=True, size=11)
            else:
                set_rtl_paragraph(p)
                r = p.add_run(val)
                format_run_bidi(r, size=11)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)

doc = docx.Document()
for s in doc.sections:
    s.top_margin = Inches(0.75)
    s.bottom_margin = Inches(0.75)
    s.left_margin = Inches(0.75)
    s.right_margin = Inches(0.75)

# --- صفحة الغلاف ---
cover = doc.add_table(rows=1, cols=1)
set_table_rtl(cover)
c0 = cover.rows[0].cells[0]
shade_cell(c0, "0B2545")
set_cell_margins(c0, top=220, bottom=220, left=200, right=200)

cp1 = c0.paragraphs[0]
set_rtl_paragraph(cp1, WD_ALIGN_PARAGRAPH.CENTER)
rc1 = cp1.add_run("المرجع التقني الشامل لمشروع PhishGuard AI")
format_run_bidi(rc1, bold=True, size=20, color=RGBColor(0xFF, 0xFF, 0xFF))

cp2 = c0.add_paragraph()
set_rtl_paragraph(cp2, WD_ALIGN_PARAGRAPH.CENTER)
rc2 = cp2.add_run("\u200EHybrid Threat Detection & Explainable Cybersecurity Triage Platform\u200E")
format_run_bidi(rc2, is_english=True, bold=True, size=13.5, color=RGBColor(0x93, 0xC5, 0xFD))

cp3 = c0.add_paragraph()
set_rtl_paragraph(cp3, WD_ALIGN_PARAGRAPH.CENTER)
rc3 = cp3.add_run("إعداد: مروان أحمد  |  مستودع المشروع: ")
format_run_bidi(rc3, size=11, color=RGBColor(0xE2, 0xE8, 0xF0))
rc4 = cp3.add_run("\u200Egithub.com/marwanbrawy-lang/PhishGuard-AI\u200E")
format_run_bidi(rc4, is_code=True, size=10.5, color=RGBColor(0xFD, 0xE0, 0x47))

# ==============================================================================
# الفصل الأول
# ==============================================================================
add_chapter(doc, "الفصل الأول: الرؤية الهندسية والمعمارية الهجينة", "Hybrid Architecture")
add_p(doc, [
    ("تعتمد أغلب أدوات فحص الروابط التقليدية على أحد أسلوبين، وكلاهما يعاني من ثغرة جوهرية في بيئات الأمن السيبراني الحديثة:", 'ar')
])
add_p(doc, [
    ("• أنظمة القوائم السوداء التقليدية ", 'bold_ar'), ("(Signature / Blacklist-Only)", 'en'),
    (": تعتمد على مطابقة الرابط مع قائمة مواقع خبيثة معروفة مسبقاً. مشكلتها أنها عمياء تماماً أمام الروابط المولّدة حديثاً ", 'ar'),
    ("(Zero-Day Phishing URLs)", 'en'),
    (" التي لم تُبلّغ بعد، حيث يُنشئ المهاجمون آلاف النطاقات يومياً وتستمر الحملة لساعات قليلة فقط.", 'ar')
], indent=0.15)
add_p(doc, [
    ("• الأنظمة السحابية المعتمدة على الذكاء الاصطناعي فقط ", 'bold_ar'), ("(Cloud-Only AI)", 'en'),
    (": ترسل الرابط أو محتوى الإيميل إلى خوادم خارجية، مما يسبب بطء الاستجابة، ويتطلب اتصالاً دائماً بالإنترنت، ويعرّض روابط الشركات ورسائلها الداخلية لخطر تسريب البيانات ", 'ar'),
    ("(Data Privacy Exposure)", 'en'), (".", 'ar')
], indent=0.15)

add_h2(doc, "الحل المعماري في PhishGuard AI", "Defense-in-Depth Pipeline")

add_callout_box(
    doc,
    "المرحلة الأولى — الاستخبارات الحية", "Layer 1: Live Threat Feed",
    [
        ("يتم تطبيع الرابط ", 'ar'), ("URL Normalization", 'code'),
        (" وفحصه فوراً في الذاكرة باستخدام بنية بيانات ", 'ar'), ("Python Set", 'code'),
        (" بزمن بحث ثابت ", 'ar'), ("O(1)", 'code'),
        (" ضد خلاصة ", 'ar'), ("OpenPhish", 'en'),
        (" المخبأة محلياً في ملف ", 'ar'), ("live_blacklist.txt", 'code'),
        (". إذا تطابق الرابط، يصدر حكم فوري بالخطورة القصوى دون إهدار وقت المعالجة.", 'ar')
    ]
)

add_callout_box(
    doc,
    "المرحلة الثانية — القواعد الأمنية الحتمية", "Layer 2: Deterministic Security Rules",
    [
        ("تُطبّق قواعد أمنية صارمة قبل الذكاء الاصطناعي لكشف الحيل التركيبية التي تخدع العين البشرية مثل هجوم التماثل البصري ", 'ar'),
        ("IDN Homograph (xn--)", 'code'), (" وخدعة رمز ", 'ar'), ("@", 'code'),
        (" وانتحال أسماء العلامات التجارية في النطاقات الفرعية ", 'ar'), ("Subdomain Brand Spoofing", 'en'), (".", 'ar')
    ],
    bg_hex="FEF2F2", border_hex="DC2626"
)

add_callout_box(
    doc,
    "المرحلة الثالثة — محرك تعلم الآلة التفسيري", "Layer 3: Static ML Engine",
    [
        ("إذا تجاوز الرابط المرحلتين السابقتين، يقوم المحرك باستخراج ", 'ar'), ("22", 'code'),
        (" خاصية رقمية وتمريرها إلى موديل ", 'ar'), ("Random Forest Classifier", 'en'),
        (" لحساب احتمالية التصيد وتقديم تفسير واضح للأسباب ", 'ar'), ("Explainable AI Indicators", 'en'),
        (" للكشف عن الروابط الاحتيالية الجديدة ", 'ar'), ("Zero-Day URLs", 'en'), (".", 'ar')
    ],
    bg_hex="F0FDF4", border_hex="16A34A"
)

# ==============================================================================
# الفصل الثاني
# ==============================================================================
add_chapter(doc, "الفصل الثاني: هندسة الخوارزمية ومقاييس الأداء", "Model & Evaluation Metrics")
add_p(doc, [
    ("تم بناء الموديل في ملف ", 'ar'), ("train_model.py", 'code'),
    (" باستخدام خوارزمية ", 'ar'), ("Random Forest Classifier", 'en'),
    (" من مكتبة ", 'ar'), ("scikit-learn", 'code'),
    (" مع ضبط المعاملات الفائقة ", 'ar'), ("Hyperparameters", 'en'),
    (" لتحقيق التوازن بين الدقة ومنع فرط التخصيص ", 'ar'), ("Overfitting", 'en'), (":", 'ar')
])
add_p(doc, [
    ("• ", 'bold_ar'), ("n_estimators = 300", 'code'),
    (": بناء 300 شجرة قرار مستقلة تصوّت بالأغلبية لتقليل التباين ", 'ar'), ("Variance", 'en'), (" ورفع استقرار التنبؤ.", 'ar')
], indent=0.15)
add_p(doc, [
    ("• ", 'bold_ar'), ("min_samples_leaf = 2", 'code'),
    (": إلزام كل ورقة نهائية في الشجرة بأن تحتوي على عينتين على الأقل، مما يمنع الشجرة من حفظ الحالات الشاذة في بيانات التدريب.", 'ar')
], indent=0.15)

add_table(
    doc,
    ["المقياس (Metric)", "القيمة المحققة", "المعادلة الرياضية", "الأهمية في الأمن السيبراني"],
    [
        ["Accuracy", "87.55%", "(TP + TN) / Total", "الدقة الإجمالية للتصنيف الصحيح للروابط السليمة والخبيثة معاً."],
        ["Precision", "88.61%", "TP / (TP + FP)", "موثوقية التنبيه؛ تقليل الإنذارات الكاذبة (False Positives) للمواقع السليمة."],
        ["Recall", "86.30%", "TP / (TP + FN)", "حساسية الكشف؛ اصطياد أكبر نسبة ممكنة من روابط التصيد ومنع تسربها."]
    ],
    en_cols=[0], code_cols=[1, 2]
)

# ==============================================================================
# الفصل الثالث
# ==============================================================================
add_chapter(doc, "الفصل الثالث: التفصيل الهندسي للخصائص الـ 22", "22 Feature Engineering")
add_p(doc, [
    ("يستخرج النظام ", 'ar'), ("22", 'code'),
    (" خاصية معجمية وهيكلية ", 'ar'), ("Lexical & Structural Features", 'en'),
    (" من نص الرابط فقط دون إرسال أي طلب شبكة ", 'ar'), ("Zero Network Interaction", 'en'),
    ("، مما يحمي جهاز المستخدم من تحميل برمجيات خبيثة أثناء الفحص:", 'ar')
])

features_rows = [
    ["1 - 4", "url_length, domain_length, path_length, num_subdomains", "أطوال أجزاء الرابط وعدد النطاقات الفرعية؛ المهاجمون يطيلون الرابط لإخفاء النطاق الحقيقي على شاشات الهواتف."],
    ["5 - 13", "dots, hyphens, underscores, slashes, ?, =, @, &, %", "تكرار الرموز الخاصة؛ كثرة الشرطات (-) أو النقاط أو علامات الاستفهام مؤشر قوي على التمويه أو حقن معاملات التتبع."],
    ["14 - 15", "num_digits, digit_ratio", "عدد الأرقام ونسبتها لطول الرابط؛ النطاقات المولّدة آلياً (DGA) تحتوي غالباً على سلاسل أرقام عشوائية."],
    ["16", "shannon_entropy", "مقياس العشوائية المعلوماتية للنطاق؛ النطاقات الشرعية ذات معنى لغوي (Entropy منخفض)، بينما العشوائية مرتفعة الـ Entropy."],
    ["17", "has_ip_address", "التحقق من استخدام عنوان IP مباشر (مثل http://192.168.1.5) بدلاً من اسم نطاق مسجل، وهي حيلة شائعة لتجاوز فلاتر DNS."],
    ["18", "is_https", "التحقق من وجود بروتوكول التشفير HTTPS (مع عدم اعتباره ضماناً وحيداً للأمان لأن المهاجمين يستخدمون شهادات مجانية)."],
    ["19", "has_suspicious_tld", "رصد الامتدادات عالية الخطورة الرخيصة مثل .tk, .ml, .ga, .cf, .xyz, .top, .work."],
    ["20", "has_sensitive_words", "رصد الكلمات الهندسية الخادعة مثل login, verify, update, secure, account, banking, confirm, wallet."],
    ["21", "is_shortened", "اكتشاف خدمات تقصير الروابط (bit.ly, tinyurl.com, t.co, goo.gl) التي تُخفي الوجهة النهائية."],
    ["22", "brand_in_subdomain", "اكتشاف ذكر اسم علامة تجارية (مثل paypal أو google) داخل النطاق الفرعي بينما النطاق الرئيسي مملوك لطرف آخر."]
]
add_table(doc, ["الرقم", "اسم الخاصية في الكود", "التفسير الأمني والمنطق الهندسي"], features_rows, code_cols=[0, 1])

# ==============================================================================
# الفصل الرابع
# ==============================================================================
add_chapter(doc, "الفصل الرابع: تحليل الهجمات المتقدمة ومعالجة الحالات الحدية", "Advanced Attacks & Edge Cases")
add_p(doc, [
    ("تعتمد قوة ", 'ar'), ("PhishGuard AI", 'en'),
    (" أمام لجنة التحكيم على قدرته في كشف تقنيات الخداع المتقدمة التي تفشل فيها الفلاتر البسيطة:", 'ar')
])

add_callout_box(
    doc,
    "1. هجوم التماثل البصري", "IDN Homograph Attack & Punycode",
    [
        ("يستغل المهاجمون معيار أسماء النطاقات الدولية ", 'ar'), ("IDN", 'code'),
        (" ويستبدلون حروفاً إنجليزية بحروف متطابقة شكلاً من أبجديات أخرى مثل السيريلية (مثلاً استبدال حرف ", 'ar'),
        ("a", 'code'), (" اللاتيني بحرف ", 'ar'), ("а", 'code'),
        (" السيريلي في نطاق ", 'ar'), ("apple.com", 'code'),
        ("). يقوم نظام أسماء النطاقات بتحويل هذه النطاقات تلقائياً إلى صيغة ", 'ar'),
        ("Punycode", 'en'), (" تبدأ بالبادئة ", 'ar'), ("xn--", 'code'),
        (". يلتقط نظامنا البادئة ", 'ar'), ("xn--", 'code'), (" فور تحليل الدومين ويرفع التنبيه فوراً.", 'ar')
    ],
    bg_hex="FEF2F2", border_hex="DC2626"
)

add_callout_box(
    doc,
    "2. خدعة بيانات المستخدم في الرابط", "URL @ Userinfo Trick",
    [
        ("وفق مواصفات بروتوكول ", 'ar'), ("HTTP/URI", 'code'),
        ("، في الرابط ", 'ar'), ("https://www.paypal.com@attacker-domain.com/login", 'code'),
        ("، يُعامل الجزء الذي يسبق رمز ", 'ar'), ("@", 'code'),
        (" كاسم مستخدم ", 'ar'), ("Userinfo", 'en'),
        (" ويتم توجيه المتصفح فعلياً إلى ", 'ar'), ("attacker-domain.com", 'code'),
        (". يقوم المحرك بفصل الدومين الفعلي بعد آخر ", 'ar'), ("@", 'code'),
        (" وإخضاعه للفحص الكامل.", 'ar')
    ],
    bg_hex="FFFBEB", border_hex="D97706"
)

add_callout_box(
    doc,
    "3. انتحال العلامات التجارية والتمييز عن النطاقات الموثوقة", "Brand Spoofing vs Trusted Domains",
    [
        ("في رابط مثل ", 'ar'), ("https://security-update.microsoft.com.evil.xyz", 'code'),
        ("، الدومين المسجل الحقيقي هو ", 'ar'), ("evil.xyz", 'code'),
        (" بينما ", 'ar'), ("microsoft.com", 'code'),
        (" مجرد نطاق فرعي مضلّل. يفصل النظام النطاق المسجل الفعلي ويقارنه بقائمة النطاقات الموثوقة لمنع الانتحال، وفي المقابل يحمي النطاقات الرسمية الطويلة (مثل مستودعات ", 'ar'),
        ("github.com", 'code'), (" أو صفحات ", 'ar'), ("google.com", 'code'),
        (") من التصنيف الخاطئ كتصيد بسبب طول المسار.", 'ar')
    ]
)

# ==============================================================================
# الفصول الخامس والسادس والسابع
# ==============================================================================
add_chapter(doc, "الفصل الخامس: محلل البريد الإلكتروني", "Email Phishing Analyzer")
add_p(doc, [("يعمل محلل الرسائل على دمج التحليل اللغوي النفسي مع فحص الروابط المدمجة في مسارين متوازيين:", 'ar')])
add_p(doc, [
    ("• التحليل السلوكي والهندسة الاجتماعية: ", 'bold_ar'),
    ("رصد عبارات الضغط النفسي والتهديد بإغلاق الحساب ", 'ar'), ("(Urgency & Fear)", 'en'),
    ("، وطلبات تحديث كلمات المرور أو البيانات البنكية ", 'ar'), ("(Credential Harvesting)", 'en'),
    ("، وإغراءات الجوائز المالية، بالإضافة إلى مؤشرات التنسيق العدواني مثل كثرة علامات التعجب والحروف الكبيرة ", 'ar'), ("ALL CAPS", 'code'), (".", 'ar')
], indent=0.15)
add_p(doc, [
    ("• استخراج وفحص الروابط التلقائي: ", 'bold_ar'),
    ("استخدام تعبيرات نمطية ", 'ar'), ("Regex", 'code'),
    (" لاستخراج كل الروابط الموجودة داخل نص الإيميل وتمرير كل رابط تلقائياً على ", 'ar'),
    ("OpenPhish Blacklist", 'code'), (" وموديل ", 'ar'), ("Random Forest", 'code'), (".", 'ar')
], indent=0.15)

add_chapter(doc, "الفصل السادس: فاحص البصمة التشفيرية للملفات", "File Hash Inspector")
add_p(doc, [
    ("يحسب النظام بصمتي ", 'ar'), ("SHA-256", 'code'), (" و ", 'ar'), ("MD5", 'code'),
    (" لأي ملف مرفوع باستخدام مكتبة ", 'ar'), ("hashlib", 'code'),
    (" مباشرة في الذاكرة ", 'ar'), ("In-Memory Streaming", 'en'),
    (" دون تنفيذ الملف أو كتابته على القرص ", 'ar'), ("Zero Execution", 'en'),
    (". تُستخدم بصمة ", 'ar'), ("SHA-256", 'code'),
    (" لمقارنة الملف مع قواعد بيانات البرمجيات الخبيثة العالمية مثل ", 'ar'),
    ("VirusTotal", 'en'), (" والتحقق من سلامة الملفات ", 'ar'), ("Integrity Verification", 'en'), (".", 'ar')
])

add_chapter(doc, "الفصل السابع: الذكاء الاصطناعي القابل للتفسير وتصدير التقارير", "XAI & Reporting")
add_p(doc, [
    ("يرفض النظام فكرة الصندوق الأسود ", 'ar'), ("Black-Box AI", 'en'),
    ("؛ فمع كل نتيجة يعرض قائمة واضحة بالمؤشرات الأمنية التي رفعت درجة الخطورة ", 'ar'),
    ("Risk Score", 'code'), (" مع إمكانية تحميل تقرير فحص أمني بصيغة ", 'ar'),
    (".txt", 'code'), (" لتوثيق الحوادث في فرق الـ ", 'ar'), ("SOC", 'code'), (".", 'ar')
])

# ==============================================================================
# الفصل الثامن
# ==============================================================================
add_chapter(doc, "الفصل الثامن: هيكلة المستودع وإدارة النشر", "Repository & GitHub Architecture")
add_p(doc, [
    ("تم نشر المشروع على منصة ", 'ar'), ("GitHub", 'en'),
    (" في المستودع ", 'ar'),
    ("https://github.com/marwanbrawy-lang/PhishGuard-AI", 'code'),
    (" بهيكلة برمجية منظمة:", 'ar')
])

repo_rows = [
    ["app.py", "التطبيق الرئيسي المبني بـ Streamlit؛ يضم الواجهة، الفحص الهجين، محلل الإيميل، فاحص الهاش، وتصدير التقارير."],
    ["train_model.py", "سكربت هندسة الخصائص الـ 22 وتدريب موديل Random Forest وحفظه في ملف phishing_model.pkl."],
    ["live_blacklist.txt", "قاعدة بيانات محلية مخبأة من روابط OpenPhish لضمان العمل أوفلاين بدون انقطاع."],
    ["requirements.txt", "قائمة المكتبات المطلوبة (streamlit, scikit-learn, pandas, joblib, requests)."],
    ["Run_PhishGuard.bat", "سكربت تشغيل سريع بضغطة واحدة لنظام Windows."],
    [".gitignore", "يستبعد البيئة الافتراضية (.venv/) وملف البيانات (*.csv) وملف الموديل (phishing_model.pkl بحجم 164.35 MB) لتجاوز حد 100 MB في GitHub."]
]
add_table(doc, ["الملف", "الدور الوظيفي والمعماري"], repo_rows, code_cols=[0])

# ==============================================================================
# الفصل التاسع
# ==============================================================================
add_chapter(doc, "الفصل التاسع: بنك أسئلة لجنة التحكيم الشامل", "12 Deep Jury Q&As")

qas = [
    ("س1: لماذا اعتمدتم على معمارية هجينة (Hybrid) ولم تكتفوا بموديل الذكاء الاصطناعي وحده؟",
     "لأن القائمة الحية (OpenPhish) تضمن دقة 100% وسرعة O(1) للروابط الخبيثة المؤكدة والمنشورة حديثاً، بينما يتولى موديل Random Forest اكتشاف الروابط الجديدة تماماً (Zero-Day) التي لم تُدرج في أي قائمة بعد، مما يجمع بين الحتمية والتعميم."),
    ("س2: لماذا اخترتم Random Forest بدلاً من Deep Learning (مثل CNN أو Transformers)؟",
     "لأن المدخلات عبارة عن 22 خاصية جدولية مهيكلة (Tabular Features)، وفي هذا النوع تتفوق نماذج الأشجار التجميعية في الدقة وسرعة الاستجابة (أقل من أجزاء من الثانية) وقابلية التفسير، وتعمل بكفاءة محلياً على CPU بدون الحاجة لـ GPU أو اتصال سحابي."),
    ("س3: كيف يتعامل النظام مع هجوم IDN Homograph عندما يستخدم المهاجم حروفاً روسية أو يونانية تشبه الحروف الإنجليزية؟",
     "يقوم نظام أسماء النطاقات بتحويل النطاقات غير اللاتينية إلى ترميز Punycode يبدأ بالبادئة xn--. يلتقط محركنا وجود xn-- في النطاق ويصنفه فوراً كمؤشر انتحال بصري عالي الخطورة."),
    ("س4: ما هو المقصود بمقياس Shannon Entropy وكيف يساعد في كشف التصيد؟",
     "هو مقياس رياضي لدرجة العشوائية في توزيع الحروف داخل النص. النطاقات الشرعية تتكون من كلمات مفهومة ذات Entropy منخفض، بينما النطاقات المولّدة آلياً عبر خوارزميات DGA تحتوي على سلاسل حروف وأرقام عشوائية ذات Entropy مرتفع."),
    ("س5: كيف تمنعون خدعة الرمز @ في الروابط مثل https://google.com@evil.com؟",
     "طبقاً لمعيار URI، ما قبل @ يُعامل كبيانات مستخدم (Userinfo) والمتصفح يتجه فعلياً لما بعد @. يقوم الكود بفصل الدومين الفعلي بعد آخر علامة @ قبل استخراج الخصائص وفحص السمعة."),
    ("س6: ماذا يحدث إذا انقطع الإنترنت أثناء تشغيل التطبيق؟",
     "يستمر التطبيق في العمل بكامل كفاءته أوفلاين؛ حيث يعتمد على النسخة المحلية المخبأة في live_blacklist.txt للطبقة الأولى، وعلى موديل Random Forest المحلي للطبقة الثانية، ويحفظ خصوصية البيانات بالكامل."),
    ("س7: لماذا بلغ حجم ملف phishing_model.pkl حوالي 164.35 MB وكيف عالجتم ذلك في النشر؟",
     "بسبب بناء 300 شجرة قرار عميقة لالتقاط الأنماط الدقيقة وتحقيق دقة 87.55%. ونظراً لأن GitHub يضع حداً أقصى 100 MB للملف الواحد، استبعدنا ملفات .pkl و .csv عبر .gitignore ووفرنا سكربت train_model.py لإعادة بناء الموديل محلياً، مع إمكانية ضغطه مستقبلاً بـ joblib compress=3 أو تقليل max_depth."),
    ("س8: ما الفرق العملي بين Precision (88.61%) و Recall (86.30%) في تطبيقكم؟",
     "ارتفاع Precision يعني أن 88.61% من تنبيهات النظام حقيقية، مما يقلل الإنذارات الكاذبة (False Positives). وارتفاع Recall يعني أن النظام يلتقط 86.30% من إجمالي روابط التصيد الفعلية ويقلل الهجمات المتسربة (False Negatives)."),
    ("س9: كيف تحمون محلل الأمن السيبراني عند فحص ملف مشبوه في تبويب File Hash Inspector؟",
     "يتم قراءة بايتات الملف داخل الذاكرة (In-Memory) وحساب تجزئة SHA-256 و MD5 فقط دون تنفيذ الملف أو تشغيل أي كود بداخله (Zero Execution)، ثم يمكن مطابقة البصمة مع قواعد بيانات التهديدات."),
    ("س10: هل وجود شهادة HTTPS يعني أن الرابط آمن في نظامكم؟",
     "لا؛ أكثر من 80% من مواقع التصيد الحديثة تستخدم شهادات HTTPS مجانية (مثل Let's Encrypt). لذلك نستخدم is_https كميزة مساعدة ضمن 22 ميزة أخرى وليس كمعيار أمان منفرد."),
    ("س11: كيف تتعاملون مع الروابط المختصرة مثل bit.ly أو tinyurl.com؟",
     "يمتلك النظام ميزة is_shortened التي ترصد نطاقات تقصير الروابط الشهيرة وترفع مستوى الحذر لأنها تخفي الوجهة النهائية، ويمكن مستقبلاً إضافة وحدة تتبع إعادة التوجيه (Safe HEAD Redirect Resolver) في بيئة معزولة."),
    ("س12: ما هي خطة التطوير المستقبلية (Future Work) لـ PhishGuard AI؟",
     "تتضمن الخطة: (1) ضغط الموديل وتجربة خوارزميات LightGBM/XGBoost لتقليل الحجم ورفع الدقة، (2) إضافة فحص سجلات البريد SPF/DKIM/DMARC لرؤوس الإيميلات الخام (.eml)، (3) بناء إضافة متصفح (Browser Extension) للفحص اللحظي قبل فتح الصفحات.")
]

for q, a in qas:
    add_callout_box(
        doc,
        q, "",
        [("الإجابة النموذجية: ", 'bold_ar'), (a, 'ar')],
        bg_hex="F8FAFC", border_hex="0F3D68"
    )

output_file = "PhishGuard_AI_Master_Guide_Final.docx"
doc.save(output_file)
print(f"Done! Created {output_file}")