// Arbeitsblatt drucken: alles so anpassen, dass es auf genau eine A4-Seite passt.
// 1. Schreiblinien und Notenbilder stufenweise etwas verkleinern,
// 2. falls nötig, das ganze Blatt verkleinern.
(function () {
  var MM = 96 / 25.4;
  var HOEHE = 273 * MM;   // A4 (297 mm) minus Rand oben und unten
  var wurzel = document.documentElement;
  var STUFEN = [[7.5, 1], [7, 0.85], [6.5, 0.75], [6, 0.62]];

  function passen() {
    var blatt = document.querySelector(".druckblatt");
    if (!blatt) return;
    var linien = blatt.querySelectorAll(".schreibzeilen");
    wurzel.classList.add("druck-messen");

    function passt(z) {
      wurzel.style.setProperty("--druck-zoom", String(z));
      return blatt.getBoundingClientRect().height * z <= HOEHE * 0.97;
    }
    function stufe(st) {
      wurzel.style.setProperty("--db-zeile", st[0] + "mm");
      wurzel.style.setProperty("--db-noten", String(st[1]));
      for (var k = 0; k < linien.length; k++) {
        var n = parseFloat(linien[k].style.getPropertyValue("--zeilen")) || 4;
        linien[k].style.setProperty("--zeilen-druck", String(Math.max(2, Math.ceil(n * st[1] - 0.01))));
      }
    }

    for (var j = 0; j < STUFEN.length; j++) {
      stufe(STUFEN[j]);
      if (passt(0.88)) break;
    }
    var z = 1;
    if (!passt(1)) {
      var lo = 0.45, hi = 1;
      for (var i = 0; i < 9; i++) {
        var m = (lo + hi) / 2;
        if (passt(m)) lo = m; else hi = m;
      }
      z = lo;
    }
    wurzel.style.setProperty("--druck-zoom", String(Math.floor(z * 1000) / 1000));
    wurzel.classList.remove("druck-messen");
  }

  window.addEventListener("beforeprint", passen);
  window.druckblattDrucken = function () { passen(); window.print(); };
})();
