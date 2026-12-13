"""ktcastlepage.py -- the page "The Castle at Rohonc": the house where the codex
was kept, the scribe of 1571, the gift of 1838, and the castle's end in 1945.

    python3 ktcastlepage.py --draft     # writes /var/www/oona13/draftrohonc/castle.html (behind the sign-in)

The words are in ktcastle_copy.json, written by an outside model (GPT) from
hand-checked notes (work/rohonc/scribe_tab_notes_20261213.txt), with two hand
fixes recorded in the file. The massacre account rests on the 2021 yearbook of
the Documentation Centre of Austrian Resistance (Kuretsidis-Haider, Garscha,
Sanwald), which is built on the trial files. The layout reuses the Voynich
page's kit (ktvoynichpage.CSS).

Pictures: the 1571 letter and enclosed page (Láng et al. 2026, CC BY-NC-ND
4.0, unaltered); the castle pictures already on the front page (public domain);
two photographs of the Kreuzstadl memorial by Haeferl, Wikimedia Commons,
CC BY-SA 4.0, credited on the page.
"""
import html
import json
import os
import shutil
import sys

import ktvoynichpage as VP

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
COPY = os.path.join(HERE, "ktcastle_copy.json")
KZ = os.path.join(ROOT, "data", "ref", "rechnitz", "img")
V = "20261213"

TITLE = "The Castle at Rohonc"
META = ("The castle that gave the Rohonc Codex its name: the Batthyány house, the frightened scribe of 1571, "
        "the library given away in 1838, and the massacre of 24-25 March 1945.")

KZ_CREDIT = "Photograph: Haeferl, Wikimedia Commons, CC BY-SA 4.0."
KZ_FILES = [("kreuzstadl2.jpg", "kreuzstadl-wide.jpg", "https://commons.wikimedia.org/wiki/File:Rechnitz_-_Kreuzstadl_-_2.jpg"),
            ("kreuzstadl7.jpg", "kreuzstadl-arch.jpg", "https://commons.wikimedia.org/wiki/File:Rechnitz_-_Kreuzstadl_-_7.jpg")]


def _e(s):
    return html.escape(s, quote=False).replace(" -- ", " &ndash; ")


def _ps(v, cls=""):
    c = f' class="{cls}"' if cls else ""
    return "".join(f"<p{c if i == 0 else ''}>{_e(p)}</p>" for i, p in enumerate(v))


PLAN = ("konyoki1883_plan.jpg", "castle-plan-1883.jpg")   # József Könyöki's plan, 1883, public domain; scan via varak.hu
# Two photographs of the castle's interior, Österreichische Bundeslichtbildstelle, printed in Dagobert Frey,
# Das Burgenland, seine Bauten und Kunstschätze (Vienna, 1929), plates 141 and 142, p. 70-71; public domain.
FREY = [("frey1929_chapel.jpg", "chapel-1929.jpg"), ("frey1929_stucco.jpg", "stucco-1929.jpg")]
FREY_URL = "https://archive.org/details/dasburgenlandsei0000dago/page/70/"


def images():
    """(source, published name) for the two Kreuzstadl photographs and Könyöki's plan."""
    out = [(os.path.join(KZ, a), b) for a, b, _ in KZ_FILES if os.path.isfile(os.path.join(KZ, a))]
    if os.path.isfile(os.path.join(KZ, PLAN[0])):
        out.append((os.path.join(KZ, PLAN[0]), PLAN[1]))
    out += [(os.path.join(KZ, x), y) for x, y in FREY if os.path.isfile(os.path.join(KZ, x))]
    return out


CSS = r"""
.ca-hero{padding:46px 0 4px}
.prose .ca-hero h1{font-size:clamp(32px,4.8vw,58px);line-height:1.05;margin:0 0 14px;max-width:940px;text-wrap:balance}
.ca-hero h1::before{content:"";display:block;width:56px;height:5px;background:#feda4a;margin:0 0 22px}
.ca-hero .dek{font-size:clamp(19px,1.9vw,22.5px);line-height:1.42;margin:0 0 26px;max-width:780px}
.ca-fig{margin:30px auto 14px;max-width:860px;padding:12px;background:#fff;border:1px solid var(--line);box-shadow:0 2px 10px rgba(0,0,0,.08);box-sizing:border-box}
.ca-fig img{display:block;width:100%;height:auto;max-height:440px;object-fit:cover;border-radius:3px;background:#15110c}
.ca-duo.inside img{height:460px;object-position:center}.vy .ca-credit,.prose .ca-credit{max-width:860px;margin:8px auto 0;text-align:center;font-size:13px;color:var(--soft)}
.ca-fig.plan{max-width:660px}.ca-fig.plan img{max-height:none;object-fit:contain;background:#fff}
.ca-fig figcaption{font-size:14px;line-height:1.45;color:var(--soft);margin-top:9px}
.ca-fig .cr{font-style:italic}
.prose .ca-fig .cr a{color:inherit}
.ca-duo{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin:26px 0 8px;align-items:start;max-width:860px;margin-left:auto;margin-right:auto}
.ca-duo figure{margin:0;padding:12px;background:#fff;border:1px solid var(--line);box-shadow:0 2px 10px rgba(0,0,0,.08)}
.ca-duo img{display:block;width:100%;height:320px;object-fit:cover;object-position:center;border-radius:3px;background:#15110c}
.ca-duo figcaption{font-size:14px;line-height:1.4;color:var(--soft);margin-top:7px}
.ca-duo figcaption b{display:block;font-family:Cinzel,serif;font-weight:400;letter-spacing:.06em;font-size:13px;color:var(--rub);text-transform:uppercase;margin-bottom:2px}

@media(max-width:700px){.ca-duo{grid-template-columns:1fr}.ca-duo img{height:auto;max-height:320px}.ca-fig img{max-height:260px}}
"""


def page(kz_base="/rohonc/img/castle"):
    """-> (body, extra_head, title, description)"""
    C = json.load(open(COPY, encoding="utf-8"))

    def card(n, key):
        return (f'<section class="vy-card ca-card" id="{key}"><p class="no">{n:02d}</p><h2>{_e(C[key + "_h"])}</h2>'
                f'{_ps(C[key], "lede")}</section>')

    def band(src, alt, cap, credit, crop=True, cls=""):
        # 2026-12-13: the full-width bands were too big to look at; a picture now sits in the text column,
        # no taller than 380px, with its caption underneath instead of laid over it.
        return (f'<figure class="ca-fig{(" " + cls) if cls else ""}"><img src="{src}" alt="{html.escape(alt)}" loading="lazy">'
                f'<figcaption>{cap} <span class="cr">{credit}</span></figcaption></figure>')

    hero = (f'<header class="ca-hero"><h1>{_e(TITLE)}</h1><p class="dek">{_e(C["dek"])}</p>'
            + band("/rohonc/img/origin/castle.webp",
                   "Old black-and-white photograph of Schloss Rechnitz, a long building with a central clock tower",
                   "Schloss Rechnitz, the Batthyány castle at Rohonc, around 1930.",
                   "Photograph, anonymous, public domain.", crop=False)
            + "</header>")

    castle = card(1, "castle") + (
        '<div class="ca-duo">'
        '<figure><img src="/rohonc/img/origin/castle-drawing.webp" alt="Old pen and wash drawing of the castle at Rechnitz and the town" loading="lazy">'
        '<figcaption><b>Long ago</b>Rechnitz, the castle and the town. An old drawing, undated, artist not recorded. '
        'Image from the Batthyány family&rsquo;s website, batthyany.at.</figcaption></figure>'
        '<figure><img src="/rohonc/img/origin/castle-air.webp" alt="Aerial photograph of Schloss Rechnitz and the town square" loading="lazy">'
        '<figcaption><b>From the air</b>The castle and the square before it, before 1945. Photograph, anonymous, public domain.</figcaption></figure></div>'
        + band(f"{kz_base}/{PLAN[1]}?v={V}",
               "Hand-drawn ground plan of the castle: wings around a large trapezoid courtyard with a well in its centre, and a scale bar",
               "The castle&rsquo;s ground plan, drawn by József Könyöki in 1883: the wings around the great courtyard, the well at its centre.",
               'Drawing, public domain; scan from <a href="https://varak.hu/latnivalo/index/45-Rohonc-Batthyany-varkastely/" rel="noopener">varak.hu</a>.', cls="plan")
        + '<div class="ca-duo inside">'
        f'<figure><img src="{kz_base}/{FREY[0][1]}?v={V}" alt="The castle chapel in 1929: a stucco barrel vault, an altar between two arched windows, statues and pews" loading="lazy">'
        '<figcaption><b>The chapel</b>The castle chapel in 1929, its stucco thought to be the work of Filiberto Lucchese.</figcaption></figure>'
        f'<figure><img src="{kz_base}/{FREY[1][1]}?v={V}" alt="Close view of a baroque stucco ceiling with shell and leaf ornament around painted panels" loading="lazy">'
        '<figcaption><b>A ceiling</b>Stucco on one of the castle&rsquo;s ceilings, 1929.</figcaption></figure></div>'
        f'<p class="vy-cap ca-credit">Both photographs: Österreichische Bundeslichtbildstelle, in Dagobert Frey, <em>Das Burgenland, seine Bauten und Kunstschätze</em> (Vienna, 1929), plates 141 and 142; public domain. '
        f'<a href="{FREY_URL}" rel="noopener">Scan, Internet Archive</a>.</p>')

    paper = '<a href="https://doi.org/10.1080/01611194.2026.2711207"><em>Cryptologia</em> (2026)</a>'
    scribe = card(2, "scribe") + (
        '<div class="ca-duo">'
        '<figure><img src="/rohonc/img/origin/leaf-1571.webp" alt="A small damaged leaf in the Rohonc script, with a framed drawing of a church and three figures" loading="lazy">'
        f'<figcaption><b>The scribe&rsquo;s hand</b>One of the four enclosed pages: the road to Emmaus. Hungarian National Archives, '
        f'MNL OL P 1314 no. 38149, p. 3. As printed in Láng, Bobory, Király and Tokai, {paper}, Figure 1, CC BY-NC-ND 4.0.</figcaption></figure>'
        '<figure><img src="/rohonc/img/origin/letter-1571.webp" alt="The steward&rsquo;s letter in sixteenth-century Hungarian, dated 28 June 1571" loading="lazy">'
        '<figcaption><b>The letter</b>Farkas Porhócs to Boldizsár Batthyány, Torony, 28 June 1571. MNL OL P 1314 no. 38149, p. 1. '
        'Same paper, Figure 5, CC BY-NC-ND 4.0.</figcaption></figure></div>')

    library = card(3, "library") + band(
        "/rohonc/img/origin/codex-facsimile-large.jpg", "A facsimile of the Rohonc Codex lying open",
        "A facsimile of the Rohonc Codex, open. The original is 12 by 10 centimetres.", "Photo Klaus Schmeh, CC0.")

    war = card(4, "war")
    kz = {b: u for _, b, u in KZ_FILES}
    massacre = card(5, "massacre") + band(
        f"{kz_base}/kreuzstadl-wide.jpg?v={V}", "The roofless stone walls of the Kreuzstadl standing in a field",
        "The Kreuzstadl at Rechnitz, where 180 Hungarian Jewish forced labourers were shot on the night of 24&ndash;25 March 1945.",
        f'<a href="{kz["kreuzstadl-wide.jpg"]}" rel="noopener">{KZ_CREDIT}</a>')
    end = card(6, "end") + band(
        f"{kz_base}/kreuzstadl-arch.jpg?v={V}", "Inside the ruined walls of the Kreuzstadl, a brick arch open onto the fields",
        "Inside the Kreuzstadl. The grave of the 180 has never been found.",
        f'<a href="{kz["kreuzstadl-arch.jpg"]}" rel="noopener">{KZ_CREDIT}</a>')

    sources = ('<section class="vy-card ca-card" id="sources"><h2>Sources</h2><ul>'
               f'<li>Benedek Láng, Dóra Bobory, Levente Zoltán Király and Gábor Tokai, &ldquo;New evidence on the Rohonc Codex: '
               f'authorship, provenance, and script continuity&rdquo;, {paper}.</li>'
               '<li>Claudia Kuretsidis-Haider, Winfried R. Garscha and Siegfried Sanwald, in Christine Schindler (ed.), '
               '<em>Verfolgung und Ahndung</em>, Documentation Centre of Austrian Resistance, Yearbook 2021, pp. 28&ndash;33 '
               '(<a href="https://www.doew.at/cms/download/7ov7g/jb_2021_garscha_kuretsidis_sanwald_web.pdf" rel="noopener">PDF</a>).</li>'
               '<li>Verein RE.F.U.G.I.U.S., <a href="https://www.kreuzstadl.net/taeter_long.html" rel="noopener">the trials</a>, kreuzstadl.net.</li>'
               '<li><a href="https://en.wikipedia.org/wiki/Schloss_Rechnitz" rel="noopener">Schloss Rechnitz</a> and '
               '<a href="https://en.wikipedia.org/wiki/Rechnitz" rel="noopener">Rechnitz</a>, Wikipedia, for the castle&rsquo;s history.</li>'
               '</ul><p class="vy-cap">The text of this page was written by an outside model (GPT) from notes checked against these sources.</p></section>')

    cta = ('<section class="vy-cta"><h2>The book that carries its name</h2>'
           '<p>The codex left Rohonc in 1838. It can be read here in full, every folio beside its page of the manuscript.</p>'
           '<a class="go" href="/rohonc/read.html">Read the Rohonc Codex</a><a class="go alt" href="/rohonc/">Overview</a></section>')

    body = '<div class="vy">' + hero + castle + scribe + library + war + massacre + end + sources + cta + "</div>"
    head = f"<style>{VP.CSS}{CSS}</style>"
    return body, head, TITLE, META


def draft():
    """Write the page, with the site's own shell, behind the sign-in at /draftrohonc/castle.html."""
    import ktsite
    out = "/var/www/oona13/draftrohonc"
    body, head, title, desc = page("/draftrohonc/img/castle")
    open(os.path.join(out, "castle.html"), "w", encoding="utf-8").write(
        ktsite.shell("castle", title, desc, body, extra_head=head + '<meta name="robots" content="noindex,nofollow">', title_full=title))
    from PIL import Image
    live = os.path.join(out, "img", "castle")
    os.makedirs(live, exist_ok=True)
    for src, name in images():
        Image.open(src).convert("RGB").save(os.path.join(live, name), quality=84, optimize=True)
    print("wrote", os.path.join(out, "castle.html"))


if __name__ == "__main__":
    if "--draft" in sys.argv:
        draft()
    else:
        print(__doc__)
