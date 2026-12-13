"""Version portfolio pro : grandes images en fond fixe (effet parallaxe au défilement), cartes avec ombre,
images qui s'agrandissent au clic. Uniquement des blocs WordPress natifs : marche sur le plan gratuit.
Usage : python3 wordpress/pro/generer.py && python3 wordpress/export_wxr.py pro"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from blocs import *  # noqa: E402,F403
from articles import ARTICLES  # noqa: E402

ENCRE = "#0f172a"
GRIS = "#475569"
FOND_CLAIR = "#f5f7fb"
ACCENT = "#2563eb"
NUIT = "#0b1220"
OMBRE = "var:preset|shadow|natural"


def bandeau(src, blocs, hauteur=45, opacite=60):
    """Bloc Cover pleine largeur, image en fond fixe : elle reste en place pendant que la page défile."""
    attrs = {"url": src, "hasParallax": True, "dimRatio": opacite, "customOverlayColor": NUIT,
             "minHeight": hauteur, "minHeightUnit": "vh", "align": "full",
             "style": {"spacing": {"margin": {"top": "0", "bottom": "0"}}},
             "layout": {"type": "constrained", "contentSize": "900px"}}
    ouverture = (f'<div class="wp-block-cover alignfull has-parallax" style="margin-top:0;margin-bottom:0;min-height:{hauteur}vh">'
                 f'<div class="wp-block-cover__image-background has-parallax" style="background-position:50% 50%;background-image:url({src})"></div>'
                 f'<span aria-hidden="true" class="wp-block-cover__background has-background-dim-{opacite} has-background-dim" style="background-color:{NUIT}"></span>'
                 '<div class="wp-block-cover__inner-container">')
    return balise("cover", attrs, ouverture, "</div></div>", "\n" + "\n\n".join(blocs) + "\n")


def section(blocs, fond="#ffffff", largeur="1100px"):
    """Bande pleine largeur avec de grandes marges intérieures."""
    return groupe(blocs, align="full", layout={"type": "constrained", "contentSize": largeur},
                  style={"color": {"background": fond, "text": ENCRE},
                         "spacing": {"margin": {"top": "0", "bottom": "0"},
                                     "padding": {"top": "96px", "bottom": "96px", "left": "24px", "right": "24px"}}})


def surtitre(texte, couleur=ACCENT):
    return paragraphe(texte, style={"color": {"text": couleur},
                                    "typography": {"fontSize": "13px", "fontWeight": "700", "letterSpacing": "0.14em", "textTransform": "uppercase"}})


def grand_titre(texte, niveau=2, couleur=ENCRE, taille="44px"):
    return titre(texte, niveau, style={"color": {"text": couleur}, "typography": {"fontSize": taille, "lineHeight": "1.1"}})


def texte(html, couleur=GRIS, taille="18px"):
    return paragraphe(html, style={"color": {"text": couleur}, "typography": {"fontSize": taille, "lineHeight": "1.6"}})


def bouton_pro(libelle, lien, plein=True, sur_fond_sombre=False):
    if plein:
        style = {"color": {"background": ACCENT, "text": "#ffffff"}, "border": {"radius": "999px"},
                 "spacing": {"padding": {"top": "14px", "bottom": "14px", "left": "28px", "right": "28px"}}}
        attrs, classe_bloc = {"style": style}, "wp-block-button"
    else:
        couleur = "#ffffff" if sur_fond_sombre else ENCRE
        style = {"color": {"text": couleur}, "border": {"radius": "999px", "width": "2px", "color": couleur},
                 "spacing": {"padding": {"top": "12px", "bottom": "12px", "left": "26px", "right": "26px"}}}
        attrs, classe_bloc = {"className": "is-style-outline", "style": style}, "wp-block-button is-style-outline"
    classes, css = ["wp-block-button__link"], []
    styles_couleur(style, classes, css)
    classes.append("wp-element-button")
    return balise("button", attrs, f'<div class="{classe_bloc}">', "</div>",
                  f'{ouvrir("a", classes, css, f" href={json.dumps(lien)}")}{libelle}</a>')


def boutons(*liste_boutons):
    return ('<!-- wp:buttons -->\n<div class="wp-block-buttons">' + "\n".join(liste_boutons)
            + "</div>\n<!-- /wp:buttons -->")


def colonnes(cartes):
    cols = "\n".join(f"<!-- wp:column -->\n<div class=\"wp-block-column\">{c}</div>\n<!-- /wp:column -->" for c in cartes)
    return f'<!-- wp:columns -->\n<div class="wp-block-columns">{cols}</div>\n<!-- /wp:columns -->'


def carte(blocs):
    """Carte blanche, coins arrondis, ombre douce."""
    return groupe(blocs, layout={"type": "default"},
                  style={"color": {"background": "#ffffff", "text": ENCRE}, "border": {"radius": "16px"}, "shadow": OMBRE,
                         "spacing": {"padding": {"top": "28px", "bottom": "28px", "left": "28px", "right": "28px"}}})


def carte_projet(src, titre_projet, resume, lien):
    """Carte projet : image (agrandie au clic), titre, résumé, bouton."""
    return carte([
        image(src, titre_projet, zoom=True, rayon="12px", ratio="16/9"),
        titre(titre_projet, 3, style={"color": {"text": ENCRE}, "typography": {"fontSize": "24px"}}),
        texte(resume, taille="16px"),
        boutons(bouton_pro("Voir le projet", lien, plein=False)),
    ])


def pastilles(mots):
    """Compétences en pastilles arrondies."""
    return groupe([paragraphe(m, style={"color": {"background": "#e8efff", "text": ACCENT}, "border": {"radius": "999px"},
                                        "typography": {"fontSize": "15px", "fontWeight": "600"},
                                        "spacing": {"padding": {"top": "8px", "bottom": "8px", "left": "18px", "right": "18px"}}})
                   for m in mots], layout={"type": "flex", "flexWrap": "wrap"})


def entete_page(src, petit, grand, sous_titre=""):
    blocs = [surtitre(petit, "#93c5fd"), grand_titre(grand, 1, "#ffffff", "56px")]
    if sous_titre:
        blocs.append(texte(sous_titre, "#e2e8f0", "20px"))
    return bandeau(src, blocs)


def page(src, petit, grand, sous_titre, blocs, fond="#ffffff", largeur="760px"):
    return "\n\n".join([entete_page(src, petit, grand, sous_titre), section(blocs, fond, largeur)])


def contact_final():
    return bandeau(f"{IMG}/rendu-zoom.jpg", [
        surtitre("Contact", "#93c5fd"),
        grand_titre("Un stage, une alternance, un projet ?", 2, "#ffffff"),
        texte("Je réponds rapidement. Écris-moi ou retrouve-moi sur les réseaux.", "#e2e8f0"),
        boutons(bouton_pro("M'écrire", "mailto:TON-ADRESSE@exemple.fr"),
                bouton_pro("Page contact", "/contact/", plein=False, sur_fond_sombre=True)),
    ], hauteur=60, opacite=70)


PAGES = {}

# ===================== Accueil =====================
PAGES["01-bureau"] = "\n\n".join([
    bandeau(f"{IMG}/intro.jpg", [
        surtitre("BUT Réseaux &amp; Télécoms · IUT de Créteil-Vitry", "#93c5fd"),
        grand_titre("Noah Baccar", 1, "#ffffff", "80px"),
        texte("Étudiant en réseaux et télécommunications. Je conçois des sites, des scènes 3D et j'apprends à faire tourner les réseaux qui les relient.",
              "#e2e8f0", "21px"),
        boutons(bouton_pro("Voir mes projets", "/experiences/"),
                bouton_pro("Me contacter", "/contact/", plein=False, sur_fond_sombre=True)),
    ], hauteur=92, opacite=55),

    section([
        surtitre("À propos"),
        grand_titre("Curieux, rigoureux, et toujours en train de construire quelque chose."),
        texte(f"Je suis en 1<sup>re</sup> année de BUT R&amp;T. {a_completer('[Deux phrases sur toi : ce qui te motive, ce que tu cherches.]')}"),
        colonnes([
            carte([titre("Réseaux", 3, style={"typography": {"fontSize": "22px"}}),
                   texte("Adressage IP, switchs, routeurs : les bases que j'apprends en TP.", taille="16px")]),
            carte([titre("Web", 3, style={"typography": {"fontSize": "22px"}}),
                   texte("HTML, CSS, JavaScript, Git. Mon portfolio XP est en ligne sur GitHub Pages.", taille="16px")]),
            carte([titre("3D &amp; vidéo", 3, style={"typography": {"fontSize": "22px"}}),
                   texte("Modélisation, rendu et montage : l'intro de mon site est faite maison.", taille="16px")]),
        ]),
        boutons(bouton_pro("Lire mon parcours", "/a-propos/", plein=False)),
    ], FOND_CLAIR),

    bandeau(f"{IMG}/capture-bureau.jpg", [
        grand_titre("« Je construis, je teste, je publie. »", 2, "#ffffff", "40px"),
    ], hauteur=50, opacite=50),

    section([
        surtitre("Projets"),
        grand_titre("Ce que j'ai réalisé"),
        colonnes([
            carte_projet(f"{IMG}/capture-bureau.jpg", "Portfolio façon Windows XP",
                         "Un site HTML, CSS et JavaScript : intro en 3D, bureau XP, fenêtres déplaçables, version anglaise.",
                         "/experiences/projet-portfolio/"),
            carte_projet(f"{IMG}/intro.jpg", "Rendu 3D de l'intro",
                         "La chambre et le PC des années 2000 modélisés, éclairés et animés pour l'entrée du site.",
                         "/experiences/projet-rendu-3d/"),
        ]),
    ]),

    section([
        surtitre("Vidéo"),
        grand_titre("Me présenter en 3 minutes"),
        youtube("https://www.youtube.com/watch?v=VIDEO_ID"),
    ], FOND_CLAIR, "900px"),

    section([
        surtitre("Compétences"),
        grand_titre("Ma boîte à outils"),
        pastilles(["Adressage IP", "Switchs &amp; routeurs", "Linux", "HTML", "CSS", "JavaScript", "Git &amp; GitHub", "WordPress", "3D", "Montage vidéo"]),
        boutons(bouton_pro("Toutes mes compétences", "/competences/", plein=False)),
    ]),

    section([
        surtitre("Blog"),
        grand_titre("Derniers articles"),
        '<!-- wp:latest-posts {"postsToShow":2,"displayPostContent":true,"excerptLength":24,"displayPostDate":true,'
        '"postLayout":"grid","columns":2,"displayFeaturedImage":true,"featuredImageSizeSlug":"large"} /-->',
    ], FOND_CLAIR),

    contact_final(),
])

# ===================== Pages =====================
PAGES["02-ma-video"] = page(f"{IMG}/intro.jpg", "Vidéo", "Ma vidéo de présentation", "Qui je suis, mon parcours et ce que je recherche, en 3 minutes.", [
    youtube("https://www.youtube.com/watch?v=VIDEO_ID"),
], largeur="900px")

PAGES["03-a-propos"] = page(f"{IMG}/rendu-zoom.jpg", "À propos", "Mon parcours", "Étudiant en 1re année de BUT Réseaux et Télécommunications.", [
    grand_titre("Formation", 2, taille="32px"),
    liste(["<strong>2026-2027</strong> : BUT R&amp;T, IUT de Créteil-Vitry (UPEC)",
           f"<strong>2026</strong> : Baccalauréat {a_completer('[spécialités, mention]')}"]),
    grand_titre("Expériences", 2, taille="32px"),
    liste([a_completer("[Stage, job, bénévolat : dates, lieu, missions]")]),
    grand_titre("Mon CV", 2, taille="32px"),
    fichier(f"{BASE}/assets/cv-noah-baccar.pdf", "CV Noah Baccar (PDF)"),
    grand_titre("En savoir plus", 2, taille="32px"),
    colonnes([
        carte([titre("Centres d'intérêt", 3, style={"typography": {"fontSize": "20px"}}),
               boutons(bouton_pro("Découvrir", "/a-propos/centres-interet/", plein=False))]),
        carte([titre("Projet pro", 3, style={"typography": {"fontSize": "20px"}}),
               boutons(bouton_pro("Découvrir", "/a-propos/projet-pro/", plein=False))]),
        carte([titre("English", 3, style={"typography": {"fontSize": "20px"}}),
               boutons(bouton_pro("Read", "/a-propos/english/", plein=False))]),
    ]),
], FOND_CLAIR, "900px")

PAGES["04-centres-interet"] = page(f"{IMG}/intro.jpg", "À propos", "Centres d'intérêt", "Ce qui m'occupe en dehors des cours.", [
    liste([a_completer("[Centre d'intérêt 1 : ce que tu fais et ce que ça t'apporte]"),
           a_completer("[Centre d'intérêt 2]")]),
])

PAGES["05-projet-pro"] = page(f"{IMG}/capture-bureau.jpg", "À propos", "Projet professionnel", "Où je veux aller après le BUT.", [
    texte(a_completer("[Pourquoi R&amp;T, quel métier tu vises, quel stage ou alternance tu cherches.]")),
])

PAGES["06-english"] = page(f"{IMG}/rendu-zoom.jpg", "English", "About me", "Networks and Telecommunications student near Paris.", [
    texte("Hi, I'm Noah Baccar, a first-year student in Networks and Telecommunications (BUT R&amp;T) at the IUT of Créteil-Vitry, near Paris."),
    texte(a_completer("[What you enjoy, your main skills, the internship or work-study you are looking for.]")),
    grand_titre("Skills", 2, taille="32px"),
    pastilles(["HTML, CSS, JavaScript", "Git and GitHub", "3D rendering", "Video editing"]),
])

PAGES["07-experiences"] = page(f"{IMG}/capture-bureau.jpg", "Expériences", "Mes projets", "Ce que j'ai conçu, de l'idée à la mise en ligne.", [
    colonnes([
        carte_projet(f"{IMG}/capture-bureau.jpg", "Portfolio façon Windows XP",
                     "Site HTML, CSS et JavaScript hébergé sur GitHub Pages.", "/experiences/projet-portfolio/"),
        carte_projet(f"{IMG}/intro.jpg", "Rendu 3D de l'intro",
                     "Scène 3D modélisée et animée pour l'entrée de mon site.", "/experiences/projet-rendu-3d/"),
    ]),
], FOND_CLAIR, "1100px")

PAGES["08-projet-portfolio"] = page(f"{IMG}/capture-bureau.jpg", "Projet", "Portfolio façon Windows XP", "HTML · CSS · JavaScript · GitHub Pages", [
    texte("L'intro enchaîne une image et deux vidéos que j'ai réalisées en 3D, puis on arrive sur un bureau Windows XP : "
          "fenêtres déplaçables, menu Démarrer, version anglaise."),
    image(f"{IMG}/capture-bureau.jpg", "Capture du bureau XP de mon portfolio", zoom=True, rayon="12px", ombre=OMBRE),
    boutons(bouton_pro("Ouvrir le site", f"{BASE}/"), bouton_pro("Tous mes projets", "/experiences/", plein=False)),
])

PAGES["09-projet-rendu-3d"] = page(f"{IMG}/intro.jpg", "Projet", "Rendu 3D de l'intro", "Modélisation · éclairage · animation", [
    texte(a_completer("[Logiciel utilisé, temps passé, ce que tu as appris, difficulté rencontrée.]")),
    colonnes([image(f"{IMG}/intro.jpg", "Image fixe de l'intro", zoom=True, rayon="12px", ombre=OMBRE),
              image(f"{IMG}/rendu-zoom.jpg", "Zoom sur l'écran du PC", zoom=True, rayon="12px", ombre=OMBRE)]),
    texte("Clique sur une image pour l'agrandir.", taille="14px"),
    boutons(bouton_pro("Tous mes projets", "/experiences/", plein=False)),
], largeur="900px")

PAGES["10-competences"] = page(f"{IMG}/rendu-zoom.jpg", "Compétences", "Ma boîte à outils", "Ce que je sais faire, et ce que j'apprends.", [
    grand_titre("Réseaux et télécoms", 2, taille="28px"),
    pastilles(["Adressage IP", "Switchs &amp; routeurs", "Linux"]),
    grand_titre("Informatique", 2, taille="28px"),
    pastilles(["HTML", "CSS", "JavaScript", "Git &amp; GitHub", "WordPress"]),
    grand_titre("Création", 2, taille="28px"),
    pastilles(["3D", "Rendu", "Montage vidéo"]),
    grand_titre("Qualités", 2, taille="28px"),
    liste([a_completer("[Qualité 1 + exemple concret]"), a_completer("[Qualité 2 + exemple concret]")]),
    boutons(bouton_pro("Voir mes projets", "/experiences/")),
])

PAGES["11-blog"] = page(f"{IMG}/intro.jpg", "Blog", "Mes articles", "Comment je construis mes projets.", [
    '<!-- wp:latest-posts {"displayPostContent":true,"excerptLength":30,"displayPostDate":true,'
    '"postLayout":"grid","columns":2,"displayFeaturedImage":true,"featuredImageSizeSlug":"large"} /-->',
    grand_titre("Catégories", 2, taille="24px"),
    "<!-- wp:categories /-->",
    grand_titre("Étiquettes", 2, taille="24px"),
    "<!-- wp:tag-cloud /-->",
], FOND_CLAIR, "1000px")

PAGES["12-contact"] = page(f"{IMG}/rendu-zoom.jpg", "Contact", "Travaillons ensemble", "Stage, alternance ou simple question : écris-moi.", [
    texte('Par mail : <a href="mailto:TON-ADRESSE@exemple.fr">TON-ADRESSE@exemple.fr</a>'),
    reseaux().replace('"iconColor":"white","iconColorValue":"#ffffff","className":"is-style-logos-only"', '"className":"is-style-default"')
             .replace("has-icon-color is-style-logos-only", "is-style-default"),
    texte(a_completer("[Ajoute ici le bloc « Formulaire » : + → Formulaire → Formulaire de contact.]")),
])

ecrire(Path(__file__).parent, PAGES, ARTICLES)
