// Filter daftar tugas di dashboard (Semua / Belum selesai / Selesai), tanpa memuat ulang halaman
(function () {
  const select = document.getElementById('taskFilter');
  const list = document.getElementById('taskList');
  if (!select || !list) return;
  const empty = document.getElementById('filterEmpty');
  const KEY = 'fs-task-filter';

  function apply(value) {
    let visible = 0;
    list.querySelectorAll('li[data-status]').forEach(function (li) {
      const show = value === 'all' || li.dataset.status === value;
      li.hidden = !show;
      if (show) visible += 1;
    });
    if (empty) empty.hidden = visible !== 0;
  }

  // Ingat pilihan filter; storage bisa diblokir browser, jadi dibungkus try/catch
  try {
    const saved = sessionStorage.getItem(KEY);
    if (saved && Array.from(select.options).some(function (o) { return o.value === saved; })) {
      select.value = saved;
    }
  } catch (e) { /* abaikan */ }

  select.addEventListener('change', function () {
    try { sessionStorage.setItem(KEY, select.value); } catch (e) { /* abaikan */ }
    apply(select.value);
  });
  apply(select.value);
})();
