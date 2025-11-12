document.getElementById("procesarBtn").addEventListener("click", async function () {
 const form = document.getElementById("formulario");
  const formData = new FormData(form);
  const response = await fetch("/procesar", {
    method: "POST",
    body: formData
  });

  const data = await response.json();

  // Mostrar imagen procesada
  document.getElementById("imagenProcesada").src = data.imagen_procesada + "?t=" + new Date().getTime();

  // Mostrar conteo de objetos
  let texto = "Conteo de objetos detectados:\n";
  for (const [objeto, cantidad] of Object.entries(data.resultado)) {
    texto += `${objeto}: ${cantidad}\n`;
  }
  document.getElementById("conteo").textContent = texto;
});