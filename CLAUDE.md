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

### レビュー用サイトとの同期（重要）

- 別リポジトリ `smile-room-group/smile-room-review`（git remote名 `review`）にレビュー確認用サイトが存在し、`https://smile-room-group.github.io/smile-room-review/` で公開されている
- 実体は `.claude/worktrees/review-comments/`（ブランチ `worktree-review-comments`）。社長・代表など関係者はこちらのURLで確認していることがある
- **本番用（`main`）にバグ修正をpushしたら、その都度 `worktree-review-comments` ブランチにも同じ修正を反映し `review` リモートへpushする**（例: `git cherry-pick <commit>` → `git push review worktree-review-comments:main`）
- ただし `worktree-review-comments` はレビューコメント対応で独自の変更が乗っている場合がある。cherry-pickでコンフリクトが起きたら自動解決せず、ユーザーに確認する
- 「直らない」という報告を受けたら、まずどちらのURLを見ているか確認すること（2026-07-27、この確認漏れで原因特定に時間がかかった実例あり）

## デザインテーマ

- **カラー**: OKLch色空間で `css/styles.css` の `:root` に定義（`--pink-50〜600` 等のダスティローズ系、`--bg`/`--bg-warm`/`--ink`系）。テーマ切替は `data-theme="cream"` / `"sakura-leaf"` 属性
- **フォント**: Noto Sans JP（本文）+ Zen Maru Gothic（見出し）、`css/fonts/` に自前ホスティング、`font-feature-settings: "palt"` で和文詰め最適化
  - `css/fonts/` は**サイトで使っている文字だけに絞った生成物**（ちらつき対策、2026-12-18）。元フォントは `scripts/font-src/`
  - **文章（特に新しい漢字）を足したら `python scripts/build_fonts.py` で作り直し、`--check` が OK になってからコミットする**（作り直さないと、その字だけ別の書体で出る）
  - 各ページの `<head>` で、よく使う4本（Zen Maru 700・500〔トップは900〕、Noto 400・700）を preload している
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
