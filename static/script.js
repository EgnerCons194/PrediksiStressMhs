// 1. Konfirmasi sebelum menghapus riwayat
document.querySelectorAll(".form-hapus").forEach(function (form) {
  form.addEventListener("submit", function (e) {
    var nama = form.dataset.nama || "data ini";
    if (!confirm("Hapus riwayat prediksi milik " + nama + "? Tindakan ini tidak dapat dibatalkan.")) {
      e.preventDefault();
    }
  });
});

// 2. Kirim form prediksi lewat fetch; hasil lengkap dibuka di TAB BARU
var fp = document.getElementById("form-prediksi");
if (fp) {
  var tampilError = function (pesan) {
    var a = document.getElementById("alert-js");
    a.textContent = pesan;
    a.hidden = false;
    a.scrollIntoView({ behavior: "smooth", block: "center" });
  };
  fp.addEventListener("submit", function (e) {
    e.preventDefault();
    var tombol = fp.querySelector("button[type=submit]");
    var tab = window.open("about:blank", "_blank"); // dibuka sinkron agar tidak diblokir browser
    tombol.disabled = true;
    fetch(fp.action, { method: "POST", body: new FormData(fp), headers: { Accept: "application/json" } })
      .then(function (r) { return r.json(); })
      .then(function (d) {
        if (!d.ok) { throw new Error(d.error); }
        if (tab) { tab.location.href = d.url; } else { window.location.href = d.url; return; }
        window.location.href = "/prediksi?pesan=" +
          encodeURIComponent("Prediksi tersimpan. Hasil lengkap dibuka di tab baru.") + "#riwayat";
      })
      .catch(function (err) {
        if (tab) { tab.close(); }
        tombol.disabled = false;
        tampilError(err.message || "Gagal menghubungi server. Coba lagi.");
      });
  });
}

// 3. Tombol cetak
document.querySelectorAll("[data-print]").forEach(function (b) {
  b.addEventListener("click", function () { window.print(); });
});

// 4. Penghitung pertanyaan yang sudah dijawab
var prog = document.getElementById("progress");
if (prog) {
  var soal = document.querySelectorAll("fieldset.q");
  var hitungJawab = function () {
    var n = 0;
    soal.forEach(function (q) { if (q.querySelector("input:checked")) { n++; } });
    prog.textContent = n + " dari " + soal.length + " pertanyaan terjawab";
  };
  document.addEventListener("change", hitungJawab);
  hitungJawab();
}
