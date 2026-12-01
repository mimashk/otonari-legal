# otonari-legal

妊活・不妊治療のお薬アラーム **Otonari** の公開サイト。
GitHub Pages で公開している。

| | |
|---|---|
| トップページ（LP） | `index.html` |
| プライバシーポリシー | `privacy-policy.html` |
| 利用規約 | `terms-of-service.html` |
| サポート | `support.html` |
| アカウントの削除 | `account-deletion.html` |

★`sitemap.xml` と `robots.txt` も `build.py` が生成する。

---

## ⚠️ このリポジトリに Markdown の原本は無い

**原本はアプリのリポジトリ（非公開）にある。**

```
../fertility-med-reminder/docs/legal/*.md   ← 原本。ここを直す
./*.html                                    ← 生成物。直接編集しない
```

★**2つのリポジトリを同じ階層に置く前提**。コピーを持たないのは、
二重管理になると実装を変えたときに片方だけ直るため。

## 更新のしかた

```bash
# ① 原本を直す（アプリのリポジトリ側）
#    fertility-med-reminder/docs/legal/privacy-policy.md など

# ② ここで変換する
python3 build.py

# ③ 生成された HTML をコミットして push
git add -A && git commit -m "法務文書を更新" && git push
```

⚠️ **HTML を直接編集しないこと。** 次の `build.py` で上書きされる。

## トップページ（LP）

法務文書と違い、**原本はデザインツールの書き出し**。それを加工した
`lp-body.html` がこのリポジトリの原本で、`build.py` は head（title・OGP・
canonical・構造化データ）を被せているだけ。

```
デザインツール（1440px / 390px のアートボード）  ← 文言とデザインの原本
  ↓ 書き出し
Downloads/LP（PC幅1440）-html/Main.dc.html
  ↓ 加工（下記）
./lp-body.html                               ← このリポジトリの原本
  ↓ python3 build.py
./index.html                                 ← 生成物。直接編集しない
```

⚠️ **`lp-body.html` にも手でマークアップを足さないこと。** 次に書き出し直した
ときに消える。文言を変えるときはデザイン側を直して、書き出し直す。

### 書き出しを取り込む手順

書き出しは `Main.dc.html` が本体。`SP-1` / `SP-2` は同じ `Main` を 390px 幅で
前半・後半に分けて見るための枠なので、取り込むのは `Main.dc.html` だけでよい。

1. `Main.dc.html` の外側の `<div style="background: #F4FAF9…">` から、
   その対になる `</div>` までを切り出す
2. 書き出しツール固有のタグ（`<x-dc>` `<helmet>` `<sc-if>` `<dc-import>`）と
   `support.js` / `vendor/` を落とす。`<helmet>` の中の CSS は
   `build.py` の `LP_HEAD_CSS` に入っている
3. `./assets/<ハッシュ>.png` を `assets/<名前>.png` に差し替える（対応は下記）
4. ヒーローのダウンロードボタンを `{{CTA}}` に置き換える
5. フッターの `href="#"` を実ページへ繋ぐ
6. 折り返しより下の `<img>` に `loading="lazy"` を足す

★★**`href="#"` を1つも残さないこと。** 押しても何も起きないリンクは、
LP でいちばん体験を損なう。`build.py` は `{{CTA}}` が無ければ止まる。

### App Store の URL

```python
APP_STORE_URL = None   # 公開前
```

`None` のあいだ、ヒーローのボタンは押せない「App Store で近日公開」の表示に
なる。公開したら URL を入れて `python3 build.py`。

### アセット

| ファイル | 元 | 寸法 |
|---|---|---|
| `assets/logo-otonari.png` | ロゴ | 211×96 |
| `assets/app-icon.png` | アプリアイコン | 128×128 |
| `assets/illust-woman.png` | イラスト（女性） | 624×664 |
| `assets/illust-man.png` | イラスト（男性） | 631×735 |
| `assets/illust-couple.png` | イラスト（2人） | 719×847 |
| `assets/screen-today.png` | スクショ（今日） | 480×1038 |
| `assets/screen-register.png` | スクショ（登録） | 480×1038 |
| `assets/screen-history.png` | スクショ（履歴） | 480×1038 |
| `assets/ogp.png` | SNS のカード画像 | 1200×630 |

★スクショは書き出し時 1170×2532（計1.8MB）。表示幅が240pxなので、
その2倍の480pxに縮めてある（`sips --resampleWidth 480`）。

★★**スクショはアプリの実画面。** 機能を変えたら撮り直す。
手順は `../fertility-med-reminder/docs/store-listing.md` の§7。

★`ogp.png` は LP とは別に書き出したもの。⚠️ **1200×630 を守り、透過を入れない。**
比率が違うと切られ、透過があると環境によって背景が黒く落ちる。
LP の文言を変えたら、このカードも作り直すこと（自動では追従しない）。

イラストの出典は [Loose Drawing](https://loosedrawing.com/)。商用利用可・
クレジット不要・加工可。⚠️ イラスト自体を配布・販売する形にはしないこと（規約で禁止）。

### よくある質問と構造化データ

`FAQPage` の構造化データは、`lp-body.html` の `<details>` を読んで組み立てている
（`build.py` の `lp_faq`）。⚠️ **FAQ の文面を2か所に持たないため。**
本文と構造化データがずれると、Google に隠しコンテンツと見なされうる。

### 狙っている検索語

`妊活 薬 飲み忘れ` / `妊活 薬 アラーム` / `妊活 薬 飲み忘れ アプリ` /
`妊活 トリガー 飲み忘れ`

⚠️ **ビッグワードは追わない。** 治療そのものの解説を書き始めると、
「用量やタイミングの判断はしない」というアプリの立て付けと矛盾する。

★★**ブランド定義書が原典。**
`../fertility-med-reminder/docs/brand/brand-concept.md` のコンセプトと
インサイト3つを、そのまま節の骨にしてある。文言を変えるときは先に突き合わせること。

### 独自ドメインを当てるとき

1. `build.py` の `SITE_URL` を直す（canonical・OGP・sitemap が全部ここを見る）
2. `CNAME` ファイルをリポジトリ直下に置く
3. `python3 build.py` で生成し直す
4. **App Store Connect / Play Console / RevenueCat の URL も差し替える**（下記）

## 公開設定

GitHub の Settings → Pages → Source を **Deploy from a branch** にし、
`main` / `/ (root)` を選ぶ。

★`.nojekyll` を置いてあるので Jekyll は走らない。HTML をそのまま配信する。

## URL を入れる場所

公開したら、**3か所**に入れる。

1. App Store Connect（プライバシーポリシーURL / **サポートURL**）
2. Play Console（プライバシーポリシーURL）
3. RevenueCat のペイウォール（利用規約・プライバシーポリシーのリンク）

⚠️ 3 が空のままだと Apple のガイドライン 3.1.2 で弾かれる。
