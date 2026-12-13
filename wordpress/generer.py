"""Génère le balisage de blocs WordPress (Gutenberg) des pages et articles du site de Noah."""
import json
import sys
from pathlib import Path

SORTIE = Path(sys.argv[1])
BASE = "https://noahbaccar-design.github.io"  # adresse GitHub Pages de Noah
IMG = f"{BASE}/assets/web"
ICO = f"{BASE}/assets/icones-xp"
VERT_DEMARRER = "linear-gradient(180deg,#3c8f3c 0%,#66c266 8%,#42a442 20%,#3c9c3c 50%,#2f7d2f 100%)"
BLEU_TITRE = "linear-gradient(180deg,#0997ff 0%,#0053ee 8%,#0050ee 40%,#0066ff 88%,#005bff 95%,#003dd7 100%)"
BLEU_BARRE = "linear-gradient(180deg,#3168d5 0%,#4993e6 6%,#2157d7 15%,#245ddb 85%,#1941a5 100%)"


def attrs_json(attrs):
    if not attrs:
        return ""
    return " " + json.dumps(attrs, ensure_ascii=False, separators=(",", ":"))


def styles_couleur(style, classes, css):
    """Traduit l'objet style WordPress (couleurs, bordure, espacement) en classes + CSS inline."""
    couleur = style.get("color", {})
    if "text" in couleur:
        classes.append("has-text-color")
        css.append(f"color:{couleur['text']}")
    if "background" in couleur:
        classes.append("has-background")
        css.append(f"background-color:{couleur['background']}")
    if "gradient" in couleur:
        classes.append("has-background")
        css.append(f"background:{couleur['gradient']}")
    if style.get("elements", {}).get("link"):
        classes.append("has-link-color")
    bordure = style.get("border", {})
    if "color" in bordure:
        classes.append("has-border-color")
        css.append(f"border-color:{bordure['color']}")
    if "width" in bordure:
        css.append(f"border-width:{bordure['width']}")
    if "style" in bordure:
        css.append(f"border-style:{bordure['style']}")
    rayon = bordure.get("radius")
    if isinstance(rayon, str):
        css.append(f"border-radius:{rayon}")
    elif isinstance(rayon, dict):
        for cle, prop in (("topLeft", "top-left"), ("topRight", "top-right"), ("bottomLeft", "bottom-left"), ("bottomRight", "bottom-right")):
            if cle in rayon:
                css.append(f"border-{prop}-radius:{rayon[cle]}")
    padding = style.get("spacing", {}).get("padding", {})
    for cote in ("top", "right", "bottom", "left"):
        if cote in padding:
            css.append(f"padding-{cote}:{padding[cote]}")
    typo = style.get("typography", {})
    if "fontSize" in typo:
        css.append(f"font-size:{typo['fontSize']}")
    if "fontStyle" in typo:
        css.append(f"font-style:{typo['fontStyle']}")
    if "fontWeight" in typo:
        css.append(f"font-weight:{typo['fontWeight']}")
    if "lineHeight" in typo:
        css.append(f"line-height:{typo['lineHeight']}")
    dim = style.get("dimensions", {})
    if "minHeight" in dim:
        css.append(f"min-height:{dim['minHeight']}")


def balise(nom, attrs, ouverture, fin, interieur=""):
    return f"<!-- wp:{nom}{attrs_json(attrs)} -->\n{ouverture}{interieur}{fin}\n<!-- /wp:{nom} -->"


def ouvrir(tag, classes, css, extra=""):
    c = f' class="{" ".join(classes)}"' if classes else ""
    s = f' style="{";".join(css)}"' if css else ""
    return f"<{tag}{c}{s}{extra}>"


def paragraphe(html, align=None, style=None):
    attrs, classes, css = {}, [], []
    if align:
        attrs["align"] = align
        classes.append(f"has-text-align-{align}")
    if style:
        attrs["style"] = style
        styles_couleur(style, classes, css)
    return balise("paragraph", attrs, ouvrir("p", classes, css), "</p>", html)


def titre(html, niveau=2, style=None):
    attrs, classes, css = {}, ["wp-block-heading"], []
    if niveau != 2:
        attrs["level"] = niveau
    if style:
        attrs["style"] = style
        styles_couleur(style, classes, css)
    return balise("heading", attrs, ouvrir(f"h{niveau}", classes, css), f"</h{niveau}>", html)


def liste(elements):
    items = "\n".join(f"<!-- wp:list-item -->\n<li>{e}</li>\n<!-- /wp:list-item -->" for e in elements)
    return f"<!-- wp:list -->\n<ul class=\"wp-block-list\">{items}</ul>\n<!-- /wp:list -->"


def groupe(blocs, layout=None, style=None, extra_attrs=None):
    attrs, classes, css = {}, ["wp-block-group"], []
    if style:
        attrs["style"] = style
        styles_couleur(style, classes, css)
    if extra_attrs:
        attrs.update(extra_attrs)
    attrs["layout"] = layout or {"type": "constrained"}
    return balise("group", attrs, ouvrir("div", classes, css), "</div>", "\n" + "\n\n".join(blocs) + "\n")


def image(src, alt="", lien=None, largeur=None, align=None, taille="large"):
    attrs, classes = {}, ["wp-block-image", f"size-{taille}"]
    if largeur:
        attrs["width"] = largeur
        attrs["height"] = largeur
        classes.append("is-resized")
    attrs["sizeSlug"] = taille
    attrs["linkDestination"] = "custom" if lien else "none"
    if align:
        attrs["align"] = align
        classes.insert(1, f"align{align}")
    style_img = f' style="width:{largeur};height:{largeur}"' if largeur else ""
    img = f'<img src="{src}" alt="{alt}"{style_img}/>'
    if lien:
        cible = ' target="_blank" rel="noreferrer noopener"' if lien.startswith("http") else ""
        if cible:
            attrs["linkTarget"] = "_blank"
            attrs["rel"] = "noreferrer noopener"
        img = f'<a href="{lien}"{cible}>{img}</a>'
    return balise("image", attrs, f'<figure class="{" ".join(classes)}">', "</figure>", img)


def galerie(sources):
    images = "\n".join(image(s, taille="large") for s in sources)
    return (f'<!-- wp:gallery {{"linkTo":"none"}} -->\n<figure class="wp-block-gallery has-nested-images columns-default is-cropped">'
            f"{images}</figure>\n<!-- /wp:gallery -->")


def bouton(texte, lien, fond="#ffffff", couleur="#000000", bordure="#003c74"):
    style = {"color": {"background": fond, "text": couleur}, "border": {"radius": "3px", "width": "1px", "color": bordure},
             "spacing": {"padding": {"top": "4px", "bottom": "4px", "left": "14px", "right": "14px"}},
             "typography": {"fontSize": "13px"}}
    classes, css = ["wp-block-button__link"], []
    styles_couleur(style, classes, css)
    classes.append("wp-element-button")
    bouton_html = balise("button", {"style": style}, '<div class="wp-block-button">', "</div>",
                         f'{ouvrir("a", classes, css, f" href={json.dumps(lien)}")}{texte}</a>')
    return f"<!-- wp:buttons -->\n<div class=\"wp-block-buttons\">{bouton_html}</div>\n<!-- /wp:buttons -->"


def youtube(url):
    return (f'<!-- wp:embed {{"url":"{url}","type":"video","providerNameSlug":"youtube","responsive":true,'
            f'"className":"wp-embed-aspect-16-9 wp-has-aspect-ratio"}} -->\n'
            f'<figure class="wp-block-embed is-type-video is-provider-youtube wp-block-embed-youtube wp-embed-aspect-16-9 wp-has-aspect-ratio">'
            f'<div class="wp-block-embed__wrapper">\n{url}\n</div></figure>\n<!-- /wp:embed -->')


def fichier(url, nom):
    return (f'<!-- wp:file {{"href":"{url}","displayPreview":false}} -->\n'
            f'<div class="wp-block-file"><a href="{url}">{nom}</a><a href="{url}" class="wp-block-file__button wp-element-button" download>Télécharger</a></div>\n'
            f"<!-- /wp:file -->")


def reseaux():
    return ('<!-- wp:social-links {"iconColor":"white","iconColorValue":"#ffffff","className":"is-style-logos-only"} -->\n'
            '<ul class="wp-block-social-links has-icon-color is-style-logos-only">'
            '<!-- wp:social-link {"url":"https://www.linkedin.com/in/TON-PROFIL","service":"linkedin"} /-->'
            '<!-- wp:social-link {"url":"https://github.com/noahbaccar-design","service":"github"} /-->'
            '<!-- wp:social-link {"url":"mailto:TON-ADRESSE@exemple.fr","service":"mail"} /-->'
            '<!-- wp:social-link {"url":"https://www.youtube.com/@TA-CHAINE","service":"youtube"} /-->'
            "</ul>\n<!-- /wp:social-links -->")


def a_completer(texte):
    """Texte provisoire en rouge, à remplacer par Noah."""
    return f'<mark style="background-color:rgba(0,0,0,0);color:#b3261e" class="has-inline-color"><em>{texte}</em></mark>'


def fenetre(titre_fenetre, icone, menus, blocs, retour="/"):
    """Une fenêtre Windows XP : barre de titre bleue, bouton ✕ qui ramène au bureau, barre de menus, contenu blanc."""
    barre_titre = groupe([
        paragraphe(f'<img class="wp-image-0" style="width:16px" src="{icone}" alt=""> {titre_fenetre}',
                   style={"color": {"text": "#ffffff"}, "typography": {"fontSize": "14px", "fontWeight": "700"}}),
        "<!-- wp:buttons -->\n<div class=\"wp-block-buttons\">"
        + balise("button", {"style": {"color": {"background": "#d8462a", "text": "#ffffff"}, "border": {"radius": "3px", "width": "1px", "color": "#ffffff"},
                                      "spacing": {"padding": {"top": "0px", "bottom": "0px", "left": "7px", "right": "7px"}},
                                      "typography": {"fontSize": "13px", "fontWeight": "700"}}},
                 '<div class="wp-block-button">', "</div>",
                 f'<a class="wp-block-button__link has-text-color has-background has-border-color wp-element-button" href="{retour}" '
                 'style="border-color:#ffffff;border-width:1px;border-radius:3px;color:#ffffff;background-color:#d8462a;padding-top:0px;padding-right:7px;padding-bottom:0px;padding-left:7px;font-size:13px;font-weight:700">✕</a>')
        + "</div>\n<!-- /wp:buttons -->",
    ], layout={"type": "flex", "flexWrap": "nowrap", "justifyContent": "space-between"},
        style={"color": {"gradient": BLEU_TITRE}, "border": {"radius": {"topLeft": "7px", "topRight": "7px"}},
               "spacing": {"padding": {"top": "4px", "bottom": "4px", "left": "8px", "right": "6px"}}})

    barre_menus = paragraphe("&nbsp;&nbsp;&nbsp;".join(menus), style={"color": {"text": "#000000"}, "typography": {"fontSize": "12px"}})

    contenu = groupe(blocs, style={"color": {"background": "#ffffff", "text": "#000000"}, "border": {"color": "#7f9db9", "width": "1px"},
                                   "spacing": {"padding": {"top": "16px", "bottom": "16px", "left": "20px", "right": "20px"}}},
                     layout={"type": "default"})

    corps = groupe([barre_menus, contenu], style={"spacing": {"padding": {"top": "2px", "bottom": "4px", "left": "4px", "right": "4px"}}},
                   layout={"type": "default"})

    return groupe([barre_titre, corps],
                  style={"color": {"background": "#ece9d8"}, "border": {"color": "#0831d9", "width": "3px", "radius": {"topLeft": "9px", "topRight": "9px"}},
                         "spacing": {"padding": {"top": "0px", "bottom": "0px", "left": "0px", "right": "0px"}}},
                  layout={"type": "default"})


def bureau_fond(blocs, position="center center", largeur="820px"):
    """Fond d'écran Bliss en bloc Cover pleine largeur."""
    attrs = {"url": f"{IMG}/bliss.jpg", "dimRatio": 0, "minHeight": 100, "minHeightUnit": "vh", "isDark": False,
             "align": "full", "layout": {"type": "constrained", "contentSize": largeur, "wideSize": "1200px"}}
    classes = ["wp-block-cover", "alignfull", "is-light"]
    if position != "center center":
        attrs["contentPosition"] = position
        classes.append(f"has-custom-content-position is-position-{position.replace(' ', '-')}")
    ouverture = (f'<div class="{" ".join(classes)}" style="min-height:100vh">'
                 '<span aria-hidden="true" class="wp-block-cover__background has-background-dim-0 has-background-dim"></span>'
                 f'<img class="wp-block-cover__image-background" alt="" src="{IMG}/bliss.jpg" data-object-fit="cover"/>'
                 '<div class="wp-block-cover__inner-container">')
    return balise("cover", attrs, ouverture, "</div></div>", "\n" + "\n\n".join(blocs) + "\n")


def page_fenetre(*args, largeur="760px", **kwargs):
    return bureau_fond([fenetre(*args, **kwargs)], largeur=largeur)


MENU_BLOC_NOTES = ["Fichier", "Edition", "Format", "Affichage", "?"]
MENU_EXPLORATEUR = ["Fichier", "Edition", "Affichage", "Favoris", "Outils", "?"]
MENU_WORDPAD = ["Fichier", "Edition", "Affichage", "Insertion", "Format", "?"]
MENU_LECTEUR = ["Fichier", "Affichage", "Lecture", "Outils", "?"]


# ===================== Page d'accueil : le bureau =====================
def icone_bureau(src, texte, lien):
    return groupe([
        image(src, lien=lien, largeur="40px", align="center", taille="full"),
        paragraphe(f'<a href="{lien}">{texte}</a>', align="center",
                   style={"elements": {"link": {"color": {"text": "#ffffff"}}}, "color": {"text": "#ffffff"}, "typography": {"fontSize": "12px"}}),
    ], layout={"type": "flex", "orientation": "vertical", "justifyContent": "center"},
        style={"spacing": {"padding": {"top": "4px", "bottom": "4px", "left": "4px", "right": "4px"}}})


ICONES = [
    ("video.png", "MA_VIDÉO", "/ma-video/"),
    ("cv.png", "MON CV", "/a-propos/"),
    ("dossier.png", "Mes projets", "/experiences/"),
    ("competences.png", "Compétences", "/competences/"),
    ("interets.png", "Centres d'intérêt", "/a-propos/centres-interet/"),
    ("projet-pro.png", "Projet pro", "/a-propos/projet-pro/"),
    ("navigateur.png", "Mon blog", "/blog/"),
    ("mail.png", "Contact", "/contact/"),
    ("english.png", "English version", "/a-propos/english/"),
]

menu_demarrer = (
    '<!-- wp:details {"style":{"color":{"background":"#3c9c3c","text":"#ffffff"},"border":{"radius":{"topRight":"10px","bottomRight":"10px"}},'
    '"spacing":{"padding":{"top":"4px","bottom":"4px","left":"12px","right":"16px"}},"typography":{"fontSize":"16px","fontStyle":"italic","fontWeight":"700"}}} -->\n'
    '<details class="wp-block-details has-text-color has-background" style="border-top-right-radius:10px;border-bottom-right-radius:10px;'
    'color:#ffffff;background-color:#3c9c3c;padding-top:4px;padding-right:16px;padding-bottom:4px;padding-left:12px;font-size:16px;font-style:italic;font-weight:700">'
    "<summary>démarrer</summary>"
    + groupe([
        paragraphe("Noah Baccar", style={"color": {"gradient": BLEU_TITRE, "text": "#ffffff"}, "typography": {"fontSize": "16px", "fontWeight": "700"},
                                         "spacing": {"padding": {"top": "8px", "bottom": "8px", "left": "10px", "right": "10px"}}}),
        '<!-- wp:page-list /-->',
        paragraphe("<strong>Articles récents</strong>", style={"typography": {"fontSize": "13px"}}),
        '<!-- wp:latest-posts {"postsToShow":3} /-->',
        reseaux().replace('"iconColor":"white","iconColorValue":"#ffffff",', "").replace(" has-icon-color", ""),
    ], style={"color": {"background": "#ffffff", "text": "#000000"}, "border": {"color": "#0831d9", "width": "2px"},
              "typography": {"fontSize": "13px", "fontStyle": "normal", "fontWeight": "400"},
              "spacing": {"padding": {"top": "0px", "bottom": "10px", "left": "0px", "right": "0px"}}})
    + "</details>\n<!-- /wp:details -->"
)

barre_taches = groupe([menu_demarrer, reseaux()], layout={"type": "flex", "flexWrap": "wrap", "justifyContent": "space-between", "verticalAlignment": "top"},
                      style={"color": {"gradient": BLEU_BARRE}, "spacing": {"padding": {"top": "3px", "bottom": "3px", "left": "0px", "right": "10px"}}},
                      extra_attrs={"align": "full"})
# Un groupe "align full" doit porter la classe alignfull
barre_taches = barre_taches.replace('<div class="wp-block-group has-background"', '<div class="wp-block-group alignfull has-background"', 1)

grille_icones = groupe([icone_bureau(f"{ICO}/{f}", t, l) for f, t, l in ICONES],
                       layout={"type": "flex", "flexWrap": "wrap", "justifyContent": "left"},
                       extra_attrs={"align": "wide"})
grille_icones = grille_icones.replace('<div class="wp-block-group">', '<div class="wp-block-group alignwide">', 1)

PAGES = {}
PAGES["01-bureau"] = bureau_fond([
    grille_icones,
    '<!-- wp:spacer {"height":"35vh"} -->\n<div style="height:35vh" aria-hidden="true" class="wp-block-spacer"></div>\n<!-- /wp:spacer -->',
    barre_taches,
], position="top left", largeur="1200px")

# ===================== Pages fenêtres =====================
PAGES["02-ma-video"] = page_fenetre("MA_VIDÉO - Lecteur Windows Media", f"{ICO}/video.png", MENU_LECTEUR, [
    youtube("https://www.youtube.com/watch?v=VIDEO_ID"),
    paragraphe("Ma vidéo de présentation : qui je suis, mon parcours et ce que je recherche."),
])

PAGES["03-a-propos"] = page_fenetre("MON CV.rtf - WordPad", f"{ICO}/cv.png", MENU_WORDPAD, [
    titre("Noah Baccar"),
    paragraphe("Étudiant en 1<sup>re</sup> année de BUT Réseaux et Télécommunications à l'IUT de Créteil-Vitry (UPEC)."),
    titre("Formation", 3),
    liste(["<strong>2026-2027</strong> : BUT R&amp;T, IUT de Créteil-Vitry",
           f"<strong>2026</strong> : Baccalauréat {a_completer('[spécialités, mention]')}"]),
    titre("Expériences", 3),
    liste([a_completer("[Stage, job, bénévolat : dates, lieu, missions]")]),
    titre("Mon CV complet", 3),
    fichier(f"{BASE}/assets/cv-noah-baccar.pdf", "CV Noah Baccar (PDF)"),
    titre("En savoir plus", 3),
    liste(['<a href="/a-propos/centres-interet/">Mes centres d\'intérêt</a>',
           '<a href="/a-propos/projet-pro/">Mon projet professionnel</a>',
           '<a href="/a-propos/english/">English version</a>']),
])

PAGES["04-centres-interet"] = page_fenetre("centres_interet.txt - Bloc-notes", f"{ICO}/interets.png", MENU_BLOC_NOTES, [
    titre("Centres d'intérêt", 3),
    liste([a_completer("[Centre d'intérêt 1 : ce que tu fais et ce que ça t'apporte]"),
           a_completer("[Centre d'intérêt 2]")]),
], retour="/a-propos/")

PAGES["05-projet-pro"] = page_fenetre("projet_pro.txt - Bloc-notes", f"{ICO}/projet-pro.png", MENU_BLOC_NOTES, [
    titre("Projet professionnel", 3),
    paragraphe(a_completer("[Pourquoi R&amp;T, quel métier tu vises, quel stage ou alternance tu cherches.]")),
], retour="/a-propos/")

PAGES["06-english"] = page_fenetre("about_me.txt - Notepad", f"{ICO}/english.png", ["File", "Edit", "Format", "View", "Help"], [
    titre("About me", 3),
    paragraphe("Hi, I'm Noah Baccar, a first-year student in Networks and Telecommunications (BUT R&amp;T) at the IUT of Créteil-Vitry, near Paris."),
    paragraphe(a_completer("[What you enjoy, your main skills, the internship or work-study you are looking for.]")),
    titre("Skills", 3),
    liste(["HTML, CSS, JavaScript", "Git and GitHub", a_completer("[Networking skills: IP addressing, switches, routers…]")]),
], retour="/a-propos/")

PAGES["07-experiences"] = page_fenetre("Mes projets", f"{ICO}/dossier.png", MENU_EXPLORATEUR, [
    paragraphe("Adresse : C:\\Documents and Settings\\Noah\\Mes projets", style={"typography": {"fontSize": "12px"}}),
    groupe([
        icone_bureau(f"{ICO}/projet-site.png", "Ce site", "/experiences/projet-portfolio/").replace("#ffffff", "#000000"),
        icone_bureau(f"{ICO}/projet-3d.png", "Rendu 3D", "/experiences/projet-rendu-3d/").replace("#ffffff", "#000000"),
    ], layout={"type": "flex", "flexWrap": "wrap"}),
    paragraphe("Clique sur un projet pour l'ouvrir.", style={"typography": {"fontSize": "12px"}}),
])

PAGES["08-projet-portfolio"] = page_fenetre("ce_site.txt - Bloc-notes", f"{ICO}/projet-site.png", MENU_BLOC_NOTES, [
    titre("Projet : mon portfolio façon Windows XP", 3),
    paragraphe("Site en HTML, CSS et JavaScript hébergé sur GitHub Pages. L'intro enchaîne une image et deux vidéos que j'ai réalisées en 3D, "
               "puis on arrive sur un bureau Windows XP : fenêtres déplaçables, menu Démarrer, version anglaise."),
    paragraphe("<strong>Compétences :</strong> HTML, CSS, JavaScript, Git, GitHub Pages, montage vidéo."),
    image(f"{IMG}/capture-bureau.jpg", "Capture du bureau XP de mon portfolio", lien=f"{BASE}/"),
    paragraphe("Clique sur l'image pour ouvrir le site.", style={"typography": {"fontSize": "12px"}}),
], retour="/experiences/")

PAGES["09-projet-rendu-3d"] = page_fenetre("rendu_3d.txt - Bloc-notes", f"{ICO}/projet-3d.png", MENU_BLOC_NOTES, [
    titre("Projet : rendu 3D de l'intro", 3),
    paragraphe(a_completer("[Logiciel utilisé, temps passé, ce que tu as appris, difficulté rencontrée.]")),
    galerie([f"{IMG}/intro.jpg", f"{IMG}/rendu-zoom.jpg"]),
], retour="/experiences/")

PAGES["10-competences"] = page_fenetre("competences.txt - Bloc-notes", f"{ICO}/competences.png", MENU_BLOC_NOTES, [
    titre("Réseaux et télécoms", 3),
    liste([a_completer("[ex. : adressage IP, configuration de switchs et routeurs]")]),
    titre("Informatique", 3),
    liste(["HTML, CSS, JavaScript", "Git et GitHub", a_completer("[autres : Linux, Python…]")]),
    titre("Qualités", 3),
    liste([a_completer("[Qualité 1 + exemple concret]"), a_completer("[Qualité 2 + exemple concret]")]),
    bouton("Voir mes projets", "/experiences/"),
])

PAGES["11-blog"] = page_fenetre("Mon blog - Microsoft Internet Explorer", f"{ICO}/navigateur.png", MENU_EXPLORATEUR, [
    paragraphe("Adresse : https://noahbaccar.wordpress.com/blog/", style={"typography": {"fontSize": "12px"}}),
    titre("Mes derniers articles", 3),
    '<!-- wp:latest-posts {"displayPostContent":true,"excerptLength":30,"displayPostDate":true} /-->',
    titre("Catégories", 3),
    "<!-- wp:categories /-->",
    titre("Étiquettes", 3),
    "<!-- wp:tag-cloud /-->",
])

PAGES["12-contact"] = page_fenetre("Nouveau message - Outlook Express", f"{ICO}/mail.png", ["Fichier", "Edition", "Affichage", "Insertion", "Format", "Outils", "Message", "?"], [
    titre("Me contacter", 3),
    paragraphe('Par mail : <a href="mailto:TON-ADRESSE@exemple.fr">TON-ADRESSE@exemple.fr</a>'),
    paragraphe("Sur les réseaux :"),
    reseaux().replace('"iconColor":"white","iconColorValue":"#ffffff","className":"is-style-logos-only"', '"className":"is-style-default"')
             .replace("has-icon-color is-style-logos-only", "is-style-default"),
    paragraphe(a_completer("[Ajoute ici le bloc « Formulaire » : + → Formulaire → Formulaire de contact.]")),
])

# ===================== Articles du blog =====================
ARTICLES = {}
ARTICLES["article-1-portfolio-xp"] = "\n\n".join([
    paragraphe("Pour la SAÉ 1.4 « Se présenter sur Internet », je devais créer une page personnelle hébergée sur GitHub Pages. "
               "Plutôt qu'un CV classique, j'ai voulu que la visite ressemble à une expérience : on entre dans ma chambre, on s'assoit devant un vieux PC, et on navigue dans Windows XP."),
    titre("Une intro en trois temps"),
    paragraphe("La page s'ouvre sur une image fixe en 3D. Si on attend, une courte animation se joue : la personne bouge la souris. "
               "Quand on clique sur « Entrer chez moi », une vidéo zoome dans l'écran, puis un écran de chargement façon Windows XP s'affiche."),
    titre("Un vrai bureau en HTML"),
    paragraphe("Les icônes, la barre des tâches et le menu Démarrer sont recréés en HTML et CSS. Chaque icône ouvre une fenêtre que l'on peut déplacer, "
               "agrandir, réduire ou fermer, comme sous XP. Le contenu de chaque fenêtre est écrit directement dans le code, ce qui permet de le modifier en quelques secondes."),
    titre("Ce que j'ai appris"),
    liste(["Organiser un site en scènes (intro, chargement, bureau) avec JavaScript",
           "Convertir des vidéos pour le web (MP4 lisible sur tous les navigateurs)",
           "Rendre une interface utilisable sur téléphone",
           "Publier un site avec Git et GitHub Pages"]),
    image(f"{IMG}/capture-bureau.jpg", "Le bureau Windows XP de mon portfolio", lien=f"{BASE}/"),
])

ARTICLES["article-2-intro-3d"] = "\n\n".join([
    paragraphe("L'intro de mon portfolio est une scène 3D que j'ai réalisée moi-même : une chambre, un bureau et un PC des années 2000 allumé sur Windows XP."),
    titre("La scène"),
    paragraphe(a_completer("[Explique comment tu as modélisé la scène : logiciel utilisé, objets, éclairage, temps passé.]")),
    titre("Les animations"),
    paragraphe("J'ai rendu deux animations à 24 images par seconde : une boucle d'attente où la personne bouge la souris, "
               "et une transition qui zoome dans l'écran du PC. La première et la dernière image de l'attente sont identiques à l'image fixe, ce qui rend l'enchaînement invisible."),
    paragraphe(a_completer("[Une difficulté rencontrée et comment tu l'as résolue.]")),
    galerie([f"{IMG}/intro.jpg", f"{IMG}/rendu-zoom.jpg"]),
])

SORTIE.mkdir(parents=True, exist_ok=True)
(SORTIE / "pages").mkdir(exist_ok=True)
(SORTIE / "articles").mkdir(exist_ok=True)
for nom, contenu in PAGES.items():
    (SORTIE / "pages" / f"{nom}.html").write_text(contenu + "\n", encoding="utf-8")
for nom, contenu in ARTICLES.items():
    (SORTIE / "articles" / f"{nom}.html").write_text(contenu + "\n", encoding="utf-8")
print(len(PAGES), "pages,", len(ARTICLES), "articles")
