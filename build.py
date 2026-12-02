"""Assemble provecx.ca static pages from shared header/footer. Output is plain HTML in public/."""
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / "pages"
OUT = ROOT / "public"
SITE = "https://provecx.ca"

NAV = [("index.html", "Home"), ("commissioning.html", "Commissioning"), ("approach.html", "Approach"), ("about.html", "About")]


def header(current):
    links = "\n".join(
        f'        <a href="/{"" if href == "index.html" else href.replace(".html", "")}"{" aria-current=\"page\"" if href == current else ""}>{label}</a>'
        for href, label in NAV
    )
    return f"""  <a class="skip" href="#main">Skip to content</a>
  <header class="site-header">
    <div class="wrap">
      <a class="brand" href="/" aria-label="PROVE Commissioning home"><img src="/img/prove-logo.svg" alt="PROVE Commissioning" width="748" height="234"></a>
      <button class="menu-toggle" aria-label="Open menu" aria-expanded="false" aria-controls="nav"><span></span><span></span><span></span></button>
      <nav class="nav" id="nav" aria-label="Main">
{links}
        <a class="btn" href="/contact"{" aria-current=\"page\"" if current == "contact.html" else ""}>Contact us</a>
      </nav>
    </div>
  </header>
"""


FOOTER = """  <footer class="site-footer">
    <div class="wrap">
      <div class="top">
        <div>
          <img src="/img/prove-logo-white.svg" alt="PROVE Commissioning" width="748" height="234">
          <p>Independent commissioning for new buildings in British Columbia. Measured performance. Clear evidence.</p>
        </div>
        <div>
          <h4>Explore</h4>
          <ul>
            <li><a href="/commissioning">Commissioning services</a></li>
            <li><a href="/approach">Our approach</a></li>
            <li><a href="/about">About</a></li>
            <li><a href="/contact">Contact</a></li>
          </ul>
        </div>
        <div>
          <h4>Contact</h4>
          <ul>
            <li><a href="mailto:info@provecx.ca">info@provecx.ca</a></li>
            <li>British Columbia, Canada</li>
          </ul>
        </div>
      </div>
      <div class="bottom">
        <span>&copy; <span data-year>2026</span> PROVE Commissioning Ltd. All rights reserved.</span>
        <span>provecx.ca</span>
      </div>
    </div>
  </footer>
  <script src="/js/site.js" defer></script>
"""


def page(fname, title, desc, body):
    path = "" if fname == "index.html" else fname.replace(".html", "")
    canonical = f"{SITE}/{path}"
    return f"""<!DOCTYPE html>
<html lang="en-CA">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <link rel="canonical" href="{canonical}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{SITE}/img/og-image.png">
  <meta name="theme-color" content="#260C46">{'\n  <meta name="robots" content="noindex, nofollow">' if fname in ("admin.html", "404.html") else ""}
  <link rel="icon" href="/img/favicon.svg" type="image/svg+xml">
  <link rel="icon" href="/img/favicon-32.png" sizes="32x32" type="image/png">
  <link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700;800&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/css/site.css">
  <script>document.documentElement.classList.add('js')</script>
</head>
<body>
{header(fname)}
  <main id="main">
{body}
  </main>
{FOOTER}</body>
</html>
"""


PAGES = {
    "index.html": ("PROVE Commissioning | Independent building commissioning in BC",
                   "PROVE Commissioning provides independent commissioning for new buildings in British Columbia, from design review through functional testing, handover and warranty."),
    "commissioning.html": ("Commissioning services | PROVE Commissioning",
                           "New-building commissioning from design review and commissioning planning through readiness checks, functional performance testing, deficiency management and closeout."),
    "approach.html": ("Our approach | PROVE Commissioning",
                      "How PROVE Commissioning works: defined criteria, witnessed testing, recorded evidence and clear reporting of exceptions and limitations."),
    "about.html": ("About | PROVE Commissioning",
                   "About PROVE Commissioning, an independent commissioning provider for new buildings in British Columbia."),
    "contact.html": ("Contact | PROVE Commissioning",
                     "Contact PROVE Commissioning about commissioning for your new building project. Email info@provecx.ca."),
    "admin.html": ("Customer requests | PROVE Commissioning", "Internal."),
    "404.html": ("Page not found | PROVE Commissioning", "The page you were looking for could not be found."),
}

if __name__ == "__main__":
    for fname, (title, desc) in PAGES.items():
        body = (SRC / fname).read_text(encoding="utf-8")
        (OUT / fname).write_text(page(fname, title, desc, body), encoding="utf-8")
    urls = [p for p in PAGES if p not in ("404.html", "admin.html")]
    sm = "\n".join(f"  <url><loc>{SITE}/{'' if u == 'index.html' else u.replace('.html', '')}</loc></url>" for u in urls)
    (OUT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{sm}\n</urlset>\n')
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nDisallow: /admin\nDisallow: /api/\nSitemap: {SITE}/sitemap.xml\n")
    print("built", len(PAGES), "pages")
