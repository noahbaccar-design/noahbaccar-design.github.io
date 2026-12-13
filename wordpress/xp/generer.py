"""Version Windows XP : chaque page est une fenêtre XP posée sur le fond Bliss.
Usage : python3 wordpress/xp/generer.py && python3 wordpress/export_wxr.py xp"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from blocs import *  # noqa: E402,F403
from articles import ARTICLES  # noqa: E402

VERT_DEMARRER = "linear-gradient(180deg,#3c8f3c 0%,#66c266 8%,#42a442 20%,#3c9c3c 50%,#2f7d2f 100%)"
BLEU_TITRE = "linear-gradient(180deg,#0997ff 0%,#0053ee 8%,#0050ee 40%,#0066ff 88%,#005bff 95%,#003dd7 100%)"
BLEU_BARRE = "linear-gradient(180deg,#3168d5 0%,#4993e6 6%,#2157d7 15%,#245ddb 85%,#1941a5 100%)"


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
                 f'<a class="wp-block-button__link has-text-color has-background has-border-color has-custom-font-size wp-element-button" href="{retour}" '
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


def bureau_fond(blocs, largeur="820px", plein=False):
    """Fond d'écran Bliss en bloc Cover pleine largeur. plein = contenu bord à bord, sans marge (le bureau)."""
    attrs = {"url": f"{IMG}/bliss.jpg", "dimRatio": 0, "minHeight": 100, "minHeightUnit": "vh", "isDark": False,
             "align": "full", "layout": {"type": "constrained", "contentSize": largeur, "wideSize": "1200px"}}
    classes = ["wp-block-cover", "alignfull", "is-light"]
    css = "min-height:100vh"
    if plein:
        attrs["style"] = {"spacing": {"padding": {"top": "0", "bottom": "0", "left": "0", "right": "0"}}}
        attrs["layout"] = {"type": "default"}
        css = "padding-top:0;padding-right:0;padding-bottom:0;padding-left:0;" + css
    ouverture = (f'<div class="{" ".join(classes)}" style="{css}">'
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

# Icônes en colonne à gauche, comme sous XP
grille_icones = groupe([icone_bureau(f"{ICO}/{f}", t, l) for f, t, l in ICONES],
                       layout={"type": "flex", "orientation": "vertical", "justifyContent": "left"},
                       style={"spacing": {"padding": {"top": "12px", "bottom": "12px", "left": "12px", "right": "12px"}}})

PAGES = {}
# Icônes en haut, barre des tâches poussée en bas sur toute la largeur
PAGES["01-bureau"] = bureau_fond([groupe(
    [grille_icones, barre_taches],
    layout={"type": "flex", "orientation": "vertical", "justifyContent": "stretch", "verticalAlignment": "space-between"},
    style={"dimensions": {"minHeight": "100vh"}},
)], plein=True)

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

ecrire(Path(__file__).parent, PAGES, ARTICLES)
