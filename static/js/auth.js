// Tombol "Tampilkan/Sembunyikan" untuk kolom kata sandi.
(function () {
  document.querySelectorAll('.fs-pw__toggle').forEach(function (btn) {
    var input = document.getElementById(btn.getAttribute('aria-controls'));
    if (!input) return;
    btn.addEventListener('click', function () {
      var show = input.type === 'password';
      input.type = show ? 'text' : 'password';
      btn.textContent = show ? 'Sembunyikan' : 'Tampilkan';
      btn.setAttribute('aria-pressed', show ? 'true' : 'false');
    });
  });
})();
