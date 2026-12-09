#!/usr/bin/env python3
"""Build a flat static site from data.json.

Run:    python3 build.py
Output: index.html and <slug>.html for each term, all in the repo root.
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
cat_by_id = {c["id"]: c for c in categories}

e = html.escape


def sidebar(active_slug=None):
    groups = []
    for cat in categories:
        items = []
        for t in [t for t in terms if t["category"] == cat["id"]]:
            cls = ' class="active"' if t["slug"] == active_slug else ""
            search = f'{t["title"]} {t["title_en"]} {t["slug"]} {t["summary"]}'
            items.append(
                f'<li data-search="{e(search)}"><a href="{e(t["slug"])}.html"{cls}>'
                f'{e(t["title"])}<span class="en">{e(t["title_en"])}</span></a></li>'
            )
        groups.append(
            f'<div class="nav-group" data-group>'
            f'<h2 class="nav-title">{e(cat["title"])}</h2>'
            f'<ul>{"".join(items)}</ul></div>'
        )
    return f"""
    <aside class="sidebar" id="sidebar" aria-label="قائمة المصطلحات">
      <label class="search">
        <span class="sr-only">ابحث عن مصطلح</span>
        <input type="search" id="search" placeholder="ابحث عن مصطلح" autocomplete="off">
      </label>
      <p class="muted count" id="count"></p>
      <p class="empty" id="empty" hidden>مفيش مصطلح بالاسم ده. جرّب كلمة تانية.</p>
      <nav>{''.join(groups)}</nav>
    </aside>"""


def header(prefix=""):
    return f"""
  <header class="site-header">
    <div class="header-inner">
      <a class="brand" href="{prefix}index.html">{e(site['name'])}</a>
      <span class="tagline">{e(site['tagline'])}</span>
    </div>
  </header>"""


def page(title, description, body, active_slug=None):
    return f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)} | {e(site['name'])}</title>
  <meta name="description" content="{e(description)}">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="style.css">
</head>
<body>
{header()}
  <div class="layout">
{sidebar(active_slug)}
    <main class="content" id="top">
{body}
    </main>
  </div>
  <script src="app.js" defer></script>
</body>
</html>
"""


def index_page():
    essentials = terms[:5]
    ess_cards = "".join(
        f'<a class="card" href="{e(t["slug"])}.html"><span class="num">{i+1:02d}</span>'
        f'<h3>{e(t["title"])}</h3><p>{e(t["summary"])}</p></a>'
        for i, t in enumerate(essentials)
    )
    cat_blocks = []
    for cat in categories:
        cards = "".join(
            f'<a class="card" href="{e(t["slug"])}.html" data-search="{e(t["title"] + " " + t["title_en"] + " " + t["summary"])}">'
            f'<h3>{e(t["title"])}</h3><p class="en">{e(t["title_en"])}</p><p>{e(t["summary"])}</p></a>'
            for t in [t for t in terms if t["category"] == cat["id"]]
        )
        cat_blocks.append(
            f'<section class="category" id="{e(cat["id"])}" data-group>'
            f'<h2>{e(cat["title"])}</h2><p class="muted">{e(cat["desc"])}</p>'
            f'<div class="grid">{cards}</div></section>'
        )
    body = f"""
      <p class="crumbs">{e(site['name'])}</p>
      <h1>{e(site['tagline'])}</h1>
      <p class="muted">آخر تحديث: {e(site['updated'])}</p>

      <section class="essentials">
        <h2>ابدأ من هنا</h2>
        <div class="grid">{ess_cards}</div>
      </section>

      {''.join(cat_blocks)}

      <section class="for-ai">
        <h2>للمطورين والـ AI</h2>
        <p>كل المحتوى موجود في <code>data.json</code>. عدّله وشغّل <code>python3 build.py</code> عشان الصفحات تتحدث.</p>
      </section>
    """
    return page(site["name"], site["tagline"], body)


def source_item(s):
    note = f'<p class="muted">{e(s["note"])}</p>' if s.get("note") else ""
    return (
        f'<li><a href="{e(s["url"])}" target="_blank" rel="noopener noreferrer">{e(s["title"])}</a>'
        f'<span class="badge">مصدر خارجي</span>{note}</li>'
    )


def term_page(t):
    idx = terms.index(t)
    prev_t = terms[idx - 1] if idx > 0 else None
    next_t = terms[idx + 1] if idx < len(terms) - 1 else None
    cat = cat_by_id[t["category"]]

    points = "".join(
        f'<li class="point"><span class="num">{i+1:02d}</span>'
        f'<div><h3>{e(p["title"])}</h3><p>{e(p["text"])}</p></div></li>'
        for i, p in enumerate(t["key_points"])
    )
    mistakes = "".join(f"<li>{e(m)}</li>" for m in t["common_mistakes"])
    sources = "".join(source_item(s) for s in t["sources"])
    related = "".join(
        f'<li><a href="{e(r)}.html">{e(by_slug[r]["title"])}</a></li>'
        for r in t["related"] if r in by_slug
    )
    pager = ""
    if prev_t:
        pager += f'<a class="pager-link prev" href="{e(prev_t["slug"])}.html"><span>السابق</span>{e(prev_t["title"])}</a>'
    if next_t:
        pager += f'<a class="pager-link next" href="{e(next_t["slug"])}.html"><span>التالي</span>{e(next_t["title"])}</a>'

    body = f"""
      <nav class="crumbs" aria-label="مسار الصفحة">
        <a href="index.html">الرئيسية</a> / <span>{e(cat['title'])}</span>
      </nav>

      <article class="term">
        <header>
          <h1>{e(t['title'])}</h1>
          <p class="en">{e(t['title_en'])}</p>
          <p class="muted updated">آخر تحديث: {e(site['updated'])}</p>
        </header>

        <nav class="toc" aria-label="في هذه الصفحة">
          <p class="toc-title">في هذه الصفحة</p>
          <ul>
            <li><a href="#definition">التعريف</a></li>
            <li><a href="#points">النقاط الأساسية</a></li>
            <li><a href="#why">ليه مهم للمصمم</a></li>
            <li><a href="#example">مثال</a></li>
            <li><a href="#mistakes">أخطاء شائعة</a></li>
            <li><a href="#sources">مصادر للتعمق</a></li>
          </ul>
        </nav>

        <section id="definition">
          <h2>التعريف</h2>
          <p class="lead">{e(t['definition'])}</p>
        </section>

        <section id="points">
          <h2>النقاط الأساسية</h2>
          <ol class="points">{points}</ol>
        </section>

        <section id="why">
          <h2>ليه مهم للمصمم؟</h2>
          <p>{e(t['why'])}</p>
        </section>

        <section id="example" class="example">
          <h2>مثال</h2>
          <p>{e(t['example'])}</p>
        </section>

        <section id="mistakes">
          <h2>أخطاء شائعة</h2>
          <ul class="mistakes">{mistakes}</ul>
        </section>

        <section id="sources">
          <h2>مصادر للتعمق</h2>
          <p class="muted">الروابط دي مصادر خارجية، وبنعرضها للتعمق. المحتوى فوق مكتوب بتلخيص ليها.</p>
          <ul class="sources">{sources}</ul>
        </section>

        <section>
          <h2>مصطلحات مرتبطة</h2>
          <ul class="related">{related}</ul>
        </section>

        <nav class="pager" aria-label="التنقل بين المصطلحات">{pager}</nav>
      </article>
    """
    return page(t["title"], t["summary"], body, active_slug=t["slug"])


def main():
    (ROOT / "index.html").write_text(index_page(), encoding="utf-8")
    for t in terms:
        (ROOT / f"{t['slug']}.html").write_text(term_page(t), encoding="utf-8")
    print(f"built index.html + {len(terms)} term pages")


if __name__ == "__main__":
    main()
