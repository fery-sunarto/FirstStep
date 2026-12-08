// Menampilkan modal reward dari data JSON yang dikirim server
function showReward(data) {
  let text = 'Total badge: ' + data.total_badges + '.';
  if (data.grade_up) {
    text += ' Grade naik: ' + data.previous_grade + ' → ' + data.grade;
  }
  // textContent aman dari penyisipan HTML
  document.getElementById('rewardText').textContent = text;
  new bootstrap.Modal(document.getElementById('rewardModal')).show();
}

// Pesan singkat di bawah layar (pengganti alert); dipakai juga oleh microtask.js dan focus.js
function showToast(message) {
  const old = document.querySelector('.fs-toast');
  if (old) old.remove();
  const el = document.createElement('div');
  el.className = 'fs-toast';
  el.setAttribute('role', 'status');
  el.textContent = message;
  document.body.appendChild(el);
  setTimeout(function () { el.remove(); }, 4000);
}
