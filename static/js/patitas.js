/* Campos de cantidad: siempre deben llevar un número válido para poder enviarse. */
document.addEventListener("DOMContentLoaded", function () {
  document.querySelectorAll("input[data-cantidad]").forEach(function (campo) {
    var minimo = parseInt(campo.min, 10);
    if (isNaN(minimo)) { minimo = 1; }
    var maximo = campo.max !== "" ? parseInt(campo.max, 10) : null;
    var inicial = parseInt(campo.defaultValue, 10);
    if (isNaN(inicial)) { inicial = minimo; }

    // Deja el valor dentro de los límites; si está vacío o no es número, vuelve al valor inicial.
    function corregir() {
      var n = parseInt(campo.value, 10);
      if (isNaN(n)) { n = inicial; }
      if (n < minimo) { n = minimo; }
      if (maximo !== null && n > maximo) { n = maximo; }
      campo.value = n;
    }

    campo.addEventListener("change", corregir);
    campo.addEventListener("blur", corregir);
    if (campo.form) { campo.form.addEventListener("submit", corregir); }

    // Botones − y + (solo en el detalle del producto).
    var contenedor = campo.closest(".selector-cantidad");
    if (contenedor) {
      contenedor.querySelectorAll("[data-paso]").forEach(function (boton) {
        boton.addEventListener("click", function () {
          var actual = parseInt(campo.value, 10);
          if (isNaN(actual)) { actual = inicial; }
          campo.value = actual + parseInt(boton.dataset.paso, 10);
          corregir();
        });
      });
    }
  });
});
