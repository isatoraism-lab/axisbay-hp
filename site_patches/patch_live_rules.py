from pathlib import Path

ROOT = Path("dist")

RULES = {
    "crime": {
        "title": "犯罪ルール",
        "description": "犯罪者・警察双方が、安全で公平な犯罪RPを行うための共通ルール",
        "doc_id": "1djYhdwErq9OlvMERg-orIASvxl5bMzY_9gtHU6G42rU",
        "source_title": "犯罪ルール_読みやすく整理版",
        "badge": "犯罪RP",
    },
    "gang": {
        "title": "ギャングルール",
        "description": "AXIS BAYにおけるギャングの設立・維持・抗争・レベル制度に関する共通ルール",
        "doc_id": "1OrC9kCINqH6y3LddKCz2OhBkTDFRJil1nyZfn7RxwoA",
        "source_title": "ギャングルール_読みやすく整理改訂版",
        "badge": "ギャング",
    },
}

COMMON_IMAGE = "https://static.wixstatic.com/media/075481_a6ae8d96b2eb4c4aaa4a0a34a9059718~mv2.png/v1/crop/x_468%2Cy_0%2Cw_980%2Ch_729%2Cq_90%2Cenc_avif%2Cquality_auto/075481_a6ae8d96b2eb4c4aaa4a0a34a9059718~mv2.png"
LOGO_IMAGE = "https://static.wixstatic.com/media/32c055_d798a13c90e2468c919cc934ce696f19~mv2.png/v1/fill/w_583%2Ch_439%2Cal_c%2Cq_85%2Cenc_avif%2Cquality_auto/icon.png"


def build_page(slug: str, data: dict) -> str:
    title = data["title"]
    desc = data["description"]
    doc_id = data["doc_id"]
    doc_url = f"https://docs.google.com/document/d/{doc_id}/edit?tab=t.0"
    preview_url = f"https://docs.google.com/document/d/{doc_id}/preview"
    source_title = data["source_title"]
    badge = data["badge"]

    return f'''<!DOCTYPE html>
<html lang="ja"><head>
<meta charset="utf-8"/><meta content="width=device-width,initial-scale=1" name="viewport"/>
<meta content="{desc}" name="description"/><meta content="#061522" name="theme-color"/>
<meta content="website" property="og:type"/><meta content="{title}｜AXIS BAY" property="og:title"/>
<meta content="{desc}" property="og:description"/><meta content="{COMMON_IMAGE}" property="og:image"/>
<title>{title}｜AXIS BAY</title><link href="../assets/css/site.css" rel="stylesheet"/>
<style>
.live-doc-frame-wrap {{
  background: rgba(255,255,255,.04);
  border: 1px solid rgba(255,255,255,.12);
  border-radius: 24px;
  overflow: hidden;
  box-shadow: 0 24px 60px rgba(0,0,0,.28);
}}
.live-doc-frame {{
  display: block;
  width: 100%;
  min-height: 78vh;
  height: 1600px;
  border: 0;
  background: #fff;
}}
.live-doc-actions {{
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  align-items: center;
  justify-content: space-between;
  margin: 0 0 18px;
}}
.live-doc-source {{
  color: rgba(255,255,255,.72);
  font-size: .95rem;
}}
@media (max-width: 720px) {{
  .live-doc-frame {{ height: 1200px; }}
}}
</style>
</head><body><a class="skip-link" href="#main">本文へ移動</a>
<header class="site-header"><div class="container nav"><a class="brand" href="../index.html"><img alt="AXIS BAY" class="brand-logo" src="{LOGO_IMAGE}"/><span class="brand-copy"><strong>AXIS BAY</strong><small>ROLEPLAY SERVER</small></span></a><button aria-expanded="false" aria-label="メニュー" class="menu-button" type="button">☰</button><nav class="nav-links"><a href="../index.html">ホーム</a><a href="../about.html">街紹介</a><a aria-current="page" href="../rules.html">ルール</a><a href="../join.html">参加へ</a></nav></div></header>
<main id="main"><section class="page-hero" style="--page-image:url('{COMMON_IMAGE}')"><div class="container">
<div class="breadcrumbs"><a href="../index.html">ホーム</a><span>/</span><a href="../rules.html">ルールセンター</a><span>/</span><span>{title}</span></div><span class="eyebrow">RULES</span><h1>{title}</h1><p class="lead">{desc}</p>
<div class="page-meta"><span class="pill">{badge}</span><span class="pill">Google Docs同期表示</span><span class="pill">最新版</span></div></div></section>
<section class="section-sm"><div class="container"><aside class="rule-callout info"><p>このページは、運営用Googleドキュメント「{source_title}」の内容をもとに表示しています。内容が表示されない場合は、下のボタンからドキュメントを開いて確認してください。</p></aside></div></section>
<section class="section rule-detail"><div class="container rule-detail-layout">
<aside class="rule-toc"><div class="rule-toc-title">このページ</div><a href="#{slug}-doc">{title}を読む</a><a href="{doc_url}" target="_blank" rel="noopener">Googleドキュメントで開く</a><a class="toc-back" href="../rules.html">← ルール一覧へ</a></aside>
<div class="rule-document" id="{slug}-doc">
<div class="rule-page-tools"><div><span class="eyebrow">LIVE RULE DOCUMENT</span><h2>{title}</h2><p class="muted">{source_title}</p></div><a class="btn primary" href="{doc_url}" target="_blank" rel="noopener">新しいタブで開く</a></div>
<div class="live-doc-actions"><p class="live-doc-source">表示元：{source_title}</p><a class="btn secondary" href="../rules.html">ルール一覧へ戻る</a></div>
<div class="live-doc-frame-wrap"><iframe class="live-doc-frame" title="{title}" src="{preview_url}" loading="lazy"></iframe></div>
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
    path.write_text(text, encoding="utf-8")


def main() -> None:
    rules_dir = ROOT / "rules"
    rules_dir.mkdir(parents=True, exist_ok=True)
    for slug, data in RULES.items():
        (rules_dir / f"{slug}.html").write_text(build_page(slug, data), encoding="utf-8")
    patch_rules_index()


if __name__ == "__main__":
    main()
