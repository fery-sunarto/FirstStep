// Halaman rencana: hitung total waktu dan cegah klik ganda saat AI membuat ulang rencana
(function () {
  const steps = document.querySelectorAll('#planSteps [data-minutes]');
  const total = Array.from(steps).reduce(function (sum, li) {
    return sum + (parseInt(li.dataset.minutes, 10) || 0);
  }, 0);
  const label = document.getElementById('totalTime');
  if (label && total > 0) label.textContent = '≈ ' + total + ' menit total';

  const form = document.querySelector('.js-regenerate');
  if (form) {
    form.addEventListener('submit', function () {
      const button = form.querySelector('button');
      setTimeout(function () {
        button.disabled = true;
        button.textContent = 'Menyusun rencana baru…'; // pembuatan bisa makan beberapa detik
      }, 0);
    });
  }
})();
