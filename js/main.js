// =========================================================
// HYPSIGN — petits scripts du site (menu mobile, carrousel, vidéo)
// =========================================================

// --- Menu mobile : le bouton ☰ ouvre/ferme la liste ---
const menu = document.querySelector('.menu');
const menuBouton = document.querySelector('.menu-bouton');
if (menu && menuBouton) {
  menuBouton.addEventListener('click', () => {
    const ouvert = menu.classList.toggle('ouvert');
    menuBouton.setAttribute('aria-expanded', ouvert);
  });
  menu.querySelectorAll('a').forEach(a => a.addEventListener('click', () => menu.classList.remove('ouvert')));
}

// --- Carrousel : une vidéo à la fois, flèches + points ---
const carrousel = document.querySelector('.carrousel');
if (carrousel) {
  const rail = carrousel.querySelector('.rail');
  const diapos = [...rail.children];
  const points = carrousel.querySelector('.points');
  let index = 0;

  diapos.forEach((_, i) => {
    const p = document.createElement('button');
    p.setAttribute('aria-label', 'Vidéo ' + (i + 1));
    p.addEventListener('click', () => aller(i));
    points.appendChild(p);
  });

  function aller(i) {
    index = (i + diapos.length) % diapos.length;   // boucle au début/à la fin
    rail.style.transform = `translateX(-${index * 100}%)`;
    [...points.children].forEach((p, j) => p.classList.toggle('actif', j === index));
  }
  carrousel.querySelector('.prec').addEventListener('click', () => aller(index - 1));
  carrousel.querySelector('.suiv').addEventListener('click', () => aller(index + 1));

  // glisser au doigt sur mobile
  let departX = null;
  rail.addEventListener('touchstart', e => { departX = e.touches[0].clientX; }, { passive: true });
  rail.addEventListener('touchend', e => {
    if (departX === null) return;
    const dx = e.changedTouches[0].clientX - departX;
    if (Math.abs(dx) > 40) aller(index + (dx < 0 ? 1 : -1));
    departX = null;
  });

  aller(0);
}

// --- Fenêtre vidéo : un clic sur une miniature lance la vidéo YouTube ---
const lightbox = document.querySelector('.lightbox');
if (lightbox) {
  const iframe = lightbox.querySelector('iframe');
  const fermer = () => { lightbox.classList.remove('ouvert'); iframe.src = ''; };

  document.querySelectorAll('[data-youtube]').forEach(el => {
    el.addEventListener('click', () => {
      iframe.src = `https://www.youtube.com/embed/${el.dataset.youtube}?autoplay=1&rel=0`;
      lightbox.classList.add('ouvert');
    });
  });
  lightbox.querySelector('.fermer').addEventListener('click', fermer);
  lightbox.addEventListener('click', e => { if (e.target === lightbox) fermer(); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') fermer(); });
}
