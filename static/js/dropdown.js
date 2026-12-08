// Dropdown buatan sendiri (menggantikan tampilan <select> bawaan browser).
// Hanya untuk <select data-fancy>. <select> aslinya tetap ada dan tetap dipakai
// skrip lain (dashboard.js membaca select.value dan mendengarkan event "change").
(function () {
  document.querySelectorAll('select[data-fancy]').forEach(function (select) {
    // ----- Bangun elemen -----
    const wrap = document.createElement('div');
    wrap.className = 'fs-dd';

    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'fs-select fs-dd__button';
    button.setAttribute('aria-haspopup', 'listbox');
    button.setAttribute('aria-expanded', 'false');
    const label = select.id ? document.querySelector('label[for="' + select.id + '"]') : null;
    if (label) {
      if (!label.id) label.id = select.id + '-label';
      button.setAttribute('aria-labelledby', label.id);
    }

    const menu = document.createElement('ul');
    menu.className = 'fs-dd__menu';
    menu.setAttribute('role', 'listbox');
    menu.tabIndex = -1;
    menu.hidden = true;

    const options = Array.from(select.options).map(function (opt) {
      const li = document.createElement('li');
      li.className = 'fs-dd__option';
      li.setAttribute('role', 'option');
      li.dataset.value = opt.value;
      li.textContent = opt.textContent;
      menu.appendChild(li);
      return li;
    });

    // Sisipkan sebelum select, lalu sembunyikan select asli secara visual
    select.parentNode.insertBefore(wrap, select);
    wrap.appendChild(button);
    wrap.appendChild(menu);
    wrap.appendChild(select);
    select.classList.add('fs-dd__native');
    select.tabIndex = -1;
    select.setAttribute('aria-hidden', 'true');

    let active = -1; // indeks opsi yang sedang disorot keyboard

    function selectedIndex() { return select.selectedIndex < 0 ? 0 : select.selectedIndex; }

    // Samakan teks tombol dan tanda centang dengan nilai select
    function sync() {
      const index = selectedIndex();
      button.textContent = select.options[index].textContent;
      options.forEach(function (li, i) {
        li.setAttribute('aria-selected', i === index ? 'true' : 'false');
      });
    }

    function highlight(index) {
      active = Math.max(0, Math.min(options.length - 1, index));
      options.forEach(function (li, i) { li.classList.toggle('is-active', i === active); });
      options[active].scrollIntoView({block: 'nearest'});
    }

    function open() {
      menu.hidden = false;
      button.setAttribute('aria-expanded', 'true');
      highlight(selectedIndex());
      menu.focus();
    }

    function close(returnFocus) {
      menu.hidden = true;
      button.setAttribute('aria-expanded', 'false');
      if (returnFocus) button.focus();
    }

    function choose(index) {
      if (select.selectedIndex !== index) {
        select.selectedIndex = index;
        // Beri tahu skrip lain (dashboard.js) bahwa pilihan berubah
        select.dispatchEvent(new Event('change', {bubbles: true}));
      }
      sync();
      close(true);
    }

    // ----- Interaksi -----
    button.addEventListener('click', function () { menu.hidden ? open() : close(true); });
    button.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); open(); }
    });
    options.forEach(function (li, i) {
      li.addEventListener('click', function () { choose(i); });
      li.addEventListener('mousemove', function () { highlight(i); });
    });
    menu.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowDown') { e.preventDefault(); highlight(active + 1); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); highlight(active - 1); }
      else if (e.key === 'Home') { e.preventDefault(); highlight(0); }
      else if (e.key === 'End') { e.preventDefault(); highlight(options.length - 1); }
      else if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); choose(active); }
      else if (e.key === 'Escape') { e.preventDefault(); close(true); }
      else if (e.key === 'Tab') { close(false); }
    });
    // Klik di luar menutup menu
    document.addEventListener('click', function (e) { if (!wrap.contains(e.target)) close(false); });
    // Kalau nilai select diubah dari skrip lain, tampilan ikut berubah
    select.addEventListener('change', sync);

    sync();
  });
})();
