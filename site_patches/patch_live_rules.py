from pathlib import Path
from html import escape
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError
import re
import zipfile
import io
import xml.etree.ElementTree as ET

ROOT = Path("dist")
COMMON_IMAGE = "https://static.wixstatic.com/media/075481_a6ae8d96b2eb4c4aaa4a0a34a9059718~mv2.png/v1/crop/x_468%2Cy_0%2Cw_980%2Ch_729%2Cq_90%2Cenc_avif%2Cquality_auto/075481_a6ae8d96b2eb4c4aaa4a0a34a9059718~mv2.png"
LOGO_IMAGE = "https://static.wixstatic.com/media/32c055_d798a13c90e2468c919cc934ce696f19~mv2.png/v1/fill/w_583%2Ch_439%2Cal_c%2Cq_85%2Cenc_avif%2Cquality_auto/icon.png"

DOCS = {
    "crime": {
        "doc_id": "1djYhdwErq9OlvMERg-orIASvxl5bMzY_9gtHU6G42rU",
        "title": "犯罪ルール",
        "description": "犯罪者・警察双方が、安全で公平な犯罪RPを行うための共通ルール",
        "badge": "犯罪RP",
    },
    "gang": {
        "doc_id": "1OrC9kCINqH6y3LddKCz2OhBkTDFRJil1nyZfn7RxwoA",
        "title": "ギャングルール",
        "description": "AXIS BAYにおけるギャングの設立・維持・抗争・レベル制度に関する共通ルール",
        "badge": "ギャング",
    },
}

NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}


def norm(text: str) -> str:
    text = text.replace("\u000b", "\n").replace("\xa0", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    return text.strip()


def html_text(text: str) -> str:
    return escape(text).replace("\n", "<br/>")


def fetch_docx(doc_id: str) -> bytes:
    url = f"https://docs.google.com/document/d/{doc_id}/export?format=docx"
    req = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(req, timeout=30) as res:
        return res.read()


def paragraph_text(p: ET.Element) -> str:
    parts = []
    for node in p.iter():
        tag = node.tag.split("}", 1)[-1]
        if tag == "t" and node.text:
            parts.append(node.text)
        elif tag == "tab":
            parts.append("\t")
        elif tag in {"br", "cr"}:
            parts.append("\n")
    return norm("".join(parts))


def cell_text(tc: ET.Element) -> str:
    lines = []
    for p in tc.findall("w:p", NS):
        t = paragraph_text(p)
        if t:
            lines.append(t)
    return norm("\n".join(lines))


def table_rows(tbl: ET.Element) -> list[list[str]]:
    rows = []
    for tr in tbl.findall("w:tr", NS):
        row = [cell_text(tc) for tc in tr.findall("w:tc", NS)]
        if any(c for c in row):
            rows.append(row)
    return rows


def extract_blocks(docx_bytes: bytes) -> list[tuple[str, object]]:
    with zipfile.ZipFile(io.BytesIO(docx_bytes)) as zf:
        xml = zf.read("word/document.xml")
    root = ET.fromstring(xml)
    body = root.find("w:body", NS)
    blocks = []
    for child in list(body):
        tag = child.tag.split("}", 1)[-1]
        if tag == "p":
            text = paragraph_text(child)
            if text:
                blocks.append(("p", text))
        elif tag == "tbl":
            rows = table_rows(child)
            if rows:
                blocks.append(("table", rows))
    return blocks


def is_numbered_heading(text: str) -> bool:
    return re.match(r"^\d+．", text) is not None


def heading_id(text: str) -> str:
    m = re.match(r"^(\d+)．", text)
    return f"section-{m.group(1)}" if m else "intro"


def bullet_marker(text: str):
    if text.startswith("●"):
        return "●", text[1:].strip(), ""
    if text.startswith("×"):
        return "×", text[1:].strip(), " danger"
    if text.startswith("□"):
        return "□", text[1:].strip(), ""
    return None


def is_subheading(text: str) -> bool:
    if not text or is_numbered_heading(text):
        return False
    if text.startswith(("●", "×", "□", "※")):
        return False
    if len(text) <= 34 and not text.endswith(("。", "ます", "です", "ください")):
        return True
    return False


def is_header_row(row: list[str]) -> bool:
    headers = {
        "項目", "内容", "犯罪", "退出期限", "警報レベル", "状態", "実行できる犯罪",
        "要求できる条件", "選択肢", "レベル", "設立・アップグレード", "維持費", "基本人数上限", "主な解放要素",
    }
    return any(cell in headers for cell in row)


def render_table(rows: list[list[str]]) -> str:
    if len(rows) == 1 and len(rows[0]) == 1:
        text = rows[0][0]
        klass = "info"
        if text.startswith("最重要"):
            klass = "danger"
        elif any(key in text for key in ["残高不足", "目的", "途中撤退", "選択制", "運営判断", "ルールの目的"]):
            klass = "warning"
        return f'<aside class="rule-callout {klass}"><p>{html_text(text)}</p></aside>'
    header = is_header_row(rows[0])
    out = ['<div class="table-scroll"><table class="rule-table">']
    for i, row in enumerate(rows):
        out.append("<tr>")
        tag = "th" if i == 0 and header else "td"
        for cell in row:
            out.append(f"<{tag}><p>{html_text(cell)}</p></{tag}>")
        out.append("</tr>")
    out.append("</table></div>")
    return "".join(out)


def convert_blocks(blocks: list[tuple[str, object]], default_title: str, default_desc: str):
    # First two text paragraphs are title/description in these rule documents.
    text_seen = 0
    title = default_title
    desc = default_desc
    body = []
    toc = []
    section_open = False
    ul_open = False

    def close_ul():
        nonlocal ul_open
        if ul_open:
            body.append("</ul>")
            ul_open = False

    def open_ul():
        nonlocal ul_open
        if not ul_open:
            body.append('<ul class="rule-source-list">')
            ul_open = True

    def open_section(sid="intro", label=None):
        nonlocal section_open
        if not section_open:
            h = f"<h2>{html_text(label)}</h2>" if label else ""
            body.append(f'<section class="rule-content-section" data-rule-section="" id="{sid}">{h}')
            section_open = True

    def close_section():
        nonlocal section_open
        close_ul()
        if section_open:
            body.append("</section>")
            section_open = False

    for kind, value in blocks:
        if kind == "p":
            text = value
            if text_seen == 0:
                title = text or default_title
                text_seen += 1
                continue
            if text_seen == 1:
                desc = text or default_desc
                text_seen += 1
                continue
            text_seen += 1
            if is_numbered_heading(text):
                close_section()
                sid = heading_id(text)
                toc.append((sid, text))
                open_section(sid, text)
                continue
            open_section()
            bm = bullet_marker(text)
            if bm:
                marker, content, extra = bm
                open_ul()
                body.append(f'<li><span class="rule-marker{extra}">{escape(marker)}</span><span>{html_text(content)}</span></li>')
                continue
            close_ul()
            if is_subheading(text):
                body.append(f"<h3>{html_text(text)}</h3>")
            elif text.startswith("※"):
                body.append(f'<p class="rule-note-text">{html_text(text)}</p>')
            else:
                body.append(f"<p>{html_text(text)}</p>")
        else:
            open_section()
            close_ul()
            body.append(render_table(value))
    close_section()
    return title, desc, toc, "".join(body)


def build_page(slug: str, title: str, desc: str, badge: str, toc: list[tuple[str, str]], body_html: str) -> str:
    toc_html = '<div class="rule-toc-title">このページの目次</div>' + "".join(
        f'<a href="#{sid}">{html_text(label)}</a>' for sid, label in toc
    ) + '<a class="toc-back" href="../rules.html">← ルール一覧へ</a>'
    count = len(toc)
    return f'''<!DOCTYPE html>
<html lang="ja"><head>
<meta charset="utf-8"/><meta content="width=device-width,initial-scale=1" name="viewport"/>
<meta content="{escape(desc)}" name="description"/><meta content="#061522" name="theme-color"/>
<meta content="website" property="og:type"/><meta content="{escape(title)}｜AXIS BAY" property="og:title"/>
<meta content="{escape(desc)}" property="og:description"/><meta content="{COMMON_IMAGE}" property="og:image"/>
<title>{escape(title)}｜AXIS BAY</title><link href="../assets/css/site.css" rel="stylesheet"/>
<style>.rule-table p{{white-space:normal}}</style>
</head><body><a class="skip-link" href="#main">本文へ移動</a>
<header class="site-header"><div class="container nav"><a class="brand" href="../index.html"><img alt="AXIS BAY" class="brand-logo" src="{LOGO_IMAGE}"/><span class="brand-copy"><strong>AXIS BAY</strong><small>ROLEPLAY SERVER</small></span></a><button aria-expanded="false" aria-label="メニュー" class="menu-button" type="button">☰</button><nav class="nav-links"><a href="../index.html">ホーム</a><a href="../about.html">街紹介</a><a aria-current="page" href="../rules.html">ルール</a><a href="../join.html">参加へ</a></nav></div></header>
<main id="main"><section class="page-hero" style="--page-image:url('{COMMON_IMAGE}')"><div class="container">
<div class="breadcrumbs"><a href="../index.html">ホーム</a><span>/</span><a href="../rules.html">ルールセンター</a><span>/</span><span>{escape(title)}</span></div><span class="eyebrow">RULES</span><h1>{escape(title)}</h1><p class="lead">{escape(desc)}</p>
<div class="page-meta"><span class="pill">{escape(badge)}</span><span class="pill">ページ内検索</span><span class="pill">{count}項目</span></div></div></section>
<section class="section-sm"><div class="container"><div class="notice" data-rule-notice=""></div></div></section>
<section class="section rule-detail"><div class="container rule-detail-layout">
<aside class="rule-toc">{toc_html}</aside>
<div class="rule-document">
<div class="rule-page-tools"><div><span class="eyebrow">SEARCH THIS RULE</span><h2>{escape(title)}</h2><p class="muted">{escape(desc)}</p></div>
<div class="rule-search-box"><input class="search-input" data-rule-page-search="" placeholder="このルール内を検索" type="search"/><span data-rule-page-count=""></span></div></div>
<div class="rule-filter-empty" data-rule-filter-empty="" hidden="">一致する項目がありません。</div>
{body_html}
</div></div></section>
</main><footer class="site-footer"><div class="container footer-grid"><div><strong>AXIS BAY</strong><p>FiveM Roleplay Server</p></div><div><a href="../rules.html">ルール</a><a href="../join.html">参加へ</a><a href="../about.html">街紹介</a></div></div></footer>
<script src="../assets/js/config.js"></script><script src="../assets/js/site.js"></script>
</body></html>'''


def patch_rules_index() -> None:
    path = ROOT / "rules.html"
    if not path.exists():
        return
    text = path.read_text(encoding="utf-8")
    text = text.replace("犯罪RPの開始、逃走、装備、車両、人質、警察対応に関するルール。", "犯罪者・警察双方が、安全で公平な犯罪RPを行うための共通ルール。")
    text = text.replace("ギャングの設立、維持費、抗争、レベル制度、フロント企業に関するルール。", "ギャングの設立・維持・抗争・レベル制度に関する共通ルール。")
    text = text.replace("Google Docs同期表示", "ページ内検索")
    path.write_text(text, encoding="utf-8")


def main() -> None:
    rules_dir = ROOT / "rules"
    rules_dir.mkdir(parents=True, exist_ok=True)
    for slug, data in DOCS.items():
        try:
            blocks = extract_blocks(fetch_docx(data["doc_id"]))
            title, desc, toc, body_html = convert_blocks(blocks, data["title"], data["description"])
            html = build_page(slug, title, desc, data["badge"], toc, body_html)
            (rules_dir / f"{slug}.html").write_text(html, encoding="utf-8")
        except Exception as exc:
            # Do not re-create the old embedded iframe page. Keep the zip's original page if conversion fails.
            fallback = rules_dir / f"{slug}.html"
            if fallback.exists():
                text = fallback.read_text(encoding="utf-8")
                text = text.replace("Google Docs同期表示", "ページ内検索")
                fallback.write_text(text, encoding="utf-8")
            print(f"warning: could not build {slug} rule page: {exc}")
    patch_rules_index()


if __name__ == "__main__":
    main()
