/* ===================================================================
   chatbot.js - MARCARAUTO
   Widget de chat flotante conectado al backend (/cliente/chatbot/*),
   que a su vez usa Gemini para interpretar el mensaje y la base de
   datos para cotizar y agendar mantenimientos.
=================================================================== */

document.addEventListener("DOMContentLoaded", function () {
  var boton = document.getElementById("mk-chat-boton");
  var panel = document.getElementById("mk-chat-panel");
  var cerrar = document.getElementById("mk-chat-cerrar");
  var reiniciarBtn = document.getElementById("mk-chat-reiniciar");
  var form = document.getElementById("mk-chat-form");
  var input = document.getElementById("mk-chat-input");
  var mensajesDiv = document.getElementById("mk-chat-mensajes");
  var escribiendoDiv = document.getElementById("mk-chat-escribiendo");

  if (!boton || !panel || !form) return;

  var yaAbrioAlgunaVez = false;

  boton.addEventListener("click", function () {
    var seAbre = !panel.classList.contains("mk-chat-abierto");
    panel.classList.toggle("mk-chat-abierto");
    if (seAbre) {
      input.focus();
      if (!yaAbrioAlgunaVez) {
        yaAbrioAlgunaVez = true;
        cargarEstadoInicial();
      }
    }
  });

  cerrar.addEventListener("click", function () {
    panel.classList.remove("mk-chat-abierto");
  });

  reiniciarBtn.addEventListener("click", function () {
    fetch("/cliente/chatbot/reiniciar", { method: "POST" }).then(function () {
      mensajesDiv.innerHTML = "";
      agregarMensajeBienvenida();
    });
  });

  form.addEventListener("submit", function (evento) {
    evento.preventDefault();
    var texto = input.value.trim();
    if (!texto) return;

    agregarMensaje(texto, "usuario");
    input.value = "";
    mostrarEscribiendo(true);

    fetch("/cliente/chatbot/mensaje", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ mensaje: texto }),
    })
      .then(function (resp) {
        return resp.json();
      })
      .then(function (datos) {
        mostrarEscribiendo(false);
        agregarMensaje(datos.respuesta, "bot");
      })
      .catch(function () {
        mostrarEscribiendo(false);
        agregarMensaje("Ocurrio un error de conexion. Intente nuevamente.", "bot");
      });
  });

  function cargarEstadoInicial() {
    fetch("/cliente/chatbot/estado")
      .then(function (resp) {
        return resp.json();
      })
      .then(function (datos) {
        mensajesDiv.innerHTML = "";
        if (!datos.habilitado) {
          agregarMensaje(
            "El chatbot todavia no esta configurado en este sistema. " +
              "Use el formulario de 'Agendar cita' o el boton de WhatsApp.",
            "bot"
          );
          return;
        }
        if (datos.historial && datos.historial.length) {
          datos.historial.forEach(function (turno) {
            agregarMensaje(turno.texto, turno.rol === "usuario" ? "usuario" : "bot");
          });
        } else {
          agregarMensajeBienvenida();
        }
      });
  }

  function agregarMensajeBienvenida() {
    agregarMensaje(
      "Hola, soy el asistente de MARCARAUTO. Cuentame la marca, modelo y " +
        "kilometraje de tu vehiculo y te digo que mantenimiento le corresponde " +
        "y su precio. Tambien puedo agendar tu cita.",
      "bot"
    );
  }

  function agregarMensaje(texto, tipo) {
    var burbuja = document.createElement("div");
    burbuja.className = "mk-chat-mensaje mk-chat-" + tipo;
    // Se usa textContent (no innerHTML) para que el mensaje nunca se
    // interprete como HTML, evitando problemas de seguridad.
    burbuja.textContent = texto;
    mensajesDiv.appendChild(burbuja);
    mensajesDiv.scrollTop = mensajesDiv.scrollHeight;
  }

  function mostrarEscribiendo(mostrar) {
    escribiendoDiv.classList.toggle("d-none", !mostrar);
    if (mostrar) {
      mensajesDiv.scrollTop = mensajesDiv.scrollHeight;
    }
  }
});
