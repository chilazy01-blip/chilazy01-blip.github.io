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

(() => {
  const dialog = document.querySelector('#image-viewer');
  if (typeof dialog?.showModal !== 'function') return;
  const images = dialog.querySelector('.viewer-images');
  function figure(src, label) {
    const item = document.createElement('figure');
    const image = document.createElement('img');
    image.src = src;
    image.alt = label;
    const caption = document.createElement('figcaption');
    caption.textContent = label;
    item.append(image, caption);
    return item;
  }
  document.addEventListener('click', event => {
    const link = event.target.closest('.enlarge, .compare');
    if (!link || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    const name = link.closest('.sample').querySelector('h3').textContent;
    dialog.querySelector('h2').textContent = name;
    images.replaceChildren(figure(link.dataset.render || link.href, '三维模型渲染'));
    if (link.dataset.render) images.append(figure(link.href, '资产库原配图'));
    dialog.showModal();
  });
})();
