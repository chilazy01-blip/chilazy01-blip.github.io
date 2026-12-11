(() => {
  const categories = [...document.querySelectorAll('.category')];
  const links = [...document.querySelectorAll('aside nav a')];
  const picker = document.querySelector('#picker');
  function selectCategory() {
    const target = document.getElementById(location.hash.slice(1));
    const active = target?.closest('.category') || categories[0];
    categories.forEach(section => { section.hidden = section !== active; });
    links.forEach(link => {
      if (link.hash === '#' + active.id) link.setAttribute('aria-current', 'page');
      else link.removeAttribute('aria-current');
    });
    picker.value = active.id;
  }
  picker.addEventListener('change', () => { location.hash = picker.value; });
  window.addEventListener('hashchange', selectCategory);
  picker.parentElement.hidden = false;
  document.body.classList.add('enhanced');
  selectCategory();
})();
