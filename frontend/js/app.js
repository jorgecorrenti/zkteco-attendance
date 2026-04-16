/**
 * ZKTeco Attendance - Frontend Application
 *
 * Aplicacion SPA que se comunica con el backend Flask
 * para gestionar el reloj de asistencia MB360.
 */

// ============================================================
// CONFIGURACION
// ============================================================

// URL del backend (en Docker, el nginx hace proxy a este puerto)
const API_BASE = "/api";

// Variable para almacenar los registros de asistencia (para exportar CSV)
let registrosAsistencia = [];

// ============================================================
// NAVEGACION DEL MENU
// ============================================================

/**
 * Inicializa el menu lateral.
 * Al hacer click en un item, oculta todas las secciones y
 * muestra solo la correspondiente al data-section del item.
 */
document.querySelectorAll(".menu-item").forEach((item) => {
    item.addEventListener("click", () => {
        // Desactivar todos los items del menu
        document.querySelectorAll(".menu-item").forEach((i) => i.classList.remove("active"));
        // Activar el item clickeado
        item.classList.add("active");

        // Ocultar todas las secciones
        document.querySelectorAll(".section").forEach((s) => s.classList.remove("active"));
        // Mostrar la seccion correspondiente
        const seccion = item.getAttribute("data-section");
        document.getElementById("sec-" + seccion).classList.add("active");
    });
});

// ============================================================
// UTILIDADES
// ============================================================

/**
 * Realiza una peticion HTTP al backend.
 * Centraliza el manejo de errores y parseo de JSON.
 */
async function apiCall(endpoint, method = "GET", body = null) {
    const options = {
        method,
        headers: { "Content-Type": "application/json" },
    };

    if (body) {
        options.body = JSON.stringify(body);
    }

    const response = await fetch(API_BASE + endpoint, options);
    const data = await response.json();

    if (!data.ok) {
        throw new Error(data.mensaje || "Error desconocido");
    }

    return data;
}

/**
 * Muestra una notificacion toast en la esquina superior derecha.
 * Tipos: "success", "error", "warning", "info"
 * Se auto-elimina despues de 4 segundos.
 */
function mostrarToast(mensaje, tipo = "info") {
    const container = document.getElementById("toast-container");
    const toast = document.createElement("div");
    toast.className = "toast " + tipo;
    toast.textContent = mensaje;
    container.appendChild(toast);

    // Eliminar despues de 4 segundos
    setTimeout(() => {
        toast.style.opacity = "0";
        toast.style.transition = "opacity 0.3s";
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}

/**
 * Muestra un modal de confirmacion antes de ejecutar una accion peligrosa.
 * Retorna una Promise que se resuelve si el usuario confirma.
 */
function confirmar(titulo, mensaje) {
    return new Promise((resolve) => {
        document.getElementById("modal-title").textContent = titulo;
        document.getElementById("modal-message").textContent = mensaje;
        document.getElementById("modal-overlay").style.display = "flex";

        const btnConfirm = document.getElementById("modal-confirm");
        // Clonar el boton para eliminar listeners anteriores
        const nuevoBtn = btnConfirm.cloneNode(true);
        btnConfirm.parentNode.replaceChild(nuevoBtn, btnConfirm);

        nuevoBtn.addEventListener("click", () => {
            cerrarModal();
            resolve(true);
        });
    });
}

/** Cierra el modal de confirmacion. */
function cerrarModal() {
    document.getElementById("modal-overlay").style.display = "none";
}

/**
 * Actualiza el indicador visual de estado de conexion
 * en el header (circulo verde/rojo + texto).
 */
function actualizarEstado(conectado) {
    const dot = document.getElementById("status-indicator");
    const text = document.getElementById("status-text");

    if (conectado) {
        dot.className = "status-dot connected";
        text.textContent = "Conectado";
    } else {
        dot.className = "status-dot disconnected";
        text.textContent = "Desconectado";
    }

    // Habilitar/deshabilitar botones segun estado
    document.getElementById("btn-connect").disabled = conectado;
    document.getElementById("btn-disconnect").disabled = !conectado;
    document.getElementById("btn-restart").disabled = !conectado;
}

// ============================================================
// DISPOSITIVO
// ============================================================

/**
 * Conecta al dispositivo ZKTeco usando la IP y puerto del formulario.
 * Si la conexion es exitosa, muestra la info del dispositivo.
 */
async function conectarDispositivo() {
    const ip = document.getElementById("device-ip").value.trim();
    const port = parseInt(document.getElementById("device-port").value);

    if (!ip) {
        mostrarToast("Ingrese la IP del dispositivo", "warning");
        return;
    }

    try {
        mostrarToast("Conectando a " + ip + ":" + port + "...", "info");
        const data = await apiCall("/device/connect", "POST", { ip, port });

        actualizarEstado(true);
        mostrarInfoDispositivo(data.info);
        mostrarToast("Conectado exitosamente", "success");

    } catch (e) {
        mostrarToast("Error: " + e.message, "error");
    }
}

/** Desconecta del dispositivo. */
async function desconectarDispositivo() {
    try {
        await apiCall("/device/disconnect", "POST");
        actualizarEstado(false);
        document.getElementById("device-info-card").style.display = "none";
        mostrarToast("Desconectado", "success");

    } catch (e) {
        mostrarToast("Error: " + e.message, "error");
    }
}

/**
 * Reinicia el dispositivo. Pide confirmacion primero porque
 * la conexion se pierde despues del reinicio.
 */
async function reiniciarDispositivo() {
    await confirmar(
        "Reiniciar Dispositivo",
        "El dispositivo se reiniciara y la conexion se perdera. Continuar?"
    );

    try {
        await apiCall("/device/restart", "POST");
        actualizarEstado(false);
        document.getElementById("device-info-card").style.display = "none";
        mostrarToast("Dispositivo reiniciado", "warning");

    } catch (e) {
        mostrarToast("Error: " + e.message, "error");
    }
}

/**
 * Muestra la informacion del dispositivo en una grilla de cards.
 * Recibe un objeto con las propiedades del dispositivo.
 */
function mostrarInfoDispositivo(info) {
    const container = document.getElementById("device-info");
    const card = document.getElementById("device-info-card");

    // Mapeo de campos a etiquetas en espanol
    const campos = {
        firmware: "Firmware",
        serial: "Numero de Serie",
        nombre: "Nombre",
        mac: "Direccion MAC",
        plataforma: "Plataforma",
        usuarios_registrados: "Usuarios Registrados",
        registros_asistencia: "Registros de Asistencia",
    };

    container.innerHTML = "";
    for (const [key, label] of Object.entries(campos)) {
        if (info[key] !== undefined) {
            container.innerHTML += `
                <div class="info-item">
                    <div class="label">${label}</div>
                    <div class="value">${info[key] || "N/A"}</div>
                </div>`;
        }
    }

    card.style.display = "block";
}

// ============================================================
// USUARIOS
// ============================================================

/**
 * Obtiene y muestra la lista de usuarios registrados en el dispositivo.
 * Llena la tabla con los datos y agrega boton de eliminar a cada fila.
 */
async function listarUsuarios() {
    try {
        const data = await apiCall("/users/");
        const tbody = document.getElementById("users-body");
        document.getElementById("user-count").textContent = data.total;

        if (data.usuarios.length === 0) {
            tbody.innerHTML = '<tr><td colspan="5" class="empty-msg">No hay usuarios registrados</td></tr>';
            return;
        }

        // Mapeo de privilegios numericos a texto legible
        const privilegios = { 0: "Usuario", 14: "Admin" };

        tbody.innerHTML = data.usuarios
            .map(
                (u) => `
                <tr>
                    <td>${u.uid}</td>
                    <td>${u.user_id || "-"}</td>
                    <td>${u.nombre}</td>
                    <td>${privilegios[u.privilegio] || u.privilegio}</td>
                    <td>
                        <button class="btn btn-danger btn-sm" onclick="eliminarUsuario(${u.uid}, '${u.nombre}')">
                            Eliminar
                        </button>
                    </td>
                </tr>`
            )
            .join("");

    } catch (e) {
        mostrarToast("Error: " + e.message, "error");
    }
}

/**
 * Crea un nuevo usuario en el dispositivo.
 * Lee los valores del formulario y envia al backend.
 */
async function crearUsuario() {
    const uid = document.getElementById("user-uid").value;
    const nombre = document.getElementById("user-name").value.trim();
    const user_id = document.getElementById("user-id").value.trim();
    const privilegio = document.getElementById("user-privilege").value;

    if (!uid || !nombre) {
        mostrarToast("UID y Nombre son obligatorios", "warning");
        return;
    }

    try {
        await apiCall("/users/", "POST", {
            uid: parseInt(uid),
            nombre,
            user_id,
            privilegio: parseInt(privilegio),
        });

        mostrarToast("Usuario '" + nombre + "' creado", "success");

        // Limpiar formulario y refrescar lista
        document.getElementById("user-uid").value = "";
        document.getElementById("user-name").value = "";
        document.getElementById("user-id").value = "";
        listarUsuarios();

    } catch (e) {
        mostrarToast("Error: " + e.message, "error");
    }
}

/**
 * Elimina un usuario del dispositivo. Pide confirmacion primero.
 */
async function eliminarUsuario(uid, nombre) {
    await confirmar(
        "Eliminar Usuario",
        "Se eliminara el usuario '" + nombre + "' (UID: " + uid + ") del dispositivo. Continuar?"
    );

    try {
        await apiCall("/users/" + uid, "DELETE");
        mostrarToast("Usuario eliminado", "success");
        listarUsuarios();

    } catch (e) {
        mostrarToast("Error: " + e.message, "error");
    }
}

// ============================================================
// ASISTENCIA
// ============================================================

/**
 * Obtiene los registros de asistencia, opcionalmente filtrados
 * por fecha y/o ID de usuario.
 */
async function listarAsistencia() {
    try {
        // Construir query string con los filtros
        const params = new URLSearchParams();
        const fecha = document.getElementById("filter-date").value;
        const userId = document.getElementById("filter-user").value.trim();

        if (fecha) params.set("fecha", fecha);
        if (userId) params.set("user_id", userId);

        const query = params.toString() ? "?" + params.toString() : "";
        const data = await apiCall("/attendance/" + query);

        registrosAsistencia = data.registros;
        document.getElementById("attendance-count").textContent = data.total;

        const tbody = document.getElementById("attendance-body");

        if (data.registros.length === 0) {
            tbody.innerHTML = '<tr><td colspan="5" class="empty-msg">No hay registros para los filtros seleccionados</td></tr>';
            return;
        }

        // Mapeo de estados y tipos de fichada
        const estados = { 0: "Entrada", 1: "Salida", 2: "Entrada 2", 3: "Salida 2" };
        const tipos = { 0: "Normal", 1: "Overtime", 2: "Descanso", 3: "Otro" };

        tbody.innerHTML = data.registros
            .map(
                (r) => `
                <tr>
                    <td>${r.user_id}</td>
                    <td>${r.fecha}</td>
                    <td>${r.hora}</td>
                    <td>${estados[r.estado] || r.estado}</td>
                    <td>${tipos[r.tipo] || r.tipo}</td>
                </tr>`
            )
            .join("");

    } catch (e) {
        mostrarToast("Error: " + e.message, "error");
    }
}

/**
 * Elimina todos los registros de asistencia del dispositivo.
 * Requiere doble confirmacion por ser una operacion irreversible.
 */
async function limpiarAsistencia() {
    await confirmar(
        "ATENCION: Eliminar TODOS los Registros",
        "Esta accion eliminara TODOS los registros de asistencia del dispositivo. Esta operacion es IRREVERSIBLE. Continuar?"
    );

    try {
        await apiCall("/attendance/clear?confirmar=si", "DELETE");
        mostrarToast("Registros eliminados", "success");
        listarAsistencia();

    } catch (e) {
        mostrarToast("Error: " + e.message, "error");
    }
}

/**
 * Exporta los registros de asistencia actualmente visibles a un archivo CSV.
 * Genera el archivo y lo descarga automaticamente en el navegador.
 */
function exportarCSV() {
    if (registrosAsistencia.length === 0) {
        mostrarToast("No hay registros para exportar", "warning");
        return;
    }

    // Encabezados del CSV
    const headers = ["ID Usuario", "Fecha", "Hora", "Estado", "Tipo"];
    const estados = { 0: "Entrada", 1: "Salida", 2: "Entrada 2", 3: "Salida 2" };
    const tipos = { 0: "Normal", 1: "Overtime", 2: "Descanso", 3: "Otro" };

    // Convertir registros a filas CSV
    const filas = registrosAsistencia.map((r) =>
        [r.user_id, r.fecha, r.hora, estados[r.estado] || r.estado, tipos[r.tipo] || r.tipo].join(",")
    );

    const csv = [headers.join(","), ...filas].join("\n");

    // Crear y descargar el archivo
    const blob = new Blob(["\uFEFF" + csv], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "asistencia_" + new Date().toISOString().slice(0, 10) + ".csv";
    link.click();
    URL.revokeObjectURL(url);

    mostrarToast("CSV exportado correctamente", "success");
}

// ============================================================
// HUELLAS DIGITALES
// ============================================================

/** Consulta la informacion de una huella digital por UID y dedo. */
async function consultarHuella() {
    const uid = document.getElementById("fp-uid").value;
    const finger = document.getElementById("fp-finger").value;

    if (!uid) {
        mostrarToast("Ingrese el UID del usuario", "warning");
        return;
    }

    try {
        const data = await apiCall("/attendance/fingerprint/" + uid + "?temp_id=" + finger);
        const result = document.getElementById("fingerprint-result");
        result.style.display = "block";
        result.innerHTML = `
            <strong>Huella encontrada:</strong><br>
            UID: ${data.huella.uid}<br>
            Dedo: ${data.huella.temp_id}<br>
            Tamano: ${data.huella.size} bytes<br>
            Valida: ${data.huella.valid ? "Si" : "No"}
        `;

    } catch (e) {
        const result = document.getElementById("fingerprint-result");
        result.style.display = "block";
        result.innerHTML = "<strong>No se encontro huella:</strong> " + e.message;
        mostrarToast("Error: " + e.message, "error");
    }
}

/** Elimina una huella digital. Pide confirmacion. */
async function eliminarHuella() {
    const uid = document.getElementById("fp-uid").value;
    const finger = document.getElementById("fp-finger").value;

    if (!uid) {
        mostrarToast("Ingrese el UID del usuario", "warning");
        return;
    }

    await confirmar(
        "Eliminar Huella",
        "Se eliminara la huella del dedo " + finger + " del usuario UID " + uid + ". Continuar?"
    );

    try {
        await apiCall("/attendance/fingerprint/" + uid + "?temp_id=" + finger, "DELETE");
        mostrarToast("Huella eliminada", "success");
        document.getElementById("fingerprint-result").style.display = "none";

    } catch (e) {
        mostrarToast("Error: " + e.message, "error");
    }
}

// ============================================================
// INICIALIZACION
// ============================================================

/**
 * Al cargar la pagina, verifica el estado del backend
 * y del dispositivo para actualizar la interfaz.
 */
async function init() {
    try {
        // Verificar que el backend este funcionando
        await apiCall("/health");

        // Verificar si el dispositivo ya esta conectado
        const status = await apiCall("/device/status");
        actualizarEstado(status.conectado);

        if (status.conectado) {
            // Si ya esta conectado, cargar la info
            const info = await apiCall("/device/info");
            mostrarInfoDispositivo(info.info);
        }
    } catch (e) {
        mostrarToast("Backend no disponible", "error");
    }
}

// Ejecutar inicializacion cuando el DOM este listo
document.addEventListener("DOMContentLoaded", init);
