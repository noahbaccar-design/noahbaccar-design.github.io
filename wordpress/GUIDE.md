# Mettre le site sur WordPress.com : deux versions au choix

Les deux versions utilisent les mêmes 12 pages et adresses, et les mêmes 2 articles. Seul le style change :

| Dossier | Style | Fichier à importer |
|---|---|---|
| `xp/` | Chaque page est une fenêtre Windows XP sur le fond Bliss | `xp/import-xp.xml` |
| `pro/` | Portfolio moderne : grandes images en fond fixe au défilement, cartes avec ombre, images agrandies au clic | `pro/import-pro.xml` |

Les images sont copiées dans la **médiathèque WordPress** pendant l'import : le site ne dépend pas de GitHub.

Pour **comparer les deux en ligne**, crée un 2ᵉ site gratuit sur le même compte (**Mon site → Ajouter un site**, par exemple `noahbaccar-pro.wordpress.com`), puis importe une version sur chaque site. Tu supprimeras celui que tu ne gardes pas.

## Méthode rapide : tout importer d'un coup

1. **Apparence → Thèmes** : active **Twenty Twenty-Four**.
2. Si le site contient déjà des pages ou des articles : mets-les **tous** à la corbeille (y compris « À propos » et « Bonjour tout le monde ») et **vide la corbeille**. Sinon WordPress ignore les pages qui existent déjà et l'adresse `/a-propos/` reste prise.
3. **Outils → Importer → WordPress** : envoie `xp/import-xp.xml` **ou** `pro/import-pro.xml`. Coche « Télécharger et importer les fichiers joints » si la case apparaît.
4. **Réglages → Lecture** : page d'accueil statique = **Accueil**.
5. **Pied de page** : Twenty Twenty-Four affiche des liens d'exemple (Team, History, Facebook…). Va dans **Apparence → Éditeur → Compositions → Pied de page** et supprime ces colonnes, ou remplace-les par tes liens.
6. Fais ensuite l'**étape 5** plus bas (CV en PDF, formulaire de contact, boutons de partage).

Pour régénérer après une modification d'un script :

```
python3 wordpress/xp/generer.py && python3 wordpress/export_wxr.py xp
python3 wordpress/pro/generer.py && python3 wordpress/export_wxr.py pro
```

## 0. Avant de commencer (méthode page par page)

1. La page GitHub Pages est en ligne (https://noahbaccar-design.github.io) : les images (fond, icônes XP, captures) sont chargées depuis ce site.
2. Dans **tous** les fichiers de la version choisie, remplace ces marqueurs avec « Rechercher et remplacer » de VS Code (Cmd + Maj + H) :

| Marqueur | Remplacer par |
|---|---|
| `VIDEO_ID` | l'identifiant de ta vidéo YouTube (ce qui suit `v=` dans le lien) |
| `TON-PROFIL` | ton identifiant LinkedIn |
| `TON-ADRESSE@exemple.fr` | ton adresse mail |
| `TA-CHAINE` | ta chaîne YouTube (ou supprime ce réseau) |
| `noahbaccar.wordpress.com` | l'adresse de ton site WordPress |

Les textes **en rouge entre crochets** `[…]` sont à remplacer par tes vrais textes.

## 1. Thème

**Apparence → Thèmes** : active **Twenty Twenty-Four** (gratuit). Il gère bien les blocs pleine largeur.

## 2. Créer les pages

Pour chaque page du tableau : **Pages → Ajouter**.

1. Écris le **titre**.
2. Menu **⋮** (en haut à droite) → **Éditeur de code**, puis colle tout le contenu du fichier.
3. **⋮ → Quitter l'éditeur de code**.
4. Dans le panneau de droite, onglet **Page** :
   - **Modèle** : choisis **Page sans titre** (« Page No Title »), sinon le titre s'affiche au-dessus du bureau ;
   - **Parent** : comme dans le tableau ;
   - **Lien / Slug** : comme dans le tableau (les liens entre pages en dépendent).
5. **Publier**.

Crée d'abord les pages parents (`a-propos`, `experiences`), puis les pages enfants.

| Fichier | Titre | Slug | Parent | Adresse obtenue |
|---|---|---|---|---|
| `01-bureau.html` | Accueil | `bureau` | — | `/bureau/` |
| `02-ma-video.html` | Ma vidéo | `ma-video` | — | `/ma-video/` |
| `03-a-propos.html` | À propos | `a-propos` | — | `/a-propos/` |
| `04-centres-interet.html` | Centres d'intérêt | `centres-interet` | À propos | `/a-propos/centres-interet/` |
| `05-projet-pro.html` | Projet professionnel | `projet-pro` | À propos | `/a-propos/projet-pro/` |
| `06-english.html` | English version | `english` | À propos | `/a-propos/english/` |
| `07-experiences.html` | Expériences | `experiences` | — | `/experiences/` |
| `08-projet-portfolio.html` | Projet : mon portfolio | `projet-portfolio` | Expériences | `/experiences/projet-portfolio/` |
| `09-projet-rendu-3d.html` | Projet : rendu 3D | `projet-rendu-3d` | Expériences | `/experiences/projet-rendu-3d/` |
| `10-competences.html` | Compétences | `competences` | — | `/competences/` |
| `11-blog.html` | Blog | `blog` | — | `/blog/` |
| `12-contact.html` | Contact | `contact` | — | `/contact/` |

> **Si WordPress affiche « Ce bloc contient un contenu inattendu ou non valide »**, clique sur **Tenter la récupération du bloc**. C'est sans risque : WordPress réécrit le bloc à sa façon et garde le contenu.

## 3. Page d'accueil

**Réglages → Lecture** → « Votre page d'accueil affiche » : **Une page statique** → Page d'accueil : **Accueil**.
Ne choisis **pas** de « page des articles » : la page Blog affiche déjà les articles dans sa fenêtre Internet Explorer.

## 4. Les 2 articles du blog

1. **Articles → Catégories** : crée `Projets web` et `Création 3D`.
2. Pour chaque fichier de `articles/` : **Articles → Ajouter**, colle le contenu dans l'éditeur de code, puis dans le panneau de droite :

| Fichier | Titre | Catégorie | Étiquettes |
|---|---|---|---|
| `article-1-portfolio-xp.html` | Mon portfolio façon Windows XP : comment je l'ai construit | Projets web | HTML, CSS, JavaScript, GitHub Pages |
| `article-2-intro-3d.html` | De la 3D à l'écran : l'intro de mon site | Création 3D | 3D, rendu, animation |

3. Ajoute une **image mise en avant** à chaque article (par exemple `capture-bureau.jpg` et `intro.jpg`, à téléverser dans la médiathèque).

## 5. Ce qu'il faut ajouter à la main dans l'éditeur

- **CV en PDF** (page À propos) : sélectionne le bloc Fichier → **Remplacer** → téléverse ton PDF. Le sujet demande un bloc Fichier téléversé, et le PDF ne doit contenir ni téléphone ni adresse.
- **Formulaire de contact** (page Contact) : remplace la ligne rouge par **+ → Formulaire → Formulaire de contact**.
- **Boutons de partage** : **Outils → Marketing → Boutons de partage** (ou **Jetpack → Réglages → Partage**). Active-les sur les articles et les pages.

## 6. Ce que le sujet demande, et où ça se trouve

| Élément demandé | Où |
|---|---|
| Pages parents / enfants | À propos → 3 enfants ; Expériences → 2 projets |
| Bloc Liens sociaux | Barre des tâches du bureau, menu Démarrer, Contact |
| Bloc Vidéo YouTube | Ma vidéo |
| Liste des pages (menu) | Menu « démarrer » du bureau |
| Boutons, liens | Icônes du bureau, boutons ✕, « Voir mes projets » |
| Bloc Fichier (CV) | À propos |
| Boutons de partage | Réglage Marketing (étape 5) |
| Blog : 2 articles, catégories, étiquettes, articles récents | Articles + page Blog + menu Démarrer |
| Galerie d'images | Projet : rendu 3D, article 2 |
| Images liées à des pages externes | Projet : mon portfolio (l'image ouvre le site GitHub) |
| Partie en anglais | English version |
| Accueil / À propos / Contact / Blog / Expériences | Oui, toutes présentes |

## 7. Sauvegarde sur GitHub

**Outils → Exporter → Tout le contenu → Télécharger le fichier d'export**, puis mets le `.xml` dans ce dossier `wordpress/` et pousse-le sur GitHub :

```
git add wordpress/
git commit -m "Export WordPress"
git push
```
