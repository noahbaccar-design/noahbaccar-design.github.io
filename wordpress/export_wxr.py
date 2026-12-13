"""Assemble les pages et articles d'une version (xp ou pro) en un fichier d'import WordPress (WXR) unique.
Les images hébergées sur GitHub Pages sont ajoutées comme pièces jointes : l'importeur les copie dans la
médiathèque WordPress et remplace leurs adresses dans les pages.
Usage : python3 wordpress/export_wxr.py xp   (ou pro)"""
import re
import sys
from pathlib import Path
from xml.sax.saxutils import escape

sys.path.insert(0, str(Path(__file__).resolve().parent))
from blocs import BASE  # noqa: E402

VERSION = sys.argv[1]
DOSSIER = Path(__file__).parent / VERSION
DATE = "2026-12-13 12:00:00"

# fichier, titre, slug, id parent (0 = aucun)
PAGES = [
    (1, "01-bureau", "Accueil", "bureau", 0),
    (2, "02-ma-video", "Ma vidéo", "ma-video", 0),
    (3, "03-a-propos", "À propos", "a-propos", 0),
    (4, "04-centres-interet", "Centres d'intérêt", "centres-interet", 3),
    (5, "05-projet-pro", "Projet professionnel", "projet-pro", 3),
    (6, "06-english", "English version", "english", 3),
    (7, "07-experiences", "Expériences", "experiences", 0),
    (8, "08-projet-portfolio", "Projet : mon portfolio", "projet-portfolio", 7),
    (9, "09-projet-rendu-3d", "Projet : rendu 3D", "projet-rendu-3d", 7),
    (10, "10-competences", "Compétences", "competences", 0),
    (11, "11-blog", "Blog", "blog", 0),
    (12, "12-contact", "Contact", "contact", 0),
]

# id, fichier, titre, slug, (slug catégorie, nom), [(slug étiquette, nom)], image mise en avant
ARTICLES = [
    (21, "article-1-portfolio-xp", "Mon portfolio façon Windows XP : comment je l'ai construit", "portfolio-windows-xp",
     ("projets-web", "Projets web"), [("html", "HTML"), ("css", "CSS"), ("javascript", "JavaScript"), ("github-pages", "GitHub Pages")], "capture-bureau.jpg"),
    (22, "article-2-intro-3d", "De la 3D à l'écran : l'intro de mon site", "intro-3d",
     ("creation-3d", "Création 3D"), [("3d", "3D"), ("rendu", "rendu"), ("animation", "animation")], "intro.jpg"),
]


def cdata(texte):
    return "<![CDATA[" + texte.replace("]]>", "]]]]><![CDATA[>") + "]]>"


def postmeta(cle, valeur):
    return f"""
    <wp:postmeta>
      <wp:meta_key>{cdata(cle)}</wp:meta_key>
      <wp:meta_value>{cdata(str(valeur))}</wp:meta_value>
    </wp:postmeta>"""


def item(post_id, titre, slug, contenu, type_, parent=0, ordre=0, termes="", meta="", piece_jointe=""):
    return f"""
  <item>
    <title>{escape(titre)}</title>
    <dc:creator>{cdata("admin")}</dc:creator>
    <content:encoded>{cdata(contenu)}</content:encoded>
    <excerpt:encoded>{cdata("")}</excerpt:encoded>
    <wp:post_id>{post_id}</wp:post_id>
    <wp:post_date>{cdata(DATE)}</wp:post_date>
    <wp:post_date_gmt>{cdata(DATE)}</wp:post_date_gmt>
    <wp:comment_status>{cdata("closed" if type_ == "page" else "open")}</wp:comment_status>
    <wp:ping_status>{cdata("closed")}</wp:ping_status>
    <wp:post_name>{cdata(slug)}</wp:post_name>
    <wp:status>{cdata("publish")}</wp:status>
    <wp:post_parent>{parent}</wp:post_parent>
    <wp:menu_order>{ordre}</wp:menu_order>
    <wp:post_type>{cdata(type_)}</wp:post_type>
    <wp:post_password>{cdata("")}</wp:post_password>
    <wp:is_sticky>0</wp:is_sticky>{piece_jointe}{termes}{meta}
  </item>"""


contenus = {f: (DOSSIER / "pages" / f"{f}.html").read_text(encoding="utf-8") for _, f, *_ in PAGES}
contenus |= {f: (DOSSIER / "articles" / f"{f}.html").read_text(encoding="utf-8") for _, f, *_ in ARTICLES}

# Toutes les images de GitHub Pages utilisées, plus les images mises en avant
images = sorted(set(re.findall(re.escape(BASE) + r"/assets/[\w/.-]+\.(?:jpg|png)", "".join(contenus.values())))
                | {f"{BASE}/assets/web/{a[6]}" for a in ARTICLES})
ID_IMAGE = {url: 100 + i for i, url in enumerate(images)}

items = []
for url, post_id in ID_IMAGE.items():
    nom = url.rsplit("/", 1)[1]
    items.append(item(post_id, nom.rsplit(".", 1)[0], nom.rsplit(".", 1)[0], "", "attachment",
                      piece_jointe=f"\n    <wp:attachment_url>{cdata(url)}</wp:attachment_url>"))

for post_id, fichier, titre, slug, parent in PAGES:
    items.append(item(post_id, titre, slug, contenus[fichier], "page", parent, post_id,
                      meta=postmeta("_wp_page_template", "page-no-title")))

categories, etiquettes = {}, {}
for post_id, fichier, titre, slug, (cat_slug, cat_nom), tags, une in ARTICLES:
    contenu = contenus[fichier]
    categories[cat_slug] = cat_nom
    termes = f'\n    <category domain="category" nicename="{cat_slug}">{cdata(cat_nom)}</category>'
    for tag_slug, tag_nom in tags:
        etiquettes[tag_slug] = tag_nom
        termes += f'\n    <category domain="post_tag" nicename="{tag_slug}">{cdata(tag_nom)}</category>'
    items.append(item(post_id, titre, slug, contenu, "post", termes=termes,
                      meta=postmeta("_thumbnail_id", ID_IMAGE[f"{BASE}/assets/web/{une}"])))

termes_globaux = "".join(
    f"\n  <wp:category><wp:category_nicename>{cdata(s)}</wp:category_nicename><wp:category_parent>{cdata('')}</wp:category_parent>"
    f"<wp:cat_name>{cdata(n)}</wp:cat_name></wp:category>" for s, n in categories.items()) + "".join(
    f"\n  <wp:tag><wp:tag_slug>{cdata(s)}</wp:tag_slug><wp:tag_name>{cdata(n)}</wp:tag_name></wp:tag>" for s, n in etiquettes.items())

xml = f"""<?xml version="1.0" encoding="UTF-8" ?>
<rss version="2.0"
  xmlns:excerpt="http://wordpress.org/export/1.2/excerpt/"
  xmlns:content="http://purl.org/rss/1.0/modules/content/"
  xmlns:wfw="http://wellformedweb.org/CommentAPI/"
  xmlns:dc="http://purl.org/dc/elements/1.1/"
  xmlns:wp="http://wordpress.org/export/1.2/">
<channel>
  <title>Noah Baccar</title>
  <link>https://noahbaccar.wordpress.com</link>
  <description>Portfolio de Noah Baccar, BUT R&amp;T</description>
  <language>fr-FR</language>
  <wp:wxr_version>1.2</wp:wxr_version>
  <wp:base_site_url>https://wordpress.com</wp:base_site_url>
  <wp:base_blog_url>https://noahbaccar.wordpress.com</wp:base_blog_url>
  <wp:author><wp:author_id>1</wp:author_id><wp:author_login>{cdata("admin")}</wp:author_login><wp:author_display_name>{cdata("Noah Baccar")}</wp:author_display_name></wp:author>{termes_globaux}
{"".join(items)}
</channel>
</rss>
"""
sortie = DOSSIER / f"import-{VERSION}.xml"
sortie.write_text(xml, encoding="utf-8")
print(f"{len(PAGES)} pages, {len(ARTICLES)} articles, {len(images)} images -> {sortie.relative_to(DOSSIER.parent.parent)}")
