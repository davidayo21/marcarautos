/* ===================================================================
   main.js - MARCARAUTO
   JavaScript general: menu lateral responsive, loader de carga,
   confirmaciones antes de eliminar/finalizar y grafico del dashboard.
=================================================================== */

document.addEventListener("DOMContentLoaded", function () {
  inicializarSidebar();
  inicializarLoader();
  inicializarAutoOcultarAlertas();
  inicializarConfirmaciones();
  inicializarGraficoDashboard();
});

/* --------------------------------------------------------------
   Menu lateral (sidebar) responsive
-------------------------------------------------------------- */
function inicializarSidebar() {
  var boton = document.getElementById("mk-boton-sidebar");
  var sidebar = document.getElementById("mk-sidebar");

  if (!boton || !sidebar) return;

  boton.addEventListener("click", function () {
    sidebar.classList.toggle("mk-sidebar-abierta");
  });

  document.addEventListener("click", function (evento) {
    var esClicFuera = !sidebar.contains(evento.target) && !boton.contains(evento.target);
    if (esClicFuera) {
      sidebar.classList.remove("mk-sidebar-abierta");
    }
  });
}

/* --------------------------------------------------------------
   Loader de carga: se muestra al enviar formularios marcados con
   data-mk-loader="true"
-------------------------------------------------------------- */
function inicializarLoader() {
  var overlay = document.getElementById("mk-loader-overlay");
  if (!overlay) return;

  document.querySelectorAll("form[data-mk-loader]").forEach(function (formulario) {
    formulario.addEventListener("submit", function () {
      if (formulario.checkValidity()) {
        overlay.classList.add("mk-visible");
      }
    });
  });
}

/* --------------------------------------------------------------
   Oculta automaticamente los mensajes flash despues de 4.5s
-------------------------------------------------------------- */
function inicializarAutoOcultarAlertas() {
  document.querySelectorAll(".alert[data-mk-auto-ocultar]").forEach(function (alerta) {
    setTimeout(function () {
      alerta.classList.add("fade");
      setTimeout(function () {
        alerta.remove();
      }, 300);
    }, 4500);
  });
}

/* --------------------------------------------------------------
   Confirmacion antes de acciones destructivas o irreversibles.
   Uso: agregar atributo data-confirm="¿Esta seguro?" al form o boton.
-------------------------------------------------------------- */
function inicializarConfirmaciones() {
  document.querySelectorAll("[data-confirm]").forEach(function (elemento) {
    elemento.addEventListener("click", function (evento) {
      var mensaje = elemento.getAttribute("data-confirm");
      if (!confirm(mensaje)) {
        evento.preventDefault();
      }
    });
  });
}

/* --------------------------------------------------------------
   Grafico de estadisticas del dashboard del tecnico (Chart.js).
   Lee los datos desde el atributo data-* del canvas #mk-grafico-citas.
-------------------------------------------------------------- */
function inicializarGraficoDashboard() {
  var canvas = document.getElementById("mk-grafico-citas");
  if (!canvas || typeof Chart === "undefined") return;

  var etiquetas = JSON.parse(canvas.getAttribute("data-etiquetas") || "[]");
  var valores = JSON.parse(canvas.getAttribute("data-valores") || "[]");

  new Chart(canvas, {
    type: "doughnut",
    data: {
      labels: etiquetas,
      datasets: [
        {
          data: valores,
          backgroundColor: ["#f1c40f", "#3498db", "#2ecc71", "#e53935", "#9aa0ab"],
          borderWidth: 0,
        },
      ],
    },
    options: {
      responsive: true,
      plugins: {
        legend: { position: "bottom", labels: { boxWidth: 12, padding: 16 } },
      },
      cutout: "68%",
    },
  });
}
