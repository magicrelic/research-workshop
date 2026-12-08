const button = document.querySelector('.menu');
const contents = document.querySelector('#contents');
const mobile = window.matchMedia('(max-width: 700px)');

function setMenu(open) {
  button.setAttribute('aria-expanded', String(open));
  contents.classList.toggle('open', open);
}
button.addEventListener('click', () => setMenu(button.getAttribute('aria-expanded') === 'false'));
contents.addEventListener('click', event => {
  if (event.target.closest('a') && mobile.matches) setMenu(false);
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && contents.classList.contains('open')) {
    setMenu(false);
    button.focus();
  }
});
mobile.addEventListener('change', () => setMenu(false));
