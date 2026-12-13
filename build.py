"""Render the static academic homepage using the Python standard library."""

from datetime import date
from html import escape
import json
from pathlib import Path
import shutil
from string import Template

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
OUTPUT = ROOT / "dist"


def content(name):
    return json.loads((ROOT / "content" / f"{name}.json").read_text(encoding="utf-8"))


def link(url, label):
    return f'<a href="{escape(url)}">{escape(label)}</a>'


def paragraph(value, style):
    return f'<p class="{style}">{escape(value)}</p>' if value else ""


def image(record):
    return (
        f'<img src="{escape(record["src"])}" alt="{escape(record["alt"])}" '
        f'width="{int(record["width"])}" height="{int(record["height"])}">'
    )


def publication(record, owner):
    authors = ", ".join(
        f"<strong>{escape(author)}</strong>" if author == owner else escape(author)
        for author in record["authors"]
    )
    links = [link(record[key], label) for key, label in (
        ("paper", "Paper"), ("pdf", "PDF"), ("code", "Code"), ("poster", "Poster")
    ) if record.get(key)]
    resources = "".join(f"<li>{resource}</li>" for resource in links)
    figure = record.get("figure")
    illustration = ""
    if figure:
        illustration = f"""
      <figure class="figure">
        <a href="{escape(figure['src'])}" aria-label="Open full-size figure">{image(figure)}</a>
        <figcaption>{escape(figure['caption'])}</figcaption>
      </figure>"""
    bibtex = escape((ASSETS / record["bibtex"]).read_text(encoding="utf-8").rstrip())
    filename = escape(record["bibtex"])
    return f"""
    <article class="publication{' no-figure' if not figure else ''}" id="{escape(record['id'])}">
      <div>
        <h3>{link(record['paper'], record['title'])}</h3>
        <p class="authors">{authors}</p>
        <p class="meta"><cite>{escape(record['venue'])}</cite>, {record['year']} · {escape(record['format'])}</p>
        <ul class="links" aria-label="Publication resources">{resources}</ul>
        {paragraph(record['summary'], 'summary')}
        {paragraph(record.get('study'), 'meta study')}
      </div>
      {illustration}
      <details class="citation">
        <summary>BibTeX</summary>
        <pre><code>{bibtex}</code></pre>
        <div class="citation-actions">
          <button type="button" data-copy-citation hidden>Copy BibTeX</button>
          <a href="{filename}" download>Download .bib</a>
          <span role="status"></span>
        </div>
      </details>
    </article>"""


def entry(title, when, description=None, context=None, datetime=None):
    date_node = (
        f'<time class="date" datetime="{escape(datetime)}">{escape(when)}</time>'
        if datetime else f'<span class="date">{escape(when)}</span>'
    )
    return f"""
      <li>
        <div class="entry-head"><h3>{title}</h3>{date_node}</div>
        {paragraph(context, 'meta')}
        {paragraph(description, 'entry-text')}
      </li>"""


def entries(rows):
    return '<ul class="entries">' + "".join(rows) + "</ul>"


def schema(site, publications, education):
    person_id = site["url"] + "#kabir-kang"
    person = {
        "@type": "Person", "@id": person_id,
        "name": site["name"], "url": site["url"], "email": site["email"],
        "affiliation": {"@type": "CollegeOrUniversity", "name": site["institution"], "url": site["institutionUrl"]},
        "alumniOf": [{"@type": "CollegeOrUniversity", "name": item["institution"]} for item in education[1:]],
        "knowsAbout": site["interests"],
        "sameAs": [site[key] for key in ("github", "linkedin", "scholar") if site.get(key)],
    }
    if site.get("headshot"):
        person["image"] = site["url"] + site["headshot"]["src"]
    articles = [
        {
            "@type": "ScholarlyArticle",
            "@id": record["paper"],
            "url": record["paper"],
            "headline": record["title"],
            "description": record["summary"],
            "datePublished": str(record["year"]),
            "author": [
                {"@id": person_id} if author == site["name"] else {"@type": "Person", "name": author}
                for author in record["authors"]
            ],
            "pageStart": record["pages"][0],
            "pageEnd": record["pages"][1],
            "isPartOf": {"@type": "PublicationVolume", "volumeNumber": record["volume"], "name": "Proceedings of Machine Learning Research"},
            "publisher": {"@type": "Organization", "name": "PMLR"},
        }
        for record in publications
    ]
    return json.dumps({"@context": "https://schema.org", "@graph": [person, *articles]}).replace("<", "\\u003c")


def main():
    site = content("site")
    papers = content("publications")
    education = content("education")
    talks = []
    for talk in content("talks"):
        record = next((item for item in papers if item["id"] == talk.get("publication")), None)
        if record:
            title = link("#" + record["id"], record["title"])
            context = f"{record['venue']} {record['year']} · {record['format']}"
        else:
            title = link(talk["url"], talk["title"])
            context = f"{talk['venue']} · {talk['format']}"
        talks.append(entry(title, talk["date"], context=context, datetime=talk["datetime"]))

    updates = date.fromisoformat(site["updated"])
    description = "Kabir Kang, Computer Science master’s student at Georgia Tech. Research in machine learning evaluation, distribution shift, and nearest-neighbor search."
    safe_site = {key: escape(value) for key, value in site.items() if isinstance(value, str)}
    page = Template((ROOT / "index.template.html").read_text(encoding="utf-8")).substitute(
        **safe_site,
        title=f"{safe_site['name']} | Machine Learning Research",
        description=escape(description),
        institution_url=safe_site["institutionUrl"],
        advisor_url=safe_site["advisorUrl"],
        updated_label=f"{updates:%B} {updates.day}, {updates.year}",
        application_note=paragraph(site.get("applicationNote"), "application"),
        headshot=f'<div class="headshot">{image(site["headshot"])}</div>' if site.get("headshot") else "",
        scholar=f'<li>{link(site["scholar"], "Google Scholar")}</li>' if site.get("scholar") else "",
        publications="".join(publication(paper, site["name"]) for paper in papers),
        research=entries(
            entry(escape(item["title"]), item["date"], item["description"], item.get("context"))
            for item in content("research")
        ),
        talks=entries(talks),
        education=entries(entry(escape(item["institution"]), item["date"], item["degree"]) for item in education),
        experience=entries(
            entry(f'{escape(item["company"])} <span class="role">· {escape(item["role"])}</span>',
                  item["date"], context=item.get("description"))
            for item in content("experience")
        ),
        schema=schema(site, papers, education),
    )
    if site.get("headshot"):
        page = page.replace('class="intro"', 'class="intro with-headshot"', 1)

    OUTPUT.mkdir(exist_ok=True)
    shutil.copytree(ASSETS, OUTPUT, dirs_exist_ok=True)
    (OUTPUT / "index.html").write_text(page, encoding="utf-8")
    url = escape(site["url"])
    (OUTPUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {url}sitemap.xml\n", encoding="utf-8")
    (OUTPUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f'  <url><loc>{url}</loc><lastmod>{site["updated"]}</lastmod></url>\n'
        '</urlset>\n', encoding="utf-8"
    )


if __name__ == "__main__":
    main()
