# スマイルームウェブサイト — Claude Code ガイド

## 概要

このフォルダは3案件を兼ねる：統合トップ（`index.html`）、スマイルームおゆみ野（`oyumino/`）、スマイルームちはら台（`chiharadai/`）。加えて新聞折込チラシ（`flyer.html`）も同居。静的HTML/CSS/JS、GitHub Pages にデプロイ。

## ディレクトリ構成

```
smile-room-website/
├── index.html          # 統合トップ（2施設案内）
├── flyer.html          # 折込チラシ（B4縦・印刷用）
├── privacy.html        # プライバシーポリシー
├── sitemap.xml
├── oyumino/             # おゆみ野特化ページ（index/facilities/pricing/lifestyle/access/flow/faq/news/contact/brochure/lp-chiba-senior）
├── chiharadai/          # ちはら台（おゆみ野と同構成、地域・料金が異なる）
│   └── shared-ch.js     # ちはら台専用の共通ナビ・フッター挿入JS
├── css/styles.css       # 全ページ共通スタイル（OKLch色空間）
├── js/shared.js         # おゆみ野・トップ用の共通ナビ・フッター動的挿入 + FAQ Bot
├── images/
└── .claude/launch.json  # 開発サーバー設定（python -m http.server 8000）
```

## デプロイ

- GitHub: `smile-room-group/smile-room`（Organization、旧`takaya5233/smile-room`から移管済み）
- 公開: GitHub Pages（`main` ブランチ push で自動反映）
- ビルド不要（静的ファイル直接配信）
- ブランチ `feature/website-brushup` が残存中。作業前に `git branch -a` で今どのブランチか確認すること

### レビュー用サイト（同期は終了・公開は継続）

- 別リポジトリ `smile-room-group/smile-room-review`（git remote名 `review`）が `https://smile-room-group.github.io/smile-room-review/` で公開されたまま残っている。**中身は2026-07-29時点で、本番（`main`）より古い**
- 2026-09-06 に `worktree-review-comments` ブランチと worktree を削除し、本番の修正を毎回反映する運用は終わった。例外は 2026-12-22 のフォントのちらつき対策だけ（I指示「フォントだけ直す」、`6169290`）
- 直すよう頼まれたら `review` リモートを一時フォルダに clone して作業し、`main` へ push する。文章を変えたらそのリポジトリの `scripts/build_fonts.py` も回す
- 「直らない」という報告を受けたら、まずどちらのURLを見ているか確認すること（2026-07-27・2026-12-22 に実例あり）

## デザインテーマ

- **カラー**: OKLch色空間で `css/styles.css` の `:root` に定義（`--pink-50〜600` 等のダスティローズ系、`--bg`/`--bg-warm`/`--ink`系）。テーマ切替は `data-theme="cream"` / `"sakura-leaf"` 属性
- **フォント**: Noto Sans JP（本文）+ Zen Maru Gothic（見出し）、`css/fonts/` に自前ホスティング、`font-feature-settings: "palt"` で和文詰め最適化
  - `css/fonts/` は**サイトで使っている文字だけに絞った生成物**（ちらつき対策、2026-12-18）。元フォントは `scripts/font-src/`
  - **文章（特に新しい漢字）を足したら `python scripts/build_fonts.py` で作り直し、`--check` が OK になってからコミットする**（作り直さないと、その字だけ別の書体で出る）
  - **最初の画面の文字の書体は、各ページの `<head>` の `<style id="firstview-fonts">` に埋め込んである**（書体が一瞬変わるのを防ぐ、2026-12-22）。手で編集しない。文章・見出し・メニュー・書体の太さを変えたら、`build_fonts.py` の後に `python scripts/build_firstview_fonts.py` で作り直し、`--check` が OK になってからコミットする（Playwright を使う）
  - ヘッダーとパンくずは JS が後から入れるので、`css/styles.css` の `[data-site-header]` で高さ（93px／パンくず付き133.6px）を先に空けてある。ヘッダーの高さを変えたらここも直す
  - 書体の preload は印刷用の `flyer.html` だけ（ほかは上の埋め込みに替えた）
  - **改行は言葉の切れ目だけにする**（2026-12-22 I指示「不自然な改行はやめる」）。`js/phrase.js` が各ページの `<head>` で切れ目に見えない印を入れ、CSS の `.phrase body { word-break: keep-all }` がそこでだけ折り返す。おかしな改行を見つけたら `JOIN`（切らない言葉）・`SPLIT_SHORT`（狭い箱の項目名で切ってよい所）に足す。新しいページにも `styles.css` の次の行で読み込む
- **アイコン**: `css/icons.css` に使う11個だけを持つ（外部CDNは使わない）。足し方はファイルの冒頭にある
- **写真・体験談の欄は隠してある（2026-12-22）**: 写真が来たら各ページのコメントを外し、親の `no-photo` を外す。「入居者の声」は本物がそろったらコメントを外す（おゆみ野トップはページ内リンクも戻す）
- 色・余白を変えるときは必ず `css/styles.css` の CSS変数を編集する（ページ内の直書きスタイルを増やさない）

## 共通ナビ・フッター

- `[data-site-header]` / `[data-site-footer]` のプレースホルダに、`js/shared.js`（おゆみ野・トップ）または `chiharadai/shared-ch.js`（ちはら台）が動的挿入する
- 現在ページは NAV 配列との照合で `.active` クラスが自動付与される
- ナビ項目を増減する場合は該当JSファイルのNAV配列を編集する（HTML側は直接いじらない）

## flyer.html（チラシ）印刷仕様

- `@page { size: 257mm 364mm; margin: 0; }` — **必ずmm指定**。`size: B4` はISO B4（250×353mm）になり寸法がズレるため使用禁止
- ブラウザ印刷時は「余白なし」「スケール100%」を必ず指定する

## ローカルプレビュー

- `.claude/launch.json` に `python -m http.server 8000` の設定あり（`preview_start` で起動可能）
- 手動なら `python -m http.server 8000` → `http://localhost:8000`

## 関連

- Obsidianノート: `Vault/Projects/smile-room-website.md` / `smile-room-oyumino.md` / `smile-room-chiharadai.md`
