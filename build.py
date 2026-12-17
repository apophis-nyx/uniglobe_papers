
import re
from html import escape
from pathlib import Path

SITE_URL = "https://apophis-nyx.github.io/uniglobe_papers"

# Each subject: (slug, full name, short name, emoji)
# The slug must match the slug used in the PDF file names.
SEMESTERS = {
    1: [],
    2: [],
    3: [
        ("database-management-system", "Database Management System (DBMS)", "DBMS", "🗄️"),
        ("object-oriented-analysis-and-design", "Object-Oriented Analysis and Design (OOAD)", "OOAD", "🧩"),
        ("statistics-and-probability", "Statistics and Probability", "Statistics and Probability", "🎲"),
        ("principles-of-management", "Principles of Management", "Principles of Management", "📋"),
        ("internet-technology-ii", "Internet Technology II", "Internet Technology II", "🌐"),
    ],
    4: [],
    5: [],
    6: [],
    7: [],
    8: [],
}
# Example for another semester:
#   4: [("software-engineering", "Software Engineering", "Software Engineering", "🛠️")],

EXAMS = [("unit-test", "Unit Test"), ("mid-term", "Mid Term"), ("pre-board", "Pre-Board"), ("quiz", "Quiz")]
PAT = re.compile(r"^sem(\d+)-(.+)-(unit-test|mid-term|pre-board|quiz)-(\d{4})(?:-(.+))?\.pdf$")

FOOT = ('<footer><p>Made by a student, for students. This site is not run by Uniglobe College or '
        'Pokhara University, and every paper belongs to whoever wrote it. To report a mistake or ask '
        'for something to be removed, open an issue on this site&#8217;s GitHub repository.</p></footer>')


def scan_papers():
    found = {}
    for f in sorted(Path("papers").glob("*.pdf")):
        m = PAT.match(f.name)
        if not m:
            print("Skipped (name does not match the pattern):", f.name)
            continue
        sem, slug, exam, year, extra = m.groups()
        found.setdefault((int(sem), slug, exam), []).append((year, extra, f.name))
    return found


def write(path, title, desc, body, depth):
    pre = "../" * depth
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
<link rel="stylesheet" href="{pre}style.css">
</head>
<body>
<nav class="nav">
<a class="logo" href="{pre}index.html">Uniglobe Papers</a>
<ul><li><a class="on" href="{pre}index.html">Home</a></li></ul>
</nav>
<main class="page">
{body}
</main>
{FOOT}
</body>
</html>
''', encoding="utf-8")


def main():
    papers = scan_papers()
    urls = [""]

    # Home
    cards = []
    for n in range(1, 9):
        subs = SEMESTERS.get(n, [])
        if subs:
            cards.append(f'<li><div class="card"><div class="pic">📚</div><div class="body"><h3>Semester {n}</h3>'
                         f'<small>{len(subs)} subjects</small><a class="btn" href="semester-{n}/">View Papers</a></div></div></li>')
        else:
            cards.append(f'<li><div class="card soon"><div class="pic">🌱</div><div class="body"><h3>Semester {n}</h3>'
                         f'<small>Coming soon</small><span class="btn">Soon</span></div></div></li>')
    write("index.html", "Uniglobe College BCSIT Past Question Papers | Pokhara University",
          "Free internal exam papers for Uniglobe College BCSIT students under Pokhara University: unit test, mid term and pre-board papers by semester and subject.",
          f'''<section class="hero">
<div>
<h1>Uniglobe BCSIT <span>Past Papers</span></h1>
<p>Unit test, mid term and pre-board papers from Uniglobe College, collected so the next batch doesn&#8217;t have to hunt for them.</p>
<div class="btns"><a class="btn" href="#semesters">Browse Papers</a></div>
</div>
</section>
<section class="sec" id="semesters">
<h2>Semesters</h2>
<ul class="grid">
{chr(10).join(cards)}
</ul>
</section>''', 0)

    for n, subs in SEMESTERS.items():
        if not subs:
            continue
        urls.append(f"semester-{n}/")
        scards = "\n".join(
            f'<li><div class="card"><div class="pic">{e}</div><div class="body"><h3>{escape(name)}</h3>'
            f'<small>Unit test, mid term, pre-board</small><a class="btn" href="{slug}.html">View Papers</a></div></div></li>'
            for slug, name, short, e in subs)
        shorts = ", ".join(s[2] for s in subs)
        write(f"semester-{n}/index.html", f"BCSIT Semester {n} Past Papers, Uniglobe College | Pokhara University",
              f"Past internal exam papers for BCSIT Semester {n} at Uniglobe College: {shorts}.",
              f'''<p class="crumbs"><a href="../index.html">Home</a> / Semester {n}</p>
<div class="pagehead"><h1>BCSIT Semester {n} <span>Past Papers</span></h1>
<p>Internal exams at Uniglobe College. Pick a subject to see its papers.</p></div>
<section class="sec"><h2>Subjects</h2>
<ul class="grid">
{scards}
</ul></section>''', 1)

        for slug, name, short, e in subs:
            urls.append(f"semester-{n}/{slug}.html")
            blocks = ""
            for key, label in EXAMS:
                files = sorted(papers.get((n, slug, key), []), reverse=True)
                if key == "quiz" and not files:
                    continue
                if files:
                    items = ""
                    for year, extra, fn in files:
                        note = f" ({extra.replace('-', ' ')})" if extra else ""
                        items += f'<li><a href="../papers/{fn}">{label} paper, {year} batch{note} (PDF)</a></li>\n'
                else:
                    items = '<li class="empty">No paper uploaded yet.</li>\n'
                blocks += f'<li><div class="card exam"><h3>{label}</h3><ul>\n{items}</ul></div></li>\n'
            write(f"semester-{n}/{slug}.html", f"{short} Past Papers, BCSIT Semester {n} Uniglobe College | Pokhara University",
                  f"{name} past question papers for BCSIT Semester {n} at Uniglobe College, Pokhara University.",
                  f'''<p class="crumbs"><a href="../index.html">Home</a> / <a href="./">Semester {n}</a> / {escape(short)}</p>
<div class="pagehead"><h1>{escape(name)} <span>Past Papers</span></h1>
<p>BCSIT Semester {n}, Uniglobe College (Pokhara University).</p></div>
<section class="sec"><h2>Exams</h2>
<ul class="grid">
{blocks}</ul></section>''', 1)

    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sm += "".join(f"  <url><loc>{SITE_URL}/{u}</loc></url>\n" for u in urls) + "</urlset>\n"
    Path("sitemap.xml").write_text(sm, encoding="utf-8")
    Path("robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n", encoding="utf-8")
    print(f"Built {len(urls)} pages.")


main()
