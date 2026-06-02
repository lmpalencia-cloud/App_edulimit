function toggleSidebar() {
    const sidebar = document.getElementById('sidebar');
    const main = document.getElementById('mainContent');
    sidebar.classList.toggle('collapsed');
    main.classList.toggle('expanded');
}

function mostrarSeccion(id) {
    document.querySelectorAll('.section').forEach(s => {
        s.classList.remove('active');
    });
    document.getElementById(id).classList.add('active');
    document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
    document.querySelector(`[data-seccion="${id}"]`).classList.add('active');
}

window.onload = function () {
    mostrarSeccion('resumen');
}

function abrirModalActividad() {
    document.getElementById('modalActividad').style.display = 'flex';
    document.getElementById('formActividad').dataset.submitted = false;
    
    // Establecer fecha mínima como hoy
    const today = new Date().toISOString().split('T')[0];
    document.getElementById('fecha_entrega').min = today;
}

function cerrarModalActividad() {
    document.getElementById('modalActividad').style.display = 'none';
    const formActividad = document.getElementById('formActividad');
    formActividad.reset();
    formActividad.dataset.submitted = false;
}

window.onclick = function(event) {

    const modalActividad =
        document.getElementById('modalActividad');

    const modalMaterial =
        document.getElementById('modalMaterial');

    const modalAsistencia =
        document.getElementById('modalAsistencia');

    if (event.target == modalActividad) {
        cerrarModalActividad();
    }

    if (event.target == modalMaterial) {
        cerrarModalMaterial();
    }

    if (event.target == modalAsistencia) {
        cerrarModalAsistencia();
    }
}

// Prevenir envíos duplicados del formulario
document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('formActividad');
    if (form) {
        form.addEventListener('submit', function(e) {
            const submitBtn = form.querySelector('button[type="submit"]');
            if (form.dataset.submitted=='true') {
                e.preventDefault();
                return false;
            }
            form.dataset.submitted = true;
            submitBtn.disabled = true;
            submitBtn.textContent = 'Guardando...';
        });
    }

    const formMaterial = document.getElementById('formMaterial');
    if (formMaterial) {
        formMaterial.addEventListener('submit', function(e) {
            const submitBtn = formMaterial.querySelector('button[type="submit"]');
            if (formMaterial.dataset.submitted=='true') {
                e.preventDefault();
                return false;
            }
            formMaterial.dataset.submitted = true;
            submitBtn.disabled = true;
            submitBtn.textContent = 'Guardando...';
        });
    }

    const formAsistencia = document.getElementById('formAsistencia');
    if (formAsistencia) {
        formAsistencia.addEventListener('submit', function(e) {
            const submitBtn = formAsistencia.querySelector('button[type="submit"]');
            if (formAsistencia.dataset.submitted=='true') {
                e.preventDefault();
                return false;
            }
            formAsistencia.dataset.submitted = true;
            submitBtn.disabled = true;
            submitBtn.textContent = 'Guardando...';
        });
    }
});

function abrirModalMaterial() {
    document.getElementById('modalMaterial').style.display = 'flex';
    document.getElementById('formMaterial').dataset.submitted = false;
}

function cerrarModalMaterial() {
    document.getElementById('modalMaterial').style.display = 'none';
    const formMaterial = document.getElementById('formMaterial');
    formMaterial.reset();
    formMaterial.dataset.submitted = false;
}
function abrirModalAsistencia() {
    document.getElementById('modalAsistencia').style.display = 'flex';
    document.getElementById('formAsistencia').dataset.submitted = false;
}
function cerrarModalAsistencia() {
    document.getElementById('modalAsistencia').style.display = 'none';
    const formAsistencia = document.getElementById('formAsistencia');
    formAsistencia.reset();
    formAsistencia.dataset.submitted = false;
}


function filtrarEstudiantes() {
    const input = document.getElementById('buscarEstudiante');
    const tabla = document.getElementById('tablaEstudiantes');
    const filas = tabla.getElementsByTagName('tr');
    const filtro = input.value.toLowerCase();

    for (let i = 1; i < filas.length; i++) {
        const fila = filas[i];
        const celdas = fila.getElementsByTagName('td');
        
        if (celdas.length > 0) {
            const nombre = celdas[1].textContent.toLowerCase();
            const apellido = celdas[2].textContent.toLowerCase();
            const curso = celdas[3].textContent.toLowerCase();
            const materia = celdas[4].textContent.toLowerCase();
            
            if (nombre.includes(filtro) || apellido.includes(filtro) || curso.includes(filtro) || materia.includes(filtro)) {
                fila.style.display = '';
            } else {
                fila.style.display = 'none';
            }
        }
    }
}

function cargarAlertas() {
    const modal = document.getElementById('modalAlertas');
    const container = document.getElementById('alertasContainer');
    
    container.innerHTML = '<div class="cargando">Cargando alertas...</div>';
    modal.classList.add('active');
    
    fetch('/estudiante/get_alertas')
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                container.innerHTML = '<div class="sin-alertas"><p>Error al cargar alertas</p></div>';
                return;
            }
            
            // Actualizar el badge de alertas
            const badge = document.getElementById('alertaCount');
            badge.textContent = data.total;
            
            if (data.total === 0) {
                container.innerHTML = `
                    <div class="sin-alertas">
                        <svg xmlns="http://www.w3.org/2000/svg" fill="currentColor" viewBox="0 0 16 16">
                            <path d="M8 15A7 7 0 1 1 8 1a7 7 0 0 1 0 14zm0 1A8 8 0 1 0 8 0a8 8 0 0 0 0 16z"/>
                            <path d="m10.97 4.97-.02.02-3.6 3.85-1.63-1.73a.75.75 0 1 0-1.08 1.04l2.5 2.5a.75.75 0 0 0 1.08-.02l4.5-4.84a.75.75 0 0 0-1.08-1.04z"/>
                        </svg>
                        <p>¡Excelente! No tienes alertas de calificación.</p>
                    </div>
                `;
                return;
            }
            
            let html = '';
            data.alertas.forEach(alerta => {
                const promedio = parseFloat(alerta.promedio);
                const classMaterial = promedio < 2.0 ? 'critica' : '';
                html += `
                    <div class="alerta-item">
                        <div class="alerta-info">
                            <h4>📚 ${alerta.materia}</h4>
                            <p class="alerta-materia">Promedio de calificación</p>
                        </div>
                        <div class="alerta-promedio">${promedio.toFixed(2)}</div>
                    </div>
                `;
            });
            container.innerHTML = html;
        })
        .catch(error => {
            console.error('Error:', error);
            container.innerHTML = '<div class="sin-alertas"><p>Error al cargar alertas</p></div>';
        });
}

// Función para actualizar solo el badge sin abrir el modal
function actualizarBadgeAlertas() {
    fetch('/estudiante/get_alertas')
        .then(response => response.json())
        .then(data => {
            const badge = document.getElementById('alertaCount');
            badge.textContent = data.total;
        })
        .catch(error => console.error('Error:', error));
}

function cerrarModalAlertas() {
    const modal = document.getElementById('modalAlertas');
    modal.classList.remove('active');
}

// Cerrar modal al hacer clic fuera
window.addEventListener('click', function(event) {
    const modal = document.getElementById('modalAlertas');
    if (event.target === modal) {
        cerrarModalAlertas();
    }
});

// Solo actualizar el badge al cargar la página (sin abrir modal)
window.addEventListener('load', function() {
    actualizarBadgeAlertas();
});