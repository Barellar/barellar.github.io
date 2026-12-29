// Mobile navigation. Without JavaScript the links simply stay visible.
document.documentElement.classList.add('js');

const menu = document.querySelector('.menu');
const nav = document.querySelector('#nav');

function setOpen(open) {
  nav.classList.toggle('open', open);
  menu.setAttribute('aria-expanded', String(open));
  menu.textContent = open ? 'Close' : 'Menu';
}

menu.addEventListener('click', () => setOpen(!nav.classList.contains('open')));
nav.addEventListener('click', event => {
  if (event.target.closest('a')) setOpen(false);
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && nav.classList.contains('open')) {
    setOpen(false);
    menu.focus();
  }
});
