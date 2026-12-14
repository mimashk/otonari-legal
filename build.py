#!/usr/bin/env python3
"""
法務文書の Markdown を、公開する HTML に変換する。

★★**Markdown の原本はアプリのリポジトリにしかない。** ここはコピーを持たない。
   二重管理になると、実装を変えたときに片方だけ直る。

  ../fertility-med-reminder/docs/legal/*.md   ← 原本（非公開リポジトリ）
  ./*.html                                    ← 生成物（このリポジトリ・公開）

使い方:  python3 build.py
"""

import html
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE_DIR = os.path.join(HERE, "..", "fertility-med-reminder", "docs", "legal")

SITE_NAME = "Otonari"

# ★公開URL。canonical・OGP・sitemap.xml が全部ここを見る。
# ⚠️ 独自ドメインを当てたら**ここだけ**直せば全部ついてくる。末尾のスラッシュを消さないこと。
SITE_URL = "https://mimashk.github.io/otonari-legal/"

# ★SNS に貼ったときのカード画像。1200×630、全面不透明。
#   ⚠️ 以前は apple-touch-icon（180×180）を指していたが、タイムライン上では
#     小さな正方形のアイコンにしかならず、**何のアプリか伝わらない**。
#   ⚠️ 差し替えるときは 1200×630 を守ること。比率が違うと左右か上下が切られる。
#     透過は入れない。環境によって背景が黒く落ちる。
OG_IMAGE = SITE_URL + "assets/ogp.png"

PAGES = [
    ("privacy-policy", "プライバシーポリシー"),
    ("terms-of-service", "利用規約"),
    ("support", "サポート"),
    ("account-deletion", "アカウントの削除"),
]



# --- インライン記法 -----------------------------------------------------------

def inline(text):
    """エスケープしてから **太字** / `コード` / [label](url) を戻す。"""
    out = html.escape(text)
    out = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"`(.+?)`", r"<code>\1</code>", out)

    def link(m):
        label, href = m.group(1), m.group(2)
        # ★相対リンクは .md → .html に差し替える（./privacy-policy.md など）
        href = re.sub(r"^\./", "", href)
        if href.endswith(".md"):
            href = href[:-3] + ".html"
        return '<a href="%s">%s</a>' % (href, label)

    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link, out)


# --- ブロック記法 -------------------------------------------------------------

BLOCK_START = re.compile(r"^(#{1,4}\s|[-*]\s|\d+\.\s|\|)")
HR = re.compile(r"^-{3,}$")


def convert(md):
    lines = md.split("\n")
    out = []
    i = 0

    while i < len(lines):
        stripped = lines[i].strip()

        if stripped == "":
            i += 1
            continue

        if HR.fullmatch(stripped):
            out.append("<hr>")
            i += 1
            continue

        heading = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if heading:
            level = len(heading.group(1))
            out.append("<h%d>%s</h%d>" % (level, inline(heading.group(2)), level))
            i += 1
            continue

        # 表（次の行が |---|---| のときだけ）
        if (
            stripped.startswith("|")
            and i + 1 < len(lines)
            and re.fullmatch(r"\|[\s\-:|]+\|", lines[i + 1].strip())
        ):
            head = [c.strip() for c in stripped.strip("|").split("|")]
            i += 2
            body = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                body.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            ths = "".join("<th>%s</th>" % inline(c) for c in head)
            trs = "".join(
                "<tr>%s</tr>" % "".join("<td>%s</td>" % inline(c) for c in row)
                for row in body
            )
            out.append(
                '<div class="scroll"><table><thead><tr>%s</tr></thead>'
                "<tbody>%s</tbody></table></div>" % (ths, trs)
            )
            continue

        if re.match(r"^[-*]\s+", stripped):
            items = []
            while i < len(lines) and re.match(r"^[-*]\s+", lines[i].strip()):
                text = re.sub(r"^[-*]\s+", "", lines[i].strip())
                items.append("<li>%s</li>" % inline(text))
                i += 1
            out.append("<ul>%s</ul>" % "".join(items))
            continue

        if re.match(r"^\d+\.\s+", stripped):
            items = []
            while i < len(lines) and re.match(r"^\d+\.\s+", lines[i].strip()):
                text = re.sub(r"^\d+\.\s+", "", lines[i].strip())
                items.append("<li>%s</li>" % inline(text))
                i += 1
            out.append("<ol>%s</ol>" % "".join(items))
            continue

        # 段落。★日本語なので行をつなぐときに空白を入れない
        para = []
        while (
            i < len(lines)
            and lines[i].strip() != ""
            and not BLOCK_START.match(lines[i].strip())
            and not HR.fullmatch(lines[i].strip())
        ):
            para.append(lines[i].strip())
            i += 1
        out.append("<p>%s</p>" % inline("".join(para)))

    return "\n".join(out)


# --- ページの枠 ---------------------------------------------------------------

# ★アプリのパレット（apps/mobile/src/theme/palette.ts）に合わせてある。
#   アプリから開く文書なので、地続きに見えるほうがよい。
#
# ★★**ダークモードには追従しない。** 以前は `prefers-color-scheme: dark` で
#   暗転させていたが、外した（2026-12-01）。
#   ⚠️ LP（`lp-body.html`）の色はインライン style に直接入っていて固定。
#     ここだけ暗転すると、**LPのフッターから法務ページへ飛んだ瞬間に
#     白から黒へ切り替わる**。LPが入口である以上、そちらに揃える。
#   ⚠️ 戻すなら LP も一緒に。片方だけ対応させないこと。
CSS = """
:root{
  --bg:#F4FAF9; --surface:#FFFFFF; --text:#12302B; --muted:#5A7370;
  --accent:#15796A; --border:#E2EEEC; --mark:#EBF4F2;
}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{
  margin:0; background:var(--bg); color:var(--text);
  font-family:-apple-system,BlinkMacSystemFont,"Hiragino Sans","Hiragino Kaku Gothic ProN",
    "Noto Sans JP","Yu Gothic",Meiryo,sans-serif;
  font-size:16px; line-height:1.9;
}
.wrap{max-width:720px; margin:0 auto; padding:0 20px 80px}
header{border-bottom:1px solid var(--border); background:var(--surface)}
.head{max-width:720px; margin:0 auto; padding:18px 20px}
.brand{font-size:17px; font-weight:700; letter-spacing:.02em; text-decoration:none; color:var(--text)}
nav{margin-top:10px; display:flex; flex-wrap:wrap; gap:16px}
nav a{font-size:13px; color:var(--muted); text-decoration:none}
nav a:hover{color:var(--accent)}
nav a[aria-current]{color:var(--accent); font-weight:700}
h1{font-size:26px; line-height:1.45; margin:40px 0 8px; letter-spacing:.01em}
h2{font-size:19px; line-height:1.5; margin:44px 0 10px; padding-top:18px; border-top:1px solid var(--border)}
h3{font-size:16px; margin:28px 0 6px; color:var(--accent)}
h4{font-size:15px; margin:22px 0 4px}
p{margin:14px 0}
ul,ol{margin:14px 0; padding-left:1.4em}
li{margin:6px 0}
a{color:var(--accent)}
strong{font-weight:700}
code{
  font-family:ui-monospace,SFMono-Regular,Menlo,monospace; font-size:.88em;
  background:var(--mark); padding:.12em .4em; border-radius:4px;
}
hr{border:0; border-top:1px solid var(--border); margin:36px 0}
.scroll{overflow-x:auto; -webkit-overflow-scrolling:touch; margin:18px 0}
table{border-collapse:collapse; width:100%; font-size:14.5px; line-height:1.75}
th,td{border:1px solid var(--border); padding:9px 12px; text-align:left; vertical-align:top}
th{background:var(--mark); font-weight:700; white-space:nowrap}
footer{
  max-width:720px; margin:0 auto; padding:28px 20px 60px;
  border-top:1px solid var(--border); color:var(--muted); font-size:13px;
}
footer a{color:var(--muted)}
"""

TEMPLATE = """<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="icon" href="favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<meta name="theme-color" content="#EAFBF8">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{site}">
<meta property="og:locale" content="ja_JP">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{ogimage}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<style>{css}</style>
{head}</head>
<body>
<header><div class="head">
<a class="brand" href="./">{site}</a>
<nav>{nav}</nav>
</div></header>
<main class="wrap">
{body}
</main>
<footer>
<p>お問い合わせ: <a href="mailto:otonari.app@gmail.com">otonari.app@gmail.com</a></p>
<p>&copy; {site}</p>
</footer>
</body>
</html>
"""


def nav_html(current):
    parts = []
    for slug, label in PAGES:
        mark = ' aria-current="page"' if slug == current else ""
        parts.append('<a href="%s.html"%s>%s</a>' % (slug, mark, label))
    return "".join(parts)


def render(slug, title, body, desc, extra_css="", head=""):
    """1ページ分の HTML。

    ★`title` は `<title>` にそのまま入る。検索結果に出るのはこれなので、
      トップだけは「サイト名 | サイト名」にならないよう呼び出し側で組み立てる。
    """
    return TEMPLATE.format(
        title=html.escape(title),
        site=SITE_NAME,
        desc=html.escape(desc),
        url=SITE_URL + (slug + ".html" if slug else ""),
        ogimage=OG_IMAGE,
        css=CSS + extra_css,
        nav=nav_html(slug),
        body=body,
        head=head,
    )


# --- トップページ（LP） -------------------------------------------------------

# ★★**本文の原本は `lp-body.html`。** デザインツールの書き出しを加工したもの。
#   ⚠️ **ここにも lp-body.html にも、マークアップを手で書き足さないこと。**
#     文言を変えるときはデザイン側を直して書き出し直す。手で足した分は次の
#     書き出しで消える。加工の手順は README に書いてある。
#
# ★★**ブランド定義書（fertility-med-reminder/docs/brand/brand-concept.md）が原典。**
#   コンセプト「大切なことが増えても、身軽でいよう。」とインサイト3つが節の骨。
#
# ★検索で狙っているのは、妊活 薬 飲み忘れ / 妊活 薬 アラーム /
#   妊活 薬 飲み忘れ アプリ / 妊活 トリガー 飲み忘れ の4つ。
#   ⚠️ ビッグワードは追わない。治療の解説を書き始めると、
#     「用量やタイミングの判断はしない」というアプリの立て付けと矛盾する。

INDEX_TITLE = "Otonari｜妊活の薬・注射の飲み忘れを防ぐ服薬アラームアプリ"
INDEX_DESC = (
    "妊活・不妊治療の薬と注射の飲み忘れを防ぐ服薬アラームアプリです。"
    "トリガー注射はマナーモードでも音で知らせ、通知に薬の名前は出しません。"
    "薬の登録・通知・記録に絞ったシンプルな設計です。"
)

# ★★**公開前は None。** App Store に並んだら URL を入れる。
#   None のあいだ、ヒーローのボタンは押せない「近日公開」の表示になる。
#   ⚠️ リンク先の無い `href="#"` を出さないための仕掛け。消さないこと。
APP_STORE_URL = "https://apps.apple.com/jp/app/id6818014104"

# ★デザイン側の <helmet> にあたる CSS。インラインで書けないものだけを置く。
#   ⚠️ 配色・余白はすべて lp-body.html のインライン style が持っている。
#     ここに足すと、書き出し直したときに食い違う。
#
# ★`header` を追従させているのは、**ページが長くて CTA が視界から消えるため**。
#   スマホで13,000px以上あり、ダウンロードの導線はヒーローと末尾しかない。
#   ⚠️ デザインツールのアートボードは固定の高さなので、この挙動は向こうで
#     再現できない。だからここに置いてある（デザインとの食い違いではない）。
#   ★`scroll-margin-top` は、追従ヘッダーの下に見出しが潜るのを防ぐため。
#
# ★`body` の背景は #F4FAF9（ページ本体の地色）。書き出しは #12302B だが、
#   それだと iOS で上に引っ張ったとき、白いヘッダーの上に濃い緑が出る。
LP_HEAD_CSS = """
body{margin:0;background:#F4FAF9;-webkit-text-size-adjust:100%}
a{color:#15796A}a:hover{color:#12302B}
summary{cursor:pointer}
header{position:sticky;top:0;z-index:10}
section{scroll-margin-top:88px}
@media (max-width: 600px){
.pc-only{display:none !important}
.hero-vis{height:470px !important}
.hero-circle{width:300px !important}
.hero-woman{width:270px !important}
.hero-strokes{left:250px !important;top:250px !important;width:64px !important;height:64px !important}
.partner-grid{grid-template-columns:minmax(0,1fr) !important;gap:28px !important}
.partner-circle{max-width:160px !important}
}
"""

# ★LP は法務ページと体裁が違う（全幅・独自ヘッダー・独自フッター）ので、
#   TEMPLATE は共用しない。共用する価値があるのは SITE_URL だけ。
LP_TEMPLATE = """<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="icon" href="favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<meta name="theme-color" content="#FFFFFF">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{site}">
<meta property="og:locale" content="ja_JP">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{ogimage}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;500;700;900&display=swap">
<style>{css}</style>
{head}</head>
<body>
{body}
</body>
</html>
"""

CTA_STYLE = (
    "display: inline-flex; align-items: center; min-height: 56px; padding: 0 28px; "
    "border-radius: 16px; font-weight: 700; font-size: 16px"
)


def lp_cta():
    """ヒーローのダウンロードボタン。公開前は押せない表示にする。"""
    if APP_STORE_URL:
        return (
            '<a href="%s" style="%s; background: #12302B; color: #FFFFFF; '
            'text-decoration: none">App Storeでダウンロード</a>'
            % (html.escape(APP_STORE_URL), CTA_STYLE)
        )
    return (
        '<span style="%s; border: 2px solid #12302B; color: #12302B">'
        "App Store で近日公開</span>" % CTA_STYLE
    )


def lp_body():
    """`lp-body.html` を読んで、差し込み口を埋める。"""
    path = os.path.join(HERE, "lp-body.html")
    with open(path, encoding="utf-8") as f:
        body = f.read()
    if "{{CTA}}" not in body:
        sys.exit("lp-body.html に {{CTA}} がありません。書き出しの加工手順を確認すること。")
    body = body.replace("{{CTA}}", lp_cta())

    """
    ★★**「ダウンロード」のボタンは App Store へ直接飛ばす。**

    書き出しは `#download`（ヒーローのCTA）へのページ内リンクになっている。
    ⚠️ **飛び先が `<div>` なので `section { scroll-margin-top }` が効かない。**
      追従ヘッダーの下にボタンが潜り、**押した人がボタンを見失う**。
    ⚠️ そもそも下まで読んだ人を上へ戻すのは不親切。押したら買える場所へ送る。

    ★公開前（`APP_STORE_URL` が `None`）はページ内リンクのまま残す。
      飛び先の「近日公開」の表示に着地するので、行き止まりにはならない。
    ★文言を替えるのは**下部のボタンだけ**。ヘッダーのボタンは 390px 幅で
      ロゴと横に並ぶので、長くすると折り返す。
    ⚠️ `</a>` まで含めて置換すること。「使い方」の手順1の見出しが
      同じ文言の `<div>` で、そちらを巻き込むと見出しが壊れる。
    """
    if APP_STORE_URL:
        body = body.replace('<a href="#download"', '<a href="%s"' % html.escape(APP_STORE_URL))
        body = body.replace(">アプリをダウンロード</a>", ">App Storeでダウンロード</a>")
        if 'href="#download"' in body:
            sys.exit("#download へのリンクが残っています。書き出しの形が変わった可能性があります。")
    return body


# ★`<details>` を1つずつ拾って FAQPage にする。
#   ⚠️ FAQ の文面を2か所に持たない。構造化データが本文とずれると、
#     Google に「隠しコンテンツ」と見なされうる。
FAQ_RE = re.compile(
    r"<summary[^>]*>(.*?)</summary>\s*<p[^>]*>(.*?)</p>", re.S
)


def lp_faq():
    pairs = [
        (re.sub(r"<[^>]+>", "", q).strip(), re.sub(r"<[^>]+>", "", a).strip())
        for q, a in FAQ_RE.findall(lp_body())
    ]
    if not pairs:
        sys.exit("FAQ を1つも拾えませんでした。lp-body.html の <details> を確認すること。")
    return [(html.unescape(q), html.unescape(a)) for q, a in pairs]


def lp_json_ld():
    """構造化データ。アプリそのものと、よくある質問の2つ。"""
    import json

    app = {
        "@context": "https://schema.org",
        "@type": "SoftwareApplication",
        "name": "Otonari（オトナリ）",
        "description": INDEX_DESC,
        "applicationCategory": "HealthApplication",
        "operatingSystem": "iOS",
        "url": SITE_URL,
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "JPY"},
    }
    faq = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            }
            for q, a in lp_faq()
        ],
    }
    return "".join(
        '<script type="application/ld+json">%s</script>\n'
        % json.dumps(d, ensure_ascii=False)
        for d in (app, faq)
    )


def render_index():
    return LP_TEMPLATE.format(
        title=html.escape(INDEX_TITLE),
        site=SITE_NAME,
        desc=html.escape(INDEX_DESC),
        url=SITE_URL,
        ogimage=OG_IMAGE,
        css=LP_HEAD_CSS,
        head=lp_json_ld(),
        body=lp_body(),
    )


def main():
    if not os.path.isdir(SOURCE_DIR):
        sys.exit(
            "原本が見つかりません: %s\n"
            "★このリポジトリは、アプリのリポジトリと同じ階層に置く前提です。" % SOURCE_DIR
        )

    for slug, title in PAGES:
        src = os.path.join(SOURCE_DIR, slug + ".md")
        with open(src, encoding="utf-8") as f:
            md = f.read()

        body = convert(md)
        out = os.path.join(HERE, slug + ".html")
        with open(out, "w", encoding="utf-8") as f:
            f.write(
                render(
                    slug,
                    "%s | %s" % (title, SITE_NAME),
                    body,
                    "Otonari（オトナリ）の%s。" % title,
                )
            )
        print("生成: %s.html" % slug)

    with open(os.path.join(HERE, "index.html"), "w", encoding="utf-8") as f:
        f.write(render_index())
    print("生成: index.html")

    write_sitemap()
    write_robots()


def write_sitemap():
    urls = [SITE_URL] + [SITE_URL + slug + ".html" for slug, _ in PAGES]
    body = "".join("  <url><loc>%s</loc></url>\n" % u for u in urls)
    with open(os.path.join(HERE, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            "%s</urlset>\n" % body
        )
    print("生成: sitemap.xml")


def write_robots():
    with open(os.path.join(HERE, "robots.txt"), "w", encoding="utf-8") as f:
        f.write("User-agent: *\nAllow: /\n\nSitemap: %ssitemap.xml\n" % SITE_URL)
    print("生成: robots.txt")


if __name__ == "__main__":
    main()
