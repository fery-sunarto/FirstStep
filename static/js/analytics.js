// Mengatur lebar batang relatif terhadap nilai terbesar di grup yang sama (jenis tugas)
(function () {
  document.querySelectorAll('[data-bar-group="horizontal"]').forEach(function (group) {
    const bars = Array.from(group.querySelectorAll('[data-bar]'));
    const max = Math.max.apply(null, bars.map(function (b) { return Number(b.dataset.bar) || 0; }));
    bars.forEach(function (bar) {
      const pct = max > 0 ? ((Number(bar.dataset.bar) || 0) / max) * 100 : 0;
      // requestAnimationFrame agar transisi CSS berjalan dari 0
      requestAnimationFrame(function () { bar.style.width = pct + '%'; });
    });
  });
})();
