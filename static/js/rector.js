// RECTOR DASHBOARD JAVASCRIPT

function mostrarSeccion(seccion) {
    // Ocultar todas las secciones
    const secciones = document.querySelectorAll('.section');
    secciones.forEach(s => s.classList.remove('active'));
    
    // Mostrar la seccion seleccionada
    const seccionActual = document.getElementById(seccion);
    if (seccionActual) {
        seccionActual.classList.add('active');
    }
    
    // Actualizar navegación
    const navItems = document.querySelectorAll('.nav-item');
    navItems.forEach(item => item.classList.remove('active'));
    document.querySelector(`[data-seccion="${seccion}"]`).classList.add('active');
}

function toggleSidebar() {
    const sidebar = document.getElementById('sidebar');
    sidebar.classList.toggle('active');
}

// Mostrar la primera sección al cargar
document.addEventListener('DOMContentLoaded', () => {
    mostrarSeccion('resumen');
});
