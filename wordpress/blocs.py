"""Briques communes : balisage de blocs WordPress (Gutenberg) utilisé par les versions xp/ et pro/."""
import json
from pathlib import Path

BASE = "https://noahbaccar-design.github.io"  # adresse GitHub Pages de Noah
IMG = f"{BASE}/assets/web"
ICO = f"{BASE}/assets/icones-xp"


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
    for cle, prop in (("letterSpacing", "letter-spacing"), ("textTransform", "text-transform")):
        if cle in typo:
            css.append(f"{prop}:{typo[cle]}")
    marge = style.get("spacing", {}).get("margin", {})
    for cote in ("top", "bottom"):
        if cote in marge:
            css.append(f"margin-{cote}:{marge[cote]}")
    if "shadow" in style:
        css.append(f"box-shadow:{variable_css(style['shadow'])}")


def variable_css(valeur):
    """var:preset|shadow|natural -> var(--wp--preset--shadow--natural)"""
    if valeur.startswith("var:"):
        return "var(--wp--" + valeur[4:].replace("|", "--") + ")"
    return valeur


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


def groupe(blocs, layout=None, style=None, extra_attrs=None, align=None):
    attrs, classes, css = {}, ["wp-block-group"], []
    if align:
        attrs["align"] = align
        classes.append(f"align{align}")
    if style:
        attrs["style"] = style
        styles_couleur(style, classes, css)
    if extra_attrs:
        attrs.update(extra_attrs)
    attrs["layout"] = layout or {"type": "constrained"}
    return balise("group", attrs, ouvrir("div", classes, css), "</div>", "\n" + "\n\n".join(blocs) + "\n")


def image(src, alt="", lien=None, largeur=None, align=None, taille="large", zoom=False, rayon=None, ombre=None, ratio=None):
    """zoom = agrandissement au clic (lightbox), rayon = coins arrondis, ombre = preset d'ombre, ratio = ex. "16/9" recadré."""
    attrs, classes = {}, ["wp-block-image", f"size-{taille}"]
    css_img = []
    if ratio:
        attrs["aspectRatio"] = ratio
        attrs["scale"] = "cover"
    if rayon or ombre:
        attrs["style"] = {}
        classes.append("has-custom-border")
        if rayon:
            attrs["style"]["border"] = {"radius": rayon}
            css_img.append(f"border-radius:{rayon}")
        if ombre:
            attrs["style"]["shadow"] = ombre
            css_img.append(f"box-shadow:{variable_css(ombre)}")
    if ratio:
        css_img += [f"aspect-ratio:{ratio}", "object-fit:cover"]
    if zoom:
        attrs["lightbox"] = {"enabled": True}
    if largeur:
        attrs["width"] = largeur
        attrs["height"] = largeur
        classes.append("is-resized")
    attrs["sizeSlug"] = taille
    attrs["linkDestination"] = "custom" if lien else "none"
    if align:
        attrs["align"] = align
        classes.insert(1, f"align{align}")
    if largeur:
        css_img += [f"width:{largeur}", f"height:{largeur}"]
    style_img = f' style="{";".join(css_img)}"' if css_img else ""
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
    classes += ["has-custom-font-size", "wp-element-button"]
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



def ecrire(dossier, pages, articles):
    """Écrit chaque page et article dans dossier/pages et dossier/articles."""
    dossier = Path(dossier)
    for sous, contenus in (("pages", pages), ("articles", articles)):
        (dossier / sous).mkdir(parents=True, exist_ok=True)
        for nom, contenu in contenus.items():
            (dossier / sous / f"{nom}.html").write_text(contenu + "\n", encoding="utf-8")
    print(dossier.name, ":", len(pages), "pages,", len(articles), "articles")
