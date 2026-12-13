"""Les 2 articles du blog, communs aux versions xp/ et pro/."""
from blocs import BASE, IMG, a_completer, galerie, image, liste, paragraphe, titre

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
