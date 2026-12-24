# ZLSS AI × ESG Expert Sharing Platform / 智理科服 AI × ESG 專家共享平台

**Source backup only / 僅原始碼備份與版本管理** — this repository is not a hosting or deployment destination.

- Production / 正式網站: https://zlss-esg-expert-platform.zlss20240168.chatgpt.site/
- English / 英文版: https://zlss-esg-expert-platform.zlss20240168.chatgpt.site/en/
- Published Sites version / 已發布版本: **15**, 2026-12-24 (Taiwan)
- Sites source commit: `da11ef88cee51f17cdbc01d957f9bc0dd681506d`
- Build: Python 3 with lxml; run `python -B src/build.py` from the repository root. The share and icon assets are checked in. To regenerate them, use `python -B src/brand_assets.py` with Pillow and Noto Sans CJK; run `python tests/validate_v15.py` and `node --check dist/assets/site.js` for validation. No runtime dependency installation is needed for the static site.
- `dist/` contains the exact deployable HTML, CSS, JS, robots.txt, sitemap.xml and llms.txt.
- `src/` contains the original v13 template, bilingual translations, FAQ and specialist service page source, and the reproducible build script.
- FormSubmit is an external service. The destination is the public business contact address used by the live site; do not put activation links, account credentials, keys or personal submission data in Git.
- Rollback / 回復: in the existing ChatGPT Sites project, select the desired saved version (v14 for the state before the audit corrections, v15 for this backup) and deploy it to the existing URL. For source recovery, check out this backup, rebuild, validate, and use the official Sites publication workflow for the same owned project. Never use GitHub Pages for production.
- SEO and AI search inclusion, rich results, rankings and Core Web Vitals are not guaranteed. See CHANGELOG.md for verification status.
