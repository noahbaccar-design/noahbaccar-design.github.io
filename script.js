// ===================== Réglages =====================
const DELAI_INACTIVITE = 5500;   // ms entre deux animations d'attente sur l'intro
const VITESSE_TRANSITION = 0.9;  // 1 = vitesse d'origine, plus petit = plus lent
const DUREE_CHARGEMENT = 2600;   // ms d'écran de chargement
const DUREE_FONDU = 600;         // ms, identique à la transition CSS de .voile-noir

const scenes = {
  intro: document.getElementById("intro"),
  chargement: document.getElementById("chargement"),
  bureau: document.getElementById("bureau"),
};
const voile = document.getElementById("voile");
const videoAttente = document.getElementById("video-attente");
const videoTransition = document.getElementById("video-transition");

const attendre = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

// Passe d'une scène à l'autre derrière un fondu au noir.
async function allerA(nom) {
  voile.classList.add("visible");
  await attendre(DUREE_FONDU);
  for (const [cle, scene] of Object.entries(scenes)) {
    scene.classList.toggle("scene--active", cle === nom);
  }
  await attendre(50);
  voile.classList.remove("visible");
}

// ===================== Langue (français / anglais) =====================
// Chaque texte existe en <… lang="fr"> et <… lang="en"> ; le CSS cache l'autre langue.
function appliquerLangue(langue) {
  document.body.classList.toggle("en", langue === "en");
  document.documentElement.lang = langue;
  try { localStorage.setItem("langue", langue); } catch {}
  majHorloge();
}

function langueActuelle() {
  return document.body.classList.contains("en") ? "en" : "fr";
}

// ===================== 1. Intro : animation d'attente =====================
// Tant que le visiteur n'est pas entré, l'animation se rejoue toutes les ~5,5 s.
let minuteurInactivite = null;
let introTerminee = false;

function relancerMinuteur() {
  clearTimeout(minuteurInactivite);
  if (introTerminee) return;
  minuteurInactivite = setTimeout(jouerAttente, DELAI_INACTIVITE);
}

function jouerAttente() {
  if (introTerminee || !videoAttente.paused) return;
  videoAttente.currentTime = 0;
  videoAttente.play().catch(relancerMinuteur);
}

// La vidéo n'apparaît qu'une fois lancée : pas d'image noire au démarrage.
videoAttente.addEventListener("playing", () => videoAttente.classList.add("lecture"));
videoAttente.addEventListener("ended", () => {
  videoAttente.classList.remove("lecture");
  relancerMinuteur();
});

// ===================== 2. Entrée : transition puis chargement =====================
document.getElementById("bouton-entrer").addEventListener("click", entrer);
document.getElementById("passer-intro").addEventListener("click", () => {
  terminerIntro();
  allerA("bureau");
});

function terminerIntro() {
  introTerminee = true;
  clearTimeout(minuteurInactivite);
  videoAttente.pause();
  videoAttente.classList.remove("lecture");
}

async function entrer() {
  terminerIntro();
  scenes.intro.classList.add("en-transition");
  videoTransition.currentTime = 0;
  videoTransition.playbackRate = VITESSE_TRANSITION;
  try {
    await videoTransition.play();
    await new Promise((resolve) => videoTransition.addEventListener("ended", resolve, { once: true }));
  } catch {
    // Lecture refusée par le navigateur : on enchaîne directement.
  }
  await allerA("chargement");
  await attendre(DUREE_CHARGEMENT);
  await allerA("bureau");
}
videoTransition.addEventListener("playing", () => videoTransition.classList.add("lecture"));

// Retour à l'intro (Fermer la session / Arrêter l'ordinateur).
async function fermerSession() {
  fermerMenu();
  await allerA("intro");
  for (const fenetre of [...zoneFenetres.children]) fermerFenetre(fenetre);
  videoTransition.classList.remove("lecture");
  scenes.intro.classList.remove("en-transition");
  introTerminee = false;
  relancerMinuteur();
}

// ===================== 3. Bureau : fenêtres =====================
const zoneFenetres = document.getElementById("fenetres");
const zoneTaches = document.getElementById("taches");
const ecranMobile = window.matchMedia("(max-width: 700px)");
let zIndexMax = 1;

// Barre de menus de chaque type de fenêtre : [français, anglais]
const MENUS = {
  "bloc-notes": [["Fichier", "File"], ["Edition", "Edit"], ["Format", "Format"], ["Affichage", "View"], ["?", "Help"]],
  wordpad: [["Fichier", "File"], ["Edition", "Edit"], ["Affichage", "View"], ["Insertion", "Insert"], ["Format", "Format"], ["?", "Help"]],
  explorateur: [["Fichier", "File"], ["Edition", "Edit"], ["Affichage", "View"], ["Favoris", "Favorites"], ["Outils", "Tools"], ["?", "Help"]],
  navigateur: [["Fichier", "File"], ["Edition", "Edit"], ["Affichage", "View"], ["Favoris", "Favorites"], ["Outils", "Tools"], ["?", "Help"]],
  lecteur: [["Fichier", "File"], ["Affichage", "View"], ["Lecture", "Play"], ["Outils", "Tools"], ["?", "Help"]],
};

const echapper = (texte) => texte.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const bilingue = (fr, en) => `<span lang="fr">${echapper(fr)}</span><span lang="en">${echapper(en)}</span>`;

function construireFenetre(nom, modele) {
  const { type = "bloc-notes", icone = "", titre = nom, title = titre } = modele.dataset;
  const fenetre = document.createElement("div");
  fenetre.className = `fenetre fenetre--${nom} fenetre--${type}`;
  fenetre.dataset.nom = nom;
  fenetre.setAttribute("role", "dialog");

  let html = `
    <div class="title-bar">
      ${icone ? `<img src="${echapper(icone)}" alt="">` : ""}
      <span class="title-bar-text">${bilingue(titre, title)}</span>
      <div class="title-bar-controls">
        <button aria-label="Minimize" data-action="reduire"></button>
        <button aria-label="Maximize" data-action="agrandir"></button>
        <button aria-label="Close" data-action="fermer"></button>
      </div>
    </div>
    <div class="barre-menus">${(MENUS[type] || []).map(([fr, en]) => `<span>${bilingue(fr, en)}</span>`).join("")}</div>`;

  if (type === "explorateur" || type === "navigateur") {
    const { chemin = "", path = chemin } = modele.dataset;
    html += `
    <div class="barre-outils">
      <button><img src="assets/icones-xp/precedente.png" alt="">${bilingue("Précédente", "Back")}</button>
      <button><img src="assets/icones-xp/suivante.png" alt=""></button>
      ${type === "explorateur" ? `<button><img src="assets/icones-xp/dossier-parent.png" alt=""></button>` : ""}
    </div>
    <div class="barre-adresse">
      ${bilingue("Adresse", "Address")}
      <div class="barre-adresse__champ"><img src="${echapper(icone)}" alt="">${bilingue(chemin, path)}</div>
      <span class="barre-adresse__ok"><img src="assets/icones-xp/ok.png" alt="">OK</span>
    </div>`;
  }

  html += `<div class="fenetre__contenu"></div>`;

  if (type === "explorateur") {
    const nombre = modele.content.querySelectorAll(".icone").length;
    html += `<div class="barre-etat">${bilingue(`${nombre} objet(s)`, `${nombre} object(s)`)}</div>`;
  } else if (type === "navigateur") {
    html += `<div class="barre-etat">${bilingue("Terminé", "Done")}</div>`;
  } else if (type === "lecteur") {
    html += `<div class="barre-etat">${bilingue("Prêt", "Ready")}</div>`;
  }

  fenetre.innerHTML = html;
  const contenu = fenetre.querySelector(".fenetre__contenu");
  if (type === "wordpad") {
    const page = document.createElement("div");
    page.className = "page";
    contenu.append(page);
    page.append(modele.content.cloneNode(true));
  } else {
    contenu.append(modele.content.cloneNode(true));
  }
  integrerYoutube(contenu);
  return fenetre;
}

function ouvrirFenetre(nom) {
  const existante = zoneFenetres.querySelector(`[data-nom="${nom}"]`);
  if (existante) {
    existante.hidden = false;
    activerFenetre(existante);
    return;
  }

  const modele = document.getElementById(`fen-${nom}`);
  if (!modele) return;
  const fenetre = construireFenetre(nom, modele);

  // Fenêtres en cascade pour qu'elles ne se cachent pas entièrement.
  const decalage = (zoneFenetres.children.length % 6) * 26;
  fenetre.style.left = `${Math.max(0, Math.min(110 + decalage, window.innerWidth - 340))}px`;
  fenetre.style.top = `${20 + decalage}px`;

  const tache = document.createElement("button");
  tache.className = "tache";
  tache.innerHTML = fenetre.querySelector(".title-bar > img")?.outerHTML ?? "";
  tache.append(fenetre.querySelector(".title-bar-text").cloneNode(true));
  tache.lastChild.className = "";
  tache.addEventListener("click", () => {
    if (!fenetre.hidden && fenetre.classList.contains("active")) reduireFenetre(fenetre);
    else {
      fenetre.hidden = false;
      activerFenetre(fenetre);
    }
  });
  fenetre.tache = tache;

  fenetre.addEventListener("pointerdown", () => activerFenetre(fenetre));
  fenetre.querySelector('[data-action="fermer"]').addEventListener("click", () => fermerFenetre(fenetre));
  fenetre.querySelector('[data-action="reduire"]').addEventListener("click", (e) => {
    e.stopPropagation();
    reduireFenetre(fenetre);
  });
  fenetre.querySelector('[data-action="agrandir"]').addEventListener("click", () => basculerAgrandi(fenetre));
  fenetre.querySelector(".title-bar").addEventListener("dblclick", (e) => {
    if (!e.target.closest("button")) basculerAgrandi(fenetre);
  });
  rendreDeplacable(fenetre);

  zoneFenetres.append(fenetre);
  zoneTaches.append(tache);
  activerFenetre(fenetre);
}

function activerFenetre(fenetre) {
  for (const autre of zoneFenetres.children) {
    const estCelle = autre === fenetre;
    autre.classList.toggle("active", estCelle);
    autre.classList.toggle("inactive", !estCelle);
    autre.tache.classList.toggle("active", estCelle);
  }
  fenetre.style.zIndex = ++zIndexMax;
}

function reduireFenetre(fenetre) {
  fenetre.hidden = true;
  fenetre.classList.remove("active");
  fenetre.tache.classList.remove("active");
}

function basculerAgrandi(fenetre) {
  const agrandie = fenetre.classList.toggle("maximisee");
  fenetre.querySelector('[data-action="agrandir"]').setAttribute("aria-label", agrandie ? "Restore" : "Maximize");
}

function fermerFenetre(fenetre) {
  fenetre.tache.remove();
  fenetre.remove();
}

// Remplace le cadre vidéo par le lecteur YouTube dès que l'identifiant est renseigné.
function integrerYoutube(contenu) {
  const cadre = contenu.querySelector("[data-youtube]");
  const id = cadre?.dataset.youtube;
  if (!id || id === "VIDEO_ID") return;
  cadre.innerHTML = `<iframe src="https://www.youtube-nocookie.com/embed/${encodeURIComponent(id)}"
    title="Noah Baccar" allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe>`;
}

function rendreDeplacable(fenetre) {
  const barre = fenetre.querySelector(".title-bar");
  barre.addEventListener("pointerdown", (e) => {
    if (ecranMobile.matches || fenetre.classList.contains("maximisee") || e.target.closest("button")) return;
    const debutX = e.clientX - fenetre.offsetLeft;
    const debutY = e.clientY - fenetre.offsetTop;
    barre.setPointerCapture(e.pointerId);

    const deplacer = (ev) => {
      // La barre de titre reste toujours attrapable.
      const x = Math.min(Math.max(ev.clientX - debutX, 60 - fenetre.offsetWidth), zoneFenetres.clientWidth - 60);
      const y = Math.min(Math.max(ev.clientY - debutY, 0), zoneFenetres.clientHeight - 30);
      fenetre.style.left = `${x}px`;
      fenetre.style.top = `${y}px`;
    };
    barre.addEventListener("pointermove", deplacer);
    barre.addEventListener("pointerup", () => barre.removeEventListener("pointermove", deplacer), { once: true });
  });
}

// Clics : data-fenetre="nom" ouvre une fenêtre, data-action déclenche une action.
document.addEventListener("click", (e) => {
  const declencheur = e.target.closest("[data-fenetre], [data-action='langue'], [data-action='fermer-session']");
  if (!declencheur) return;
  if (declencheur.dataset.fenetre) ouvrirFenetre(declencheur.dataset.fenetre);
  else if (declencheur.dataset.action === "langue") appliquerLangue(langueActuelle() === "fr" ? "en" : "fr");
  else if (declencheur.dataset.action === "fermer-session") return fermerSession();
  fermerMenu();
});

// ===================== Menu Démarrer =====================
const menu = document.getElementById("menu-demarrer");
const boutonDemarrer = document.getElementById("bouton-demarrer");
const boutonTousProgrammes = document.getElementById("bouton-tous-programmes");
const listeProgrammes = document.getElementById("liste-programmes");

function fermerMenu() {
  menu.hidden = true;
  boutonDemarrer.setAttribute("aria-expanded", "false");
  listeProgrammes.hidden = true;
  boutonTousProgrammes.setAttribute("aria-expanded", "false");
}

boutonDemarrer.addEventListener("click", (e) => {
  e.stopPropagation();
  if (!menu.hidden) return fermerMenu();
  menu.hidden = false;
  boutonDemarrer.setAttribute("aria-expanded", "true");
});

boutonTousProgrammes.addEventListener("click", () => {
  listeProgrammes.hidden = !listeProgrammes.hidden;
  boutonTousProgrammes.setAttribute("aria-expanded", String(!listeProgrammes.hidden));
});

document.addEventListener("pointerdown", (e) => {
  if (!menu.hidden && !menu.contains(e.target) && !boutonDemarrer.contains(e.target)) fermerMenu();
});

document.addEventListener("keydown", (e) => {
  if (e.key !== "Escape") return;
  if (!menu.hidden) return fermerMenu();
  const active = zoneFenetres.querySelector(".fenetre.active:not([hidden])");
  if (active) fermerFenetre(active);
});

// ===================== Horloge =====================
const horloge = document.getElementById("horloge");
function majHorloge() {
  const locale = langueActuelle() === "en" ? "en-US" : "fr-FR";
  horloge.textContent = new Date().toLocaleTimeString(locale, { hour: "2-digit", minute: "2-digit" });
}
setInterval(majHorloge, 15000);

// ===================== Démarrage =====================
let langueMemorisee = "fr";
try { langueMemorisee = localStorage.getItem("langue") || "fr"; } catch {}
appliquerLangue(langueMemorisee);

// Lien direct vers le bureau (pratique pour la démo) : index.html#bureau
function afficherBureauDirectement() {
  terminerIntro();
  for (const [cle, scene] of Object.entries(scenes)) {
    scene.classList.toggle("scene--active", cle === "bureau");
  }
}
window.addEventListener("hashchange", () => {
  if (location.hash === "#bureau") afficherBureauDirectement();
});
if (location.hash === "#bureau") {
  afficherBureauDirectement();
} else {
  relancerMinuteur();
}
