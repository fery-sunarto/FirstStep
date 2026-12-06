// Mencentang micro-task lewat fetch, tanpa memuat ulang halaman
(function () {
  const boxes = document.querySelectorAll('.js-microtask');
  if (!boxes.length) return;
  const csrfInput = document.querySelector('[name=csrfmiddlewaretoken]');

  // "2 dari 5 langkah selesai"
  function updateCount(done, total) {
    const el = document.getElementById('stepCount');
    if (el) el.textContent = done + ' dari ' + total + ' langkah selesai';
  }
  function countFromDom() {
    const all = document.querySelectorAll('.js-microtask');
    updateCount(document.querySelectorAll('.js-microtask:checked').length, all.length);
  }

  function setProgress(percent) {
    const bar = document.querySelector('.js-progress');
    const track = document.querySelector('.js-progress-track');
    const label = document.querySelector('.js-progress-label');
    if (bar) bar.style.width = percent + '%';
    if (track) track.setAttribute('aria-valuenow', percent);
    if (label) label.textContent = percent + '%';
  }

  boxes.forEach(function (box) {
    box.addEventListener('change', async function () {
      box.disabled = true; // cegah klik ganda selama menunggu server
      try {
        const response = await fetch(box.dataset.url, {
          method: 'POST',
          // CSRF token wajib untuk semua request POST di Django
          headers: {'X-CSRFToken': csrfInput.value},
        });
        if (!response.ok) throw new Error(response.status);
        const data = await response.json();

        // Samakan tampilan dengan data dari server
        box.checked = data.is_done;
        const row = box.closest('.fs-step');
        if (row) row.classList.toggle('is-done', data.is_done);
        setProgress(data.progress);
        updateCount(data.done, data.total);

        const status = document.getElementById('taskStatus');
        if (status) {
          status.textContent = data.status === 'selesai' ? 'Selesai' : 'Aktif';
          status.classList.toggle('fs-tag--done', data.status === 'selesai');
        }

        // Beri tahu timer fokus agar daftar langkahnya ikut diperbarui
        document.dispatchEvent(new CustomEvent('fs:step-toggled', {
          detail: {id: row && row.dataset.stepId, isDone: data.is_done},
        }));

        if (data.completed) showReward(data);
      } catch (error) {
        box.checked = !box.checked; // kembalikan centang jika gagal
        showToast('Gagal menyimpan. Muat ulang halaman lalu coba lagi.');
      } finally {
        box.disabled = false;
      }
    });
  });

  countFromDom();
})();
