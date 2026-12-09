#!/usr/bin/env python3
"""Build static pages from data.json.

Run:  python3 build.py
Output: index.html and <slug>.html (all in the root)
"""
import html
import json
import pathlib

ROOT = pathlib.Path(__file__).parent
data = json.loads((ROOT / "data.json").read_text(encoding="utf-8"))
site = data["site"]
categories = data["categories"]
terms = data["terms"]
by_slug = {t["slug"]: t for t in terms}
cat_title = {c["id"]: c["title"] for c in categories}

e = html.escape

HEAD_FONTS = """
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="{prefix}style.css">
"""


def page(title, body, prefix="", description=""):
    return f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)} | {e(site['name'])}</title>
  <meta name="description" content="{e(description or site['tagline'])}">
{HEAD_FONTS.format(prefix=prefix)}</head>
<body>
  <header class="site-header">
    <div class="wrap header-inner">
      <a class="brand" href="{prefix}index.html">{e(site['name'])}</a>
      <span class="tagline">{e(site['tagline'])}</span>
    </div>
  </header>
  <main class="wrap">
{body}
  </main>
  <footer class="site-footer">
    <div class="wrap">
      <p>آخر تحديث: {e(site['updated'])}. المصادر الخارجية ملك لأصحابها، والروابط للتعمق فقط.</p>
    </div>
  </footer>
  <script src="{prefix}app.js" defer></script>
</body>
</html>
"""


def index_page():
    sections = []
    for cat in categories:
        cards = []
        for t in [t for t in terms if t["category"] == cat["id"]]:
            search = " ".join([t["title"], t["title_en"], t["slug"], t["summary"]])
            cards.append(f"""
          <a class="card" href="{e(t['slug'])}.html" data-search="{e(search)}">
            <h3>{e(t['title'])}</h3>
            <p class="en">{e(t['title_en'])}</p>
            <p>{e(t['summary'])}</p>
          </a>""")
        sections.append(f"""
      <section class="category" id="{e(cat['id'])}">
        <header>
          <h2>{e(cat['title'])}</h2>
          <p class="muted">{e(cat['desc'])}</p>
        </header>
        <div class="grid">{''.join(cards)}
        </div>
      </section>""")

    body = f"""
    <section class="hero">
      <h1>{e(site['tagline'])}</h1>
      <label class="search">
        <span class="sr-only">ابحث عن مصطلح</span>
        <input type="search" id="search" placeholder="ابحث عن مصطلح، مثلاً: Userflow أو قوانين" autocomplete="off">
      </label>
      <p class="muted count" id="count"></p>
    </section>
    <p class="empty" id="empty" hidden>مفيش مصطلح بالاسم ده لسه. جرّب كلمة تانية.</p>
    {''.join(sections)}
    """
    return page(site["name"], body, prefix="", description=site["tagline"])


def term_page(t):
    related = "".join(
        f'<li><a href="{e(r)}.html">{e(by_slug[r]["title"])}</a></li>'
        for r in t["related"] if r in by_slug
    )
    sources = "".join(
        f'<li><a href="{e(s["url"])}" target="_blank" rel="noopener noreferrer">{e(s["title"])}</a> <span class="badge">مصدر خارجي</span></li>'
        for s in t["sources"]
    )
    body = f"""
    <nav class="crumbs" aria-label="مسار الصفحة">
      <a href="index.html">الرئيسية</a> / <span>{e(cat_title[t['category']])}</span>
    </nav>
    <article class="term">
      <header>
        <p class="eyebrow">{e(cat_title[t['category']])}</p>
        <h1>{e(t['title'])}</h1>
        <p class="en">{e(t['title_en'])}</p>
      </header>

      <section>
        <h2>التعريف</h2>
        <p>{e(t['definition'])}</p>
      </section>

      <section>
        <h2>ليه مهم للمصمم؟</h2>
        <p>{e(t['why'])}</p>
      </section>

      <section class="example">
        <h2>مثال</h2>
        <p>{e(t['example'])}</p>
      </section>

      <section>
        <h2>مصطلحات مرتبطة</h2>
        <ul class="related">{related}</ul>
      </section>

      <section>
        <h2>للتعمق (مصادر خارجية)</h2>
        <ul class="sources">{sources}</ul>
      </section>
    </article>
    <p class="muted updated">آخر تحديث: {e(site['updated'])}</p>
    """
    return page(t["title"], body, prefix="", description=t["summary"])


def main():
    (ROOT / "index.html").write_text(index_page(), encoding="utf-8")
    # Flat layout: every file sits in the repo root (no folders needed on upload)
    for t in terms:
        (ROOT / f"{t['slug']}.html").write_text(term_page(t), encoding="utf-8")
    print(f"built index.html + {len(terms)} term pages (flat)")


if __name__ == "__main__":
    main()
