// Grafik Chart.js: donut (distribusi kelas) dan bar horizontal (fitur penting)
function initCharts(root) {
  if (typeof Chart === "undefined") return;
  var css = getComputedStyle(document.documentElement);
  var v = function (n, d) { return css.getPropertyValue(n).trim() || d; };
  Chart.defaults.color = v("--muted", "#5e6f6c");
  Chart.defaults.font.family = '"Public Sans", system-ui, sans-serif';
  var WARNA = { Rendah: "#2f7d4f", Sedang: "#d9972b", Tinggi: "#b3382c" };

  (root || document).querySelectorAll("canvas[data-chart]").forEach(function (el) {
    if (el.dataset.ready) return;
    el.dataset.ready = "1";
    var labels = JSON.parse(el.dataset.labels), values = JSON.parse(el.dataset.values);
    if (el.dataset.chart === "donut") {
      new Chart(el, {
        type: "doughnut",
        data: { labels: labels, datasets: [{ data: values,
          backgroundColor: labels.map(function (l) { return WARNA[l] || "#1b6b66"; }),
          borderColor: v("--card", "#fff"), borderWidth: 2 }] },
        options: { maintainAspectRatio: false, cutout: "58%",
          plugins: { legend: { position: "bottom" } } }
      });
    } else {
      new Chart(el, {
        type: "bar",
        data: { labels: labels, datasets: [{ data: values, backgroundColor: v("--teal", "#1b6b66"), borderRadius: 4 }] },
        options: { indexAxis: "y", maintainAspectRatio: false,
          plugins: { legend: { display: false },
                     tooltip: { callbacks: { label: function (c) { return c.parsed.x + "%"; } } } },
          scales: { x: { grid: { color: v("--line", "#d9e2e0") } }, y: { grid: { display: false } } } }
      });
    }
  });
}
document.addEventListener("DOMContentLoaded", function () { initCharts(document); });
