document.addEventListener("DOMContentLoaded", () => {
    const formulario = document.getElementById("formEditarEstudiante");

    formulario.addEventListener("submit", (e) => {
        const email = document.getElementById("email").value.trim();

        if (!email.includes("@")) {
            e.preventDefault();
            alert("Ingrese un correo electrónico válido.");
        }
    });
});