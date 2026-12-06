// Halaman check-in: cegah klik ganda dan beri tahu pengguna bahwa rencana sedang dibuat
(function () {
  const form = document.getElementById('checkinForm');
  const button = document.getElementById('checkinSubmit');
  if (!form || !button) return;
  form.addEventListener('submit', function () {
    // Jangan nonaktifkan jika belum ada hambatan terpilih: server akan menolak dan menampilkan pesan
    if (!form.querySelector('input[name="barriers"]:checked')) return;
    // setTimeout supaya nilai form tetap ikut terkirim sebelum tombol dinonaktifkan
    setTimeout(function () {
      button.disabled = true;
      button.textContent = 'Menyusun rencana…';
    }, 0);
  });
})();
