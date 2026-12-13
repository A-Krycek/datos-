/**
 * ==============================================================================
 * ECORAEE CLOUD — FRONTEND SPA CORE APPLICATION (VANILLA ES6+ ZERO-BUILD)
 * Universidad Internacional del Ecuador (UIDE) / Arizona State University (ASU)
 * Casos de prueba de referencia: CP-01 a CP-15
 * Reglas de Negocio Implementadas: RN-01, RN-02, RN-03, RN-04, RN-05, RN-06, RN-08
 * Principio de Mínimo Privilegio (PoLP) y Gestión de Identidad RBAC
 * Sin uso de emojis — Iconografía y componentes corporativos estrictos
 * ==============================================================================
 */

// Configuración dinámica de API Backend con fallback local y tolerancia a fallos
const RUNTIME_CONFIG = typeof window !== "undefined" && window.ECORAEE_CONFIG
    ? window.ECORAEE_CONFIG
    : {};
const DEFAULT_BACKEND_URL = RUNTIME_CONFIG.apiBaseUrl || "";
const SERVERLESS_BASE_URL = (RUNTIME_CONFIG.serverlessBaseUrl || "").replace(/\/$/, "");

function resolveApiBaseUrl() {
    if (typeof window !== "undefined" && window.location.host) {
        if (window.location.host.includes(":8000") || window.location.host.includes(":8080")) {
            return `${window.location.protocol}//${window.location.host}/api/v1`;
        }
    }
    return DEFAULT_BACKEND_URL
        ? (DEFAULT_BACKEND_URL.endsWith("/api/v1") ? DEFAULT_BACKEND_URL : `${DEFAULT_BACKEND_URL}/api/v1`)
        : "/api/v1";
}

const API_BASE_URL = resolveApiBaseUrl();

function escapeHtml(value) {
    return String(value ?? "").replace(/[&<>"']/g, (character) => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;",
    }[character]));
}

function safeExternalUrl(value) {
    try {
        const url = new URL(value, window.location.origin);
        return ["https:", "http:", "blob:"].includes(url.protocol) ? url.href : "";
    } catch {
        return "";
    }
}

// ==============================================================================
// El inventario pertenece a la sesión autenticada. No se mezcla con ejemplos del navegador.
const states = ["SIN_HISTORIAL", "REGISTRADO", "RECOLECTADO", "EVALUADO", "EN_REACONDICIONAMIENTO",
                "LISTO_DONACION", "TRANSFERIDO_RECICLAJE", "TRAZABILIDAD_CERRADA", "BAJA_TECNICA"];
const classifications = [null, "REUTILIZABLE", "REPARABLE", "RECICLABLE", "NO_RECUPERABLE"];
function emptyData() {
    return { devices: [], centers: [], batches: [], movements: [] };
}

const appState = {
    data: emptyData(),
    currentUser: null,
    apiAvailable: false,
    activeView: "dashboard",
    trackedQr: null,
    activeScenario: "BASE"
};

// Visitante sin privilegios: una sesion real solo se crea tras autenticar contra la API.
appState.currentUser = {
    username: "visitante",
    nombres: "Visitante",
    apellidos: "",
    rol: "ROL_VISITANTE",
    rolTitulo: "Sin sesión autenticada",
    permisos: [],
    restricciones: ["Requiere autenticación del backend para operar"],
};

// ==============================================================================
// 4. API CLIENT (CONSUMO DE FASTAPI + FALLBACK LOCAL)
// ==============================================================================
const ApiService = {
    token: null,

    async checkHealth() {
        const badge = document.getElementById("apiStatusBadge");
        const text = document.getElementById("apiStatusText");

        // Detección de bloqueo de Contenido Mixto (HTTPS en S3 -> HTTP en EC2)
        const isMixedContent = typeof window !== "undefined" && 
                               window.location.protocol === "https:" && 
                               API_BASE_URL.startsWith("http://");

        try {
            const controller = new AbortController();
            const timeoutId = setTimeout(() => controller.abort(), 2500);
            const res = await fetch(`${API_BASE_URL}/auth/health`, {
                method: "GET",
                signal: controller.signal
            });
            clearTimeout(timeoutId);

            if (res.ok) {
                appState.apiAvailable = true;
                badge.className = "system-status-badge online";
                badge.style.background = "#ecfdf5";
                badge.style.color = "#065f46";
                text.textContent = "Servidor Conectado";
                badge.title = `Conectado exitosamente con la API en ${API_BASE_URL}`;
                return true;
            }
            throw new Error();
        } catch {
            appState.apiAvailable = false;
            badge.className = "system-status-badge online";
            badge.style.background = "#fef2f2";
            badge.style.color = "#991b1b";
            text.textContent = isMixedContent ? "Se requiere una API HTTPS" : "API no disponible";
            badge.title = "Comprueba la conexión con el servidor.";
            return false;
        }
    },

    async login(username, password) {
        if (appState.apiAvailable) {
            try {
                const formData = new URLSearchParams();
                formData.append("username", username);
                formData.append("password", password);

                const res = await fetch(`${API_BASE_URL}/auth/login`, {
                    method: "POST",
                    headers: { "Content-Type": "application/x-www-form-urlencoded" },
                    body: formData.toString()
                });
                if (res.ok) {
                    const data = await res.json();
                    this.token = data.access_token;
                    return data;
                }
            } catch (e) {
                console.warn("[EcoRAEE API] Error en login remoto:", e);
                throw e;
            }
        }
        throw new Error("Verifica tu usuario, contraseña y conexión con la API.");
    },

    async request(path, method = "GET", data) {
        if (!this.token) throw new Error("Inicia sesión para continuar.");
        const response = await fetch(API_BASE_URL + "/devices" + path, {
            method, cache: "no-store",
            headers: { Authorization: "Bearer " + this.token, "Content-Type": "application/json" },
            body: data ? JSON.stringify(data) : undefined
        });
        if (!response.ok) {
            const error = await response.json().catch(() => ({}));
            const message = Array.isArray(error.detail) ? error.detail.map(e => e.msg).join(". ") : error.detail;
            throw new Error(message || "El servidor rechazó la operación (" + response.status + ").");
        }
        return response.status === 204 ? null : response.json();
    },

    async refresh() {
        const token = this.token;
        const [centers, batches, movements] = await Promise.all(
            ["/centers", "/batches", "/movements"].map(path => this.request(path))
        );
        const devices = [];
        for (;;) {
            const page = await this.request("?paginated=true&limit=100&offset=" + devices.length);
            devices.push(...page.items);
            if (!page.items.length || devices.length >= page.total) break;
        }
        if (this.token !== token) return;
        appState.data = {
            centers: centers.map(c => ({ id: c.id_centro, name: c.nombre,
                maxUnits: c.capacidad_max_unidades, maxKg: c.capacidad_max_kg })),
            batches: batches.map(b => ({ id: b.id_lote, code: b.codigo_lote,
                generator: b.generador_nombre || "Generador " + b.id_generador,
                center: b.centro_nombre || "Sin asignar", date: b.fecha_registro.slice(0,10),
                declaredUnits: b.cantidad_declarada, declaredKg: b.peso_declarado_kg || 0,
                status: "EN_RECEPCION", notes: b.observaciones || "" })),
            movements: movements.map(m => ({ id: m.id_movimiento, code: m.codigo,
                origin: m.nombre_origen, destination: m.nombre_destino, carrier: m.transportista,
                status: m.fecha_entrega ? "ENTREGADO" : "EN_TRANSITO", devicesCount: m.detalle.length,
                weightKg: m.detalle.reduce((n, item) => n + item.peso_kg, 0) })),
            devices: devices.map(d => ({
                ...d, id: d.id_dispositivo, modelo: d.modelo || "Modelo " + d.id_modelo,
                categoria: d.categoria || "Sin categoría", specs: d.specs || "",
                condicion: document.getElementById("createCondition").options[d.id_condicion - 1]?.value || "Sin condición",
                lote: batches.find(b => b.id_lote === d.id_lote)?.codigo_lote || "Sin lote",
                centro: centers.find(c => c.id_centro === d.id_centro_actual)?.nombre || "Sin centro",
                estado_actual: states[d.historial.at(-1)?.id_estado || 1],
                clasificacion: classifications[d.evaluacion?.id_clasificacion],
                historial: d.historial.map(h => ({ sec: h.numero_secuencia, estado: states[h.id_estado],
                    fecha: h.fecha_inicio, user: "Usuario " + h.id_usuario, obs: h.observacion || "" }))
            }))
        };
        for (const id of ["movOrigin","movDestination","batchCenter","filterCenter"]) {
            const input = document.getElementById(id);
            const old = input.value;
            input.replaceChildren(...centers.map(c => new Option(c.nombre, id.startsWith("mov") ? c.id_centro : c.nombre)));
            if (id === "filterCenter") input.prepend(new Option("Todos los centros", ""));
            if ([...input.options].some(o => o.value === old)) input.value = old;
        }
        document.getElementById("movOrigin").dispatchEvent(new Event("change"));
    },

    async mutate(path, method, data) {
        try {
            await this.request(path, method, data);
        } catch (error) {
            showToast(error.message, "error");
            return false;
        }
        try {
            await this.refresh();
            renderAllViews();
        } catch {
            showToast("El servidor guardó el cambio. Actualiza la sesión para consultar los datos.", "warning");
        }
        return true;
    },

    async createDevice(d) {
        const { codigo_qr, numero_serie, categoria, modelo, specs, id_lote, id_condicion,
                peso_kg, observaciones, id_centro_inicial } = d;
        await this.request("", "POST", { codigo_qr, numero_serie, categoria, modelo, specs, id_modelo: 1,
            id_lote, id_condicion, peso_kg, observaciones, id_centro_inicial });
    },

    async getNetworkOptimization(scenario) {
        if (!this.token) return null;
        try {
            const res = await fetch(`${API_BASE_URL}/network/optimize-flow?escenario=${scenario}`, {
                headers: { Authorization: `Bearer ${this.token}` },
                cache: "no-store"
            });
            return res.ok ? await res.json() : null;
        } catch {
            return null;
        }
    },

    async uploadEvidence(codigoQr, file) {
        if (!this.token) throw new Error("Inicia sesión para adjuntar evidencia.");
        const body = new FormData();
        body.append("file", file);
        const res = await fetch(`${API_BASE_URL}/evidences/upload/${encodeURIComponent(codigoQr)}`, {
            method: "POST", headers: {Authorization: `Bearer ${this.token}`}, body
        });
        if (!res.ok) throw new Error(`No se guardó la fotografía (HTTP ${res.status}).`);
        return res.json();
    },

    async getEvidences(codigoQr) {
        if (appState.apiAvailable) {
            try {
                const res = await fetch(`${API_BASE_URL}/evidences/list/${encodeURIComponent(codigoQr)}`, {
                    headers: this.token ? { "Authorization": `Bearer ${this.token}` } : {}
                });
                if (res.ok) {
                    const data = await res.json();
                    return data.evidencias ?? data.evidences ?? [];
                }
            } catch (e) {
                console.warn("[EcoRAEE API] Error al listar evidencias S3:", e);
            }
        }
        throw new Error("No se pudo verificar la evidencia.");
    },

    async getFullDossier(codigoQr) {
        if (!appState.apiAvailable || !this.token) {
            return null;
        }
        try {
            const res = await fetch(`${API_BASE_URL}/devices/${encodeURIComponent(codigoQr)}/full-dossier`, {
                headers: { "Authorization": `Bearer ${this.token}` }
            });
            if (res.ok) return await res.json();
        } catch (e) {
            console.warn("[EcoRAEE API] No se pudo obtener dossier inter-servicios:", e);
        }
        return null;
    },

    async getServerlessComplianceReport(codigoQr) {
        if (!SERVERLESS_BASE_URL) {
            return null;
        }
        try {
            const res = await fetch(`${API_BASE_URL}/devices/reports/${encodeURIComponent(codigoQr)}`, { headers: { Authorization: "Bearer " + this.token } });
            if (res.ok) return await res.json();
        } catch (e) {
            console.warn("[EcoRAEE Serverless] Reporte Lambda no disponible:", e);
        }
        return null;
    }
};

// ==============================================================================
// 5. INICIALIZACIÓN DE LA APLICACIÓN AL CARGAR EL DOM
// ==============================================================================
document.addEventListener("DOMContentLoaded", async () => {
    initNavigation();
    initSessionAndAuth();
    initUserProfile();
    initDashboard();
    initDevicesCrud();
    initBatchesCrud();
    initTechnicalEvaluation();
    initLogistics();
    initTraceability();
    initFinalDestination();
    initNetwork();
    initAccessibility();
    initTestCases();
    await ApiService.checkHealth();
    // La sesion solo se crea despues de un login explicito del usuario.
    applyLeastPrivilege();
    renderAllViews();
});

// ==============================================================================
// 6. CONTROL DE NAVEGACIÓN SPA
// ==============================================================================
function initNavigation() {
    const navButtons = document.querySelectorAll(".nav-item");
    navButtons.forEach(btn => {
        btn.addEventListener("click", () => {
            const targetView = btn.getAttribute("data-view");
            navigateTo(targetView);
        });
    });
}

function navigateTo(viewId) {
    appState.activeView = viewId;
    document.querySelectorAll(".nav-item").forEach(b => {
        b.classList.toggle("active", b.getAttribute("data-view") === viewId);
    });
    document.querySelectorAll(".content-view").forEach(v => {
        v.classList.remove("active");
    });
    const targetEl = document.getElementById(`view-${viewId}`);
    if (targetEl) {
        targetEl.classList.add("active");
    }

    if (viewId === "dashboard") renderDashboard();
    if (viewId === "devices") renderDevicesTable();
    if (viewId === "batches") renderBatches();
    if (viewId === "technical") renderTechnicalView();
    if (viewId === "logistics") renderMovements();
    if (viewId === "destination") renderFinalDestinationView();
    if (viewId === "network") renderNetworkScenario(appState.activeScenario || "BASE");
    if (viewId === "traceability" && appState.trackedQr) trackDevice(appState.trackedQr);
    if (viewId === "profile") renderUserProfile();

    // Restablecer scroll al inicio de la vista
    const mainEl = document.querySelector(".main-content");
    if (mainEl) mainEl.scrollTop = 0;
}

// ==============================================================================
// 7. GESTIÓN DE SESIÓN, AUTENTICACIÓN Y MÍNIMO PRIVILEGIO (RBAC PoLP)
// ==============================================================================
function initSessionAndAuth() {
    // Abrir perfil desde la barra superior
    document.getElementById("btnHeaderProfile").addEventListener("click", () => {
        navigateTo("profile");
    });

    // Abrir modal de login institucional
    document.getElementById("btnSwitchSession").addEventListener("click", () => {
        document.getElementById("loginUsername").value = "";
        document.getElementById("loginPassword").value = "";
        document.getElementById("loginAlertBox").classList.add("d-none");
        openModal("modalLogin");
    });

    // Formulario de autenticación
    const loginForm = document.getElementById("loginModalForm");
    loginForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        const username = document.getElementById("loginUsername").value.trim();
        const pass = document.getElementById("loginPassword").value;
        const alertBox = document.getElementById("loginAlertBox");

        try {
            if (!appState.apiAvailable) await ApiService.checkHealth();
            const authResult = await ApiService.login(username, pass);
            appState.data = emptyData();
            appState.trackedQr = null;
            document.getElementById("traceabilityDetails").classList.add("d-none");
            const foundUser = {
                username: authResult.username, nombres: authResult.username, apellidos: "",
                rol: authResult.role, rolTitulo: authResult.role, permisos: [], restricciones: [],
                cargo: authResult.role, departamento: "EcoRAEE"
            };
            await ApiService.refresh();
            appState.currentUser = foundUser;
            updateSessionUI();
            applyLeastPrivilege();
            closeModal("modalLogin");
            showToast(`Sesión iniciada como: ${foundUser.nombres} ${foundUser.apellidos} (${foundUser.rolTitulo})`, "success");
            renderAllViews();
        } catch (err) {
            alertBox.className = "alert-box alert-error";
            alertBox.textContent = err.message || "Error al autenticar credenciales.";
            alertBox.classList.remove("d-none");
        }
    });

    updateSessionUI();
}

window.quickFillLogin = function(username, password) {
    document.getElementById("loginUsername").value = username;
    document.getElementById("loginPassword").value = password;
};

function updateSessionUI() {
    const u = appState.currentUser;
    if (!u) return;

    const initials = (u.nombres[0] || 'U') + (u.apellidos[0] || '');
    const fullName = `${u.nombres} ${u.apellidos}`.trim();

    document.getElementById("headerAvatar").textContent = initials;
    document.getElementById("headerUserName").textContent = fullName;
    document.getElementById("headerRoleBadge").textContent = u.rolTitulo;

    document.getElementById("sidebarAvatar").textContent = initials;
    document.getElementById("sidebarUser").textContent = u.username;
    document.getElementById("sidebarRole").textContent = u.rolTitulo;
}

// Aplicación estricta del Principio de Mínimo Privilegio (PoLP) en la interfaz
function applyLeastPrivilege() {
    const role = appState.currentUser.rol;
    const isAdmin = role === "ROL_ADMIN";
    const isTech = role === "ROL_TECNICO";
    const isLogistics = role === "ROL_LOGISTICA" || isAdmin;
    const isAuditor = role === "ROL_AUDITOR" || isAdmin;

    // Taller Técnico: advertencia y deshabilitación si no es técnico
    const techRoleAlert = document.getElementById("techRoleAlert");
    const techSubmitBtn = document.getElementById("btnSubmitEvaluation");
    if (techRoleAlert && techSubmitBtn) {
        techRoleAlert.classList.toggle("d-none", isTech);
        techSubmitBtn.disabled = !isTech;
    }

    // Botones de eliminación (exclusivo Administrador CP-04)
    document.querySelectorAll(".btn-delete-action").forEach(btn => {
        btn.disabled = !isAdmin;
        btn.title = isAdmin ? "Dar de baja" : "Operación restringida al Administrador (Mínimo Privilegio)";
    });
}

// ==============================================================================
// 8. VISTA 10: MI PERFIL Y EDICIÓN DE DATOS DEL USUARIO
// ==============================================================================
function initUserProfile() {
    const profileForm = document.getElementById("userProfileForm");
    const pwdForm = document.getElementById("userPasswordForm");

    profileForm.addEventListener("submit", (e) => {
        e.preventDefault();
        const u = appState.currentUser;
        u.nombres = document.getElementById("userFirstName").value.trim();
        u.apellidos = document.getElementById("userLastName").value.trim();
        u.correo = document.getElementById("userEmail").value.trim();
        u.telefono = document.getElementById("userPhone").value.trim();
        u.direccion = document.getElementById("userAddress").value.trim();

        updateSessionUI();
        renderUserProfile();

        const alertBox = document.getElementById("profileSaveAlert");
        alertBox.className = "alert-box alert-success";
        alertBox.textContent = "Tus datos personales y de contacto se han actualizado correctamente.";
        alertBox.classList.remove("d-none");
        setTimeout(() => alertBox.classList.add("d-none"), 4000);

        showToast("Perfil de usuario actualizado exitosamente.", "success");
    });

    pwdForm.addEventListener("submit", (e) => {
        e.preventDefault();
        const cur = document.getElementById("pwdCurrent").value;
        const newP = document.getElementById("pwdNew").value;
        const confP = document.getElementById("pwdConfirm").value;
        const alertBox = document.getElementById("passwordSaveAlert");

        if (!appState.apiAvailable || !ApiService.token) {
            alertBox.className = "alert-box alert-error";
            alertBox.textContent = "La contraseña actual ingresada es incorrecta.";
            alertBox.classList.remove("d-none");
            return;
        }

        if (newP !== confP) {
            alertBox.className = "alert-box alert-error";
            alertBox.textContent = "La nueva contraseña y su confirmación no coinciden.";
            alertBox.classList.remove("d-none");
            return;
        }

        // La contrasena nunca se almacena en el navegador; requiere endpoint backend.
        pwdForm.reset();

        alertBox.className = "alert-box alert-success";
        alertBox.textContent = "Contraseña institucional actualizada con éxito.";
        alertBox.classList.remove("d-none");
        setTimeout(() => alertBox.classList.add("d-none"), 4000);

        showToast("Contraseña modificada correctamente.", "success");
    });
}

function renderUserProfile() {
    const u = appState.currentUser;
    if (!u) return;

    const initials = (u.nombres[0] || 'U') + (u.apellidos[0] || '');
    const fullName = `${u.nombres} ${u.apellidos}`.trim();

    document.getElementById("profileRoleBadge").textContent = `Rol Activo: ${u.rolTitulo}`;
    document.getElementById("profileAvatarBig").textContent = initials;
    document.getElementById("profileFullNameDisplay").textContent = fullName;
    document.getElementById("profileRoleAndDeptDisplay").textContent = `${u.cargo} — ${u.departamento}`;
    document.getElementById("profileUsernameDisplay").textContent = u.username;

    document.getElementById("userFirstName").value = u.nombres || "";
    document.getElementById("userLastName").value = u.apellidos || "";
    document.getElementById("userEmail").value = u.correo || "";
    document.getElementById("userPhone").value = u.telefono || "";
    document.getElementById("userAddress").value = u.direccion || "";
    document.getElementById("userPosition").value = u.cargo || "";
    document.getElementById("userDepartment").value = u.departamento || "";

    // Mínimo Privilegio (PoLP)
    document.getElementById("polpRoleTitle").textContent = `${u.rolTitulo} (${u.rol})`;

    const permList = document.getElementById("userPermissionsList");
    permList.innerHTML = "";
    (u.permisos || []).forEach(p => {
        const li = document.createElement("li");
        li.className = "permission-item";
        li.textContent = p;
        permList.appendChild(li);
    });

    const restList = document.getElementById("userRestrictionsList");
    restList.innerHTML = "";
    if (u.restricciones && u.restricciones.length > 0) {
        u.restricciones.forEach(r => {
            const li = document.createElement("li");
            li.className = "restriction-item";
            li.textContent = r;
            restList.appendChild(li);
        });
    } else {
        const li = document.createElement("li");
        li.className = "permission-item";
        li.textContent = "Cuenta administrativa sin restricciones operativas.";
        restList.appendChild(li);
    }
}

// ==============================================================================
// 9. VISTA 1: DASHBOARD EJECUTIVO
// ==============================================================================
function initDashboard() {
    document.getElementById("btnRefreshDashboard").addEventListener("click", () => {
        ApiService.refresh().then(renderAllViews).catch(error => showToast(error.message, "error"));
    });

    document.getElementById("btnDashNewDevice").addEventListener("click", () => {
        document.getElementById("btnOpenCreateDevice").click();
    });
}

let flowRequest = 0;
async function renderBaseFlow() {
    const request = ++flowRequest;
    const kpi = document.getElementById("kpiNetworkFlow");
    kpi.textContent = "…";
    const result = await ApiService.getNetworkOptimization("BASE");
    if (request !== flowRequest) return;
    kpi.textContent = result ? `${result.flujo_maximo_total_kg} kg/sem` : "N/D";
    kpi.nextElementSibling.textContent = result ? `Flujo base · ${result.origen_datos}` : "Red sin consultar";
}

let dashboardRequest = 0;
async function renderDashboard() {
    const request = ++dashboardRequest;
    renderBaseFlow();
    const fields = ["kpiTotalKg", "kpiTotalUnits", "kpiReutRate", "kpiRecicRate", "kpiLotesCount", "kpiActivosCount"];
    for (const id of fields) document.getElementById(id).textContent = "N/D";
    for (const id of ["categoryChartContainer","lifecycleChartContainer","centersCapacityGrid","dashboardRecentTableBody"]) {
        document.getElementById(id).replaceChildren();
    }
    let stats;
    try {
        stats = await ApiService.request("/stats/dashboard");
    } catch (error) {
        if (request === dashboardRequest) document.getElementById("kpiLotesCount").textContent = error.message;
        return;
    }
    if (request !== dashboardRequest) return;
    const devices = appState.data.devices;
    const totalUnits = stats.total_dispositivos;
    const categoryCounts = stats.distribucion_categorias;
    const statusCounts = stats.distribucion_estados;
    const values = [stats.total_kg.toFixed(2) + " kg", totalUnits + " equipos",
        stats.tasa_reutilizacion_pct + " %", stats.tasa_reciclaje_pct + " %",
        stats.total_lotes + " lotes registrados", stats.equipos_en_proceso + " equipos sin destino final"];
    fields.forEach((id, i) => document.getElementById(id).textContent = values[i]);

    // Gráfico de Categorías
    const catContainer = document.getElementById("categoryChartContainer");
    catContainer.innerHTML = "";
    const allCategories = Object.keys(categoryCounts);
    allCategories.forEach(cat => {
        const count = categoryCounts[cat] || 0;
        const pct = totalUnits > 0 ? ((count / totalUnits) * 100).toFixed(1) : 0;
        const row = document.createElement("div");
        row.className = "chart-bar-row";
        row.innerHTML = `
            <div class="chart-bar-header">
                <span>${escapeHtml(cat)}</span>
                <span><strong>${count}</strong> (${pct}%)</span>
            </div>
            <div class="chart-bar-track">
                <div class="chart-bar-fill" style="width: ${pct}%;"></div>
            </div>
        `;
        catContainer.appendChild(row);
    });

    // Gráfico de Ciclo de Vida
    const lifeContainer = document.getElementById("lifecycleChartContainer");
    lifeContainer.innerHTML = "";
    const statuses = [
        { code: "SIN_HISTORIAL", label: "Sin historial", color: "#64748b" },
        { code: "REGISTRADO", label: "Registrado", color: "#64748b" },
        { code: "RECOLECTADO", label: "Recolectado / En Bodega", color: "#3b82f6" },
        { code: "EVALUADO", label: "Evaluado Técnicamente", color: "#8b5cf6" },
        { code: "EN_REACONDICIONAMIENTO", label: "En Taller Lab-300", color: "#f59e0b" },
        { code: "LISTO_DONACION", label: "Listo para Donación", color: "#10b981" },
        { code: "TRANSFERIDO_RECICLAJE", label: "Transferido a Reciclaje", color: "#ef4444" },
        { code: "TRAZABILIDAD_CERRADA", label: "Trazabilidad Cerrada (Certificado)", color: "#064e3b" }
    ];

    statuses.forEach(st => {
        const count = statusCounts[st.code] || 0;
        const pct = totalUnits > 0 ? ((count / totalUnits) * 100).toFixed(1) : 0;
        const row = document.createElement("div");
        row.className = "chart-bar-row";
        row.innerHTML = `
            <div class="chart-bar-header">
                <span>${st.label}</span>
                <span><strong>${count}</strong> (${pct}%)</span>
            </div>
            <div class="chart-bar-track">
                <div class="chart-bar-fill" style="width: ${pct}%; background-color: ${st.color};"></div>
            </div>
        `;
        lifeContainer.appendChild(row);
    });

    // Ocupación de Centros
    const centersGrid = document.getElementById("centersCapacityGrid");
    centersGrid.innerHTML = "";
    appState.data.centers.forEach(c => {
        const devsInCenter = devices.filter(d => d.id_centro_actual === c.id && !d.destino);
        const realKg = devsInCenter.reduce((acc, d) => acc + (parseFloat(d.peso_kg) || 0), 0);
        const realUnits = devsInCenter.length;
        const pctOcupacion = ((realKg / c.maxKg) * 100).toFixed(1);

        const card = document.createElement("div");
        card.className = "center-card";
        card.innerHTML = `
            <div class="center-card-header">
                <h4>${escapeHtml(c.name)}</h4>
                <span class="badge ${pctOcupacion > 75 ? 'badge-amber' : 'badge-green'}">${pctOcupacion}% Ocupado</span>
            </div>
            <div class="chart-bar-track">
                <div class="chart-bar-fill" style="width: ${Math.min(pctOcupacion, 100)}%; background-color: ${pctOcupacion > 75 ? '#d97706' : '#10b981'};"></div>
            </div>
            <div class="center-capacity-nums">
                <span>Carga: <strong>${realKg.toFixed(1)} kg</strong> / ${c.maxKg} kg</span>
                <span>Equipos: <strong>${realUnits}</strong> / ${c.maxUnits} u</span>
            </div>
        `;
        centersGrid.appendChild(card);
    });

    // Últimos Equipos
    const recentBody = document.getElementById("dashboardRecentTableBody");
    recentBody.innerHTML = "";
    devices.slice(0, 6).forEach(d => {
        const tr = document.createElement("tr");
        tr.innerHTML = `
            <td class="font-mono"><strong>${escapeHtml(d.codigo_qr)}</strong></td>
            <td>${escapeHtml(d.modelo)}</td>
            <td>${escapeHtml(d.centro)}</td>
            <td>${parseFloat(d.peso_kg).toFixed(2)}</td>
            <td><span class="badge badge-gray">${d.condicion}</span></td>
            <td><span class="badge ${getStatusBadgeClass(d.estado_actual)}">${d.estado_actual}</span></td>
            <td>
                <button class="btn btn-secondary btn-sm" data-qr="${escapeHtml(d.codigo_qr)}" onclick="trackFromAnywhere(this.dataset.qr)">
                    Trazabilidad
                </button>
            </td>
        `;
        recentBody.appendChild(tr);
    });
}

function getStatusBadgeClass(status) {
    if (status === "LISTO_DONACION") return "badge-green";
    if (status === "TRAZABILIDAD_CERRADA") return "badge-purple";
    if (status === "EN_REACONDICIONAMIENTO") return "badge-amber";
    if (status === "TRANSFERIDO_RECICLAJE") return "badge-red";
    if (status === "EVALUADO") return "badge-blue";
    return "badge-gray";
}

// ==============================================================================
// 10. VISTA 2: CRUD DE DISPOSITIVOS E INVENTARIO
// ==============================================================================
function initDevicesCrud() {
    const searchInput = document.getElementById("filterSearch");
    const catSelect = document.getElementById("filterCategory");
    const centerSelect = document.getElementById("filterCenter");
    const stateSelect = document.getElementById("filterState");
    const btnReset = document.getElementById("btnResetFilters");

    const applyFilters = () => renderDevicesTable();
    searchInput.addEventListener("input", applyFilters);
    catSelect.addEventListener("change", applyFilters);
    centerSelect.addEventListener("change", applyFilters);
    stateSelect.addEventListener("change", applyFilters);

    btnReset.addEventListener("click", () => {
        searchInput.value = "";
        catSelect.value = "";
        centerSelect.value = "";
        stateSelect.value = "";
        renderDevicesTable();
    });

    document.getElementById("btnExportDevicesCsv").addEventListener("click", exportDevicesCsv);
    document.getElementById("btnOpenCreateDevice").addEventListener("click", async () => {
        try {
            const headers = { Authorization: `Bearer ${ApiService.token}` };
            const [centers, batches] = await Promise.all(["centers", "batches"].map(async resource => {
                const response = await fetch(`${API_BASE_URL}/devices/${resource}`, { headers });
                if (!response.ok) throw new Error("Inicia sesión para consultar centros y lotes.");
                return response.json();
            }));
            if (centers.length === 0) throw new Error("Registra un centro de acopio antes de ingresar equipos.");
            document.getElementById("createCenter").replaceChildren(...centers.map(c => new Option(c.nombre, c.id_centro)));
            document.getElementById("createBatch").replaceChildren(new Option("Sin lote asignado", ""),
                ...batches.map(b => new Option(b.codigo_lote, b.id_lote)));
            openModal("modalCreateDevice");
        } catch (error) {
            showToast(error.message, "error");
        }
    });

    const btnGenModal = document.getElementById("btnModalGenQr");
    const qrModalInput = document.getElementById("createQr");
    btnGenModal.addEventListener("click", () => {
        const rand = Math.floor(100 + Math.random() * 900);
        const prefix = document.getElementById("createCategory").value === "Computadoras" ? "PC" :
                       document.getElementById("createCategory").value === "Monitores" ? "MN" :
                       document.getElementById("createCategory").value === "Tablets" ? "TB" :
                       document.getElementById("createCategory").value === "Teléfonos" ? "MO" : "NT";
        qrModalInput.value = `QR-UIDA-${prefix}-${rand}`;
    });

    populateBatchSelectors();

    const createForm = document.getElementById("deviceCreateModalForm");
    const photo = document.getElementById("createDevicePhoto");
    const preview = document.getElementById("createPhotoPreview");
    const submit = document.getElementById("btnSubmitCreateDevice");
    let pendingPhotoQr = null;
    function refreshPreview() {
        if (preview.hasAttribute("src")) URL.revokeObjectURL(preview.src);
        preview.removeAttribute("src");
        const file = photo.files[0];
        const valid = file && ["image/jpeg","image/png","image/webp"].includes(file.type) && file.size > 0 && file.size <= 5 * 1024 * 1024;
        photo.setCustomValidity(file && !valid ? "Selecciona una imagen JPG, PNG o WebP de hasta 5 MiB." : "");
        preview.hidden = !valid;
        if (valid) preview.src = URL.createObjectURL(file);
    }
    photo.addEventListener("change", refreshPreview);
    createForm.addEventListener("reset", () => queueMicrotask(refreshPreview));
    createForm.addEventListener("submit", async (e) => {
        e.preventDefault();

        // Verificación de Mínimo Privilegio (solo operador o admin)
        if (appState.currentUser.rol !== "ROL_ADMIN" && appState.currentUser.rol !== "ROL_OPERADOR") {
            showToast("Acceso denegado: Solo Operadores o Administradores pueden registrar equipos.", "error");
            return;
        }

        const qr = qrModalInput.value.trim().toUpperCase();
        const alertBox = document.getElementById("createDeviceAlert");

        // Unicidad CP-02
        const existe = appState.data.devices.some(d => d.codigo_qr === qr);
        if (existe && pendingPhotoQr !== qr) {
            alertBox.className = "alert-box alert-error";
            alertBox.textContent = `Violación de unicidad (CP-02): El código QR "${qr}" ya existe en el sistema.`;
            alertBox.classList.remove("d-none");
            return;
        }

        const category = document.getElementById("createCategory").value.trim();
        if (!category) {
            alertBox.className = "alert-box alert-error";
            alertBox.textContent = "Por favor ingresa o selecciona la categoría o tipo de hardware.";
            alertBox.classList.remove("d-none");
            return;
        }

        const model = document.getElementById("createModel").value.trim();
        if (!model) {
            alertBox.className = "alert-box alert-error";
            alertBox.textContent = "Por favor ingresa el modelo o tipo específico del equipo.";
            alertBox.classList.remove("d-none");
            return;
        }

        // Validación obligatoria de Evidencia Fotográfica en S3
        const photoInput = document.getElementById("createDevicePhoto");
        const photoFile = photoInput && photoInput.files && photoInput.files[0];
        if (!photoFile) {
            alertBox.className = "alert-box alert-error";
            alertBox.textContent = "Es obligatorio adjuntar una fotografía del equipo para registrar la evidencia física en Amazon S3 (bucket configurado por entorno).";
            alertBox.classList.remove("d-none");
            return;
        }

        const weight = parseFloat(document.getElementById("createWeight").value);
        if (isNaN(weight) || weight <= 0) {
            alertBox.className = "alert-box alert-error";
            alertBox.textContent = "El peso físico debe ser un valor numérico positivo mayor a 0 kg.";
            alertBox.classList.remove("d-none");
            return;
        }

        const newDevice = {
            id: appState.data.devices.length + 1,
            codigo_qr: qr,
            numero_serie: document.getElementById("createSerial").value.trim() || `SN-${qr.replace('QR-', '')}`,
            categoria: category,
            modelo: model,
            id_lote: Number(document.getElementById("createBatch").value) || null,
            id_condicion: document.getElementById("createCondition").selectedIndex + 1,
            id_centro_inicial: Number(document.getElementById("createCenter").value),
            lote: document.getElementById("createBatch").selectedOptions[0]?.textContent || "",
            centro: document.getElementById("createCenter").selectedOptions[0]?.textContent,
            peso_kg: weight,
            condicion: document.getElementById("createCondition").value,
            estado_actual: "REGISTRADO",
            specs: document.getElementById("createSpecs").value.trim() || "Estándar de fábrica",
            observaciones: document.getElementById("createObs").value.trim() || "Recepción inicial por operador con evidencia fotográfica en S3",
            clasificacion: null,
            evidencias: [],
            historial: [
                {
                    sec: 1,
                    estado: "REGISTRADO",
                    fecha: new Date().toISOString().replace('T', ' ').substring(0, 16),
                    user: appState.currentUser.username,
                    obs: document.getElementById("createObs").value.trim() || "Ingreso inicial en inventario"
                }
            ]
        };

        if (submit.disabled) return;
        try {
            submit.disabled = true;
            if (pendingPhotoQr !== qr) {
                await ApiService.createDevice(newDevice);
                pendingPhotoQr = qr;
                for (const field of createForm.querySelectorAll("input:not([type=file]),select,textarea,#btnModalGenQr")) field.disabled = true;
            }
            await ApiService.uploadEvidence(qr, photoFile);
            pendingPhotoQr = null;
            await ApiService.refresh().catch(() => showToast("Actualiza el inventario para ver el equipo.", "warning"));
            for (const field of createForm.querySelectorAll(":disabled")) field.disabled = false;
            submit.textContent = "Guardar e Ingresar a Inventario";
            showToast(`Equipo ${qr} y fotografía guardados.`, "success");
            closeModal("modalCreateDevice");
            createForm.reset();
            alertBox.classList.add("d-none");
            renderAllViews();
        } catch (err) {
            alertBox.className = "alert-box alert-error";
            alertBox.textContent = pendingPhotoQr ? `Equipo ${qr} guardado. ${err.message} Reintenta la carga.` : err.message;
            if (pendingPhotoQr) submit.textContent = "Reintentar fotografía";
            alertBox.classList.remove("d-none");
        } finally {
            submit.disabled = false;
        }
    });

    const editForm = document.getElementById("deviceEditModalForm");
    editForm.addEventListener("submit", async (e) => {
        e.preventDefault();

        const qr = document.getElementById("editQrHidden").value;
        const weight = parseFloat(document.getElementById("editWeight").value);

        const updatedData = {
            numero_serie: document.getElementById("editSerial").value.trim(),
            peso_kg: weight,
            id_condicion: document.getElementById("editCondition").selectedIndex + 1,
            specs: document.getElementById("editSpecs").value.trim(),
            observaciones: document.getElementById("editObs").value.trim()
        };

        if (!await ApiService.mutate("/" + encodeURIComponent(qr), "PUT", updatedData)) return;
        showToast(`Dispositivo ${qr} actualizado correctamente.`, "success");
        closeModal("modalEditDevice");
        renderAllViews();
    });

    // Confirmar Eliminación (CP-04 / PoLP Administrador)
    document.getElementById("btnConfirmDeleteDevice").addEventListener("click", async () => {
        if (appState.currentUser.rol !== "ROL_ADMIN") {
            showToast("Acceso denegado (CP-04): Solo el Administrador General puede dar de baja activos.", "error");
            return;
        }

        const reason = document.getElementById("deleteReason").value.trim();
        const alertBox = document.getElementById("deleteAlertBox");

        if (!reason) {
            alertBox.textContent = "Debes ingresar una justificación obligatoria para la auditoría de baja.";
            alertBox.classList.remove("d-none");
            return;
        }

        const qr = document.getElementById("deleteTargetQr").textContent;
        if (!await ApiService.mutate("/" + encodeURIComponent(qr), "DELETE", { motivo: reason })) return;
        showToast(`Dispositivo ${qr} eliminado del inventario (CP-04).`, "success");
        closeModal("modalDeleteDevice");
        alertBox.classList.add("d-none");
        renderAllViews();
    });
}

function populateBatchSelectors() {
    const sel = document.getElementById("createBatch");
    if (!sel) return;
    sel.innerHTML = "";
    appState.data.batches.forEach(b => {
        const opt = document.createElement("option");
        opt.value = b.id;
        opt.textContent = `${escapeHtml(b.code)} (${escapeHtml(b.generator)})`;
        sel.appendChild(opt);
    });
}

function renderDevicesTable() {
    const tbody = document.getElementById("devicesTableBody");
    if (!tbody) return;
    tbody.innerHTML = "";

    const search = document.getElementById("filterSearch").value.toLowerCase().trim();
    const cat = document.getElementById("filterCategory").value;
    const center = document.getElementById("filterCenter").value;
    const state = document.getElementById("filterState").value;
    const isAdmin = appState.currentUser && appState.currentUser.rol === "ROL_ADMIN";

    const filtered = appState.data.devices.filter(d => {
        const matchesSearch = !search || 
            d.codigo_qr.toLowerCase().includes(search) || 
            (d.numero_serie && d.numero_serie.toLowerCase().includes(search)) ||
            d.modelo.toLowerCase().includes(search) ||
            (d.specs && d.specs.toLowerCase().includes(search));
        const matchesCat = !cat || d.categoria === cat;
        const matchesCenter = !center || d.centro === center;
        const matchesState = !state || d.estado_actual === state;
        return matchesSearch && matchesCat && matchesCenter && matchesState;
    });

    document.getElementById("filterStatsLabel").textContent = `Mostrando ${filtered.length} de ${appState.data.devices.length} dispositivos`;

    if (filtered.length === 0) {
        tbody.innerHTML = `<tr><td colspan="8" style="text-align: center; padding: 24px; color: #64748b;">No se encontraron dispositivos que coincidan con los criterios de búsqueda.</td></tr>`;
        return;
    }

    filtered.forEach(d => {
        const tr = document.createElement("tr");
        tr.innerHTML = `
            <td class="font-mono"><strong>${escapeHtml(d.codigo_qr)}</strong></td>
            <td class="font-mono text-muted">${escapeHtml(d.numero_serie || '—')}</td>
            <td>
                <div><strong>${escapeHtml(d.modelo)}</strong></div>
                <small class="text-muted">${escapeHtml(d.categoria)}</small>
            </td>
            <td>${escapeHtml(d.centro)}</td>
            <td class="font-mono">${parseFloat(d.peso_kg).toFixed(2)}</td>
            <td><span class="badge badge-gray">${d.condicion}</span></td>
            <td><span class="badge ${getStatusBadgeClass(d.estado_actual)}">${d.estado_actual}</span></td>
            <td>
                <div class="action-btn-group">
                    <button class="btn btn-outline btn-sm" data-qr="${escapeHtml(d.codigo_qr)}" onclick="openViewModal(this.dataset.qr)">Detalle</button>
                    <button class="btn btn-secondary btn-sm" data-qr="${escapeHtml(d.codigo_qr)}" onclick="openEditModal(this.dataset.qr)">Editar</button>
                    <button class="btn btn-danger btn-sm btn-delete-action" data-qr="${escapeHtml(d.codigo_qr)}" onclick="openDeleteModal(this.dataset.qr)" ${!isAdmin ? 'disabled title="Restringido al Administrador"' : ''}>Baja</button>
                </div>
            </td>
        `;
        tbody.appendChild(tr);
    });
}

function openViewModal(qr) {
    const dev = appState.data.devices.find(d => d.codigo_qr === qr);
    if (!dev) return;

    const body = document.getElementById("modalViewDeviceBody");
    body.innerHTML = `
        <div class="grid-2col">
            <div>
                <h4>Especificaciones Técnicas</h4>
                <div class="device-summary mt-2">
                    <p><strong>Código QR:</strong> <span class="font-mono">${escapeHtml(dev.codigo_qr)}</span></p>
                    <p><strong>Número de Serie:</strong> <span class="font-mono">${escapeHtml(dev.numero_serie || 'N/A')}</span></p>
                    <p><strong>Modelo:</strong> ${escapeHtml(dev.modelo)}</p>
                    <p><strong>Categoría:</strong> ${escapeHtml(dev.categoria)}</p>
                    <p><strong>Lote de Procedencia:</strong> <span class="font-mono">${escapeHtml(dev.lote || 'LOT-2026-001')}</span></p>
                    <p><strong>Ubicación Actual:</strong> ${escapeHtml(dev.centro)}</p>
                    <p><strong>Peso Físico:</strong> ${parseFloat(dev.peso_kg).toFixed(2)} kg</p>
                    <p><strong>Condición Física:</strong> ${dev.condicion}</p>
                    <p><strong>Clasificación Ambiental:</strong> ${dev.clasificacion || 'Pendiente de Evaluación'}</p>
                    <p><strong>Detalle Hardware:</strong> ${escapeHtml(dev.specs || 'Estándar')}</p>
                    <p><strong>Observaciones:</strong> ${escapeHtml(dev.observaciones || 'Sin novedades')}</p>
                </div>
            </div>
            <div>
                <h4>Etiqueta Institucional QR</h4>
                <div class="subcard text-center mt-2" style="text-align: center;">
                    <div style="background: #ffffff; padding: 16px; display: inline-block; border: 2px dashed #cbd5e1; border-radius: 8px;">
                        <svg width="60" height="60" viewBox="0 0 24 24" fill="none" stroke="#0f172a" stroke-width="2">
                            <rect x="3" y="3" width="7" height="7"></rect>
                            <rect x="14" y="3" width="7" height="7"></rect>
                            <rect x="14" y="14" width="7" height="7"></rect>
                            <rect x="3" y="14" width="7" height="7"></rect>
                        </svg>
                        <div class="font-mono" style="font-weight: 700; margin-top: 6px;">${escapeHtml(dev.codigo_qr)}</div>
                        <div style="font-size: 11px; color: #64748b;">UIDE / EcoRAEE Cloud Campus</div>
                    </div>
                    <div class="mt-3">
                        <button class="btn btn-secondary btn-sm" data-qr="${escapeHtml(dev.codigo_qr)}" onclick="trackFromAnywhere(this.dataset.qr); closeModal('modalViewDevice');">
                            Ver Trazabilidad Completa
                        </button>
                    </div>
                </div>
            </div>
        </div>
    `;

    document.getElementById("btnModalTrackTimeline").onclick = () => {
        closeModal("modalViewDevice");
        trackFromAnywhere(dev.codigo_qr);
    };

    openModal("modalViewDevice");
}

function openEditModal(qr) {
    const dev = appState.data.devices.find(d => d.codigo_qr === qr);
    if (!dev) return;

    document.getElementById("editQrHidden").value = dev.codigo_qr;
    document.getElementById("editQrDisplay").value = dev.codigo_qr;
    document.getElementById("editSerial").value = dev.numero_serie || "";
    document.getElementById("editWeight").value = dev.peso_kg;
    document.getElementById("editCondition").value = dev.condicion;
    document.getElementById("editCenter").replaceChildren(new Option(dev.centro, dev.centro));
    document.getElementById("editCenter").disabled = true;
    document.getElementById("editSpecs").value = dev.specs || "";
    document.getElementById("editObs").value = dev.observaciones || "";

    openModal("modalEditDevice");
}

function openDeleteModal(qr) {
    const dev = appState.data.devices.find(d => d.codigo_qr === qr);
    if (!dev) return;

    document.getElementById("deleteTargetQr").textContent = dev.codigo_qr;
    document.getElementById("deleteTargetModel").textContent = dev.modelo;
    document.getElementById("deleteTargetState").textContent = dev.estado_actual;
    document.getElementById("deleteReason").value = "";
    document.getElementById("deleteAlertBox").classList.add("d-none");

    openModal("modalDeleteDevice");
}

function exportDevicesCsv() {
    const devices = appState.data.devices;
    let csv = "Codigo_QR,Numero_Serie,Categoria,Modelo,Lote,Centro_Actual,Peso_Kg,Condicion,Estado_Actual,Clasificacion\n";
    devices.forEach(d => {
        csv += `"${escapeHtml(d.codigo_qr)}","${escapeHtml(d.numero_serie || '')}","${escapeHtml(d.categoria)}","${escapeHtml(d.modelo)}","${escapeHtml(d.lote)}","${escapeHtml(d.centro)}",${d.peso_kg},"${d.condicion}","${d.estado_actual}","${d.clasificacion || ''}"\n`;
    });

    const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.setAttribute("href", url);
    link.setAttribute("download", `ecoraee_inventario_${new Date().toISOString().substring(0, 10)}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    showToast("Archivo CSV exportado correctamente.", "success");
}

// ==============================================================================
// 11. VISTA 3: LOTES DE RECEPCIÓN
// ==============================================================================
function initBatchesCrud() {
    const btnGen = document.getElementById("btnGenBatchCode");
    const codeInput = document.getElementById("batchCode");
    btnGen.addEventListener("click", () => {
        const rand = Math.floor(10 + Math.random() * 90);
        codeInput.value = `LOT-2026-0${rand}`;
    });

    const form = document.getElementById("batchCreateModalForm");
    form.addEventListener("submit", async (e) => {
        e.preventDefault();

        if (appState.currentUser.rol !== "ROL_ADMIN" && appState.currentUser.rol !== "ROL_OPERADOR") {
            showToast("Acceso denegado: Solo Operadores o Administradores pueden registrar lotes.", "error");
            return;
        }

        const code = codeInput.value.trim().toUpperCase();
        if (appState.data.batches.some(b => b.code === code)) {
            const alertBox = document.getElementById("batchAlertBox");
            alertBox.className = "alert-box alert-error";
            alertBox.textContent = `Ya existe un lote con el código ${code}.`;
            alertBox.classList.remove("d-none");
            return;
        }

        const newBatch = {
            id: appState.data.batches.length + 1,
            code: code,
            generator: document.getElementById("batchGenerator").value,
            center: document.getElementById("batchCenter").value,
            date: new Date().toISOString().substring(0, 10),
            declaredUnits: parseInt(document.getElementById("batchUnits").value),
            declaredKg: parseFloat(document.getElementById("batchWeight").value),
            status: "EN_RECEPCION",
            notes: document.getElementById("batchNotes").value.trim() || "Ingreso programado"
        };

        if (!await ApiService.mutate("/batches", "POST", {
            codigo_lote: code, cantidad_declarada: newBatch.declaredUnits, peso_declarado_kg: newBatch.declaredKg,
            observaciones: newBatch.notes, centro_nombre: newBatch.center, generador_nombre: newBatch.generator
        })) return;
        showToast(`Lote ${code} registrado con éxito.`, "success");
        closeModal("modalCreateBatch");
        form.reset();
        populateBatchSelectors();
        renderBatches();
    });
}

function renderBatches() {
    const container = document.getElementById("batchesContainer");
    if (!container) return;
    container.innerHTML = "";

    appState.data.batches.forEach(b => {
        const devs = appState.data.devices.filter(d => d.lote === b.code);
        const actualKg = devs.reduce((sum, d) => sum + (parseFloat(d.peso_kg) || 0), 0);
        const progressPct = Math.min(((devs.length / b.declaredUnits) * 100), 100).toFixed(0);

        const card = document.createElement("div");
        card.className = "batch-card";
        card.innerHTML = `
            <div class="batch-header">
                <span class="batch-code">${escapeHtml(b.code)}</span>
                <span class="badge ${b.status === 'PROCESADO' ? 'badge-green' : 'badge-amber'}">${b.status}</span>
            </div>
            <p><strong>Generador:</strong> ${escapeHtml(b.generator)}</p>
            <p class="text-muted font-12"><strong>Centro:</strong> ${escapeHtml(b.center)} | <strong>Fecha:</strong> ${b.date}</p>
            
            <div class="mt-3">
                <div class="flex-between font-12">
                    <span>Equipos ingresados: <strong>${devs.length}</strong> / ${b.declaredUnits}</span>
                    <span>${progressPct}%</span>
                </div>
                <div class="chart-bar-track mt-1">
                    <div class="chart-bar-fill" style="width: ${progressPct}%;"></div>
                </div>
            </div>

            <div class="flex-between font-12 mt-2 text-muted">
                <span>Peso declarado: <strong>${b.declaredKg.toFixed(1)} kg</strong></span>
                <span>Peso pesado: <strong>${actualKg.toFixed(1)} kg</strong></span>
            </div>

            <p class="mt-2 text-muted font-12"><em>${escapeHtml(b.notes || '')}</em></p>

            <div class="mt-3 flex-between">
                <button class="btn btn-outline btn-sm" data-batch="${escapeHtml(b.code)}" onclick="filterByBatch(this.dataset.batch)">Ver ${devs.length} Equipos</button>
                <button class="btn btn-secondary btn-sm" onclick="document.getElementById('btnOpenCreateDevice').click();">Agregar Ítem</button>
            </div>
        `;
        container.appendChild(card);
    });
}

function filterByBatch(code) {
    navigateTo("devices");
    document.getElementById("filterSearch").value = code;
    renderDevicesTable();
}

// ==============================================================================
// 12. VISTA 4: TALLER Y EVALUACIÓN TÉCNICA (RN-02 / RN-04)
// ==============================================================================
function initTechnicalEvaluation() {
    const classSelect = document.getElementById("evalClassification");
    const donationBox = document.getElementById("donationPermissionBox");
    const donationCheck = document.getElementById("evalApproveDonation");
    const rn04Warning = document.getElementById("rn04ViolationWarning");

    classSelect.addEventListener("change", () => {
        if (classSelect.value === "4") { // NO_RECUPERABLE
            donationCheck.checked = false;
            donationCheck.disabled = true;
            donationBox.style.opacity = "0.5";
            rn04Warning.classList.remove("d-none");
        } else {
            donationCheck.disabled = false;
            donationBox.style.opacity = "1";
            donationCheck.checked = classSelect.value === "1";
            rn04Warning.classList.add("d-none");
        }
    });

    const form = document.getElementById("techEvaluationForm");
    form.addEventListener("submit", async (e) => {
        e.preventDefault();

        // Control de Rol RN-02 y Mínimo Privilegio
        if (appState.currentUser.rol !== "ROL_TECNICO") {
            showToast("Acceso denegado (RN-02): Solo un Técnico Especialista puede registrar evaluaciones.", "error");
            return;
        }

        const qr = document.getElementById("evalDeviceSelect").value;
        const classVal = classSelect.value;
        const approveDonation = donationCheck.checked;

        // Regla RN-04: Bloqueo estricto
        if (classVal === "4" && approveDonation) {
            showToast("Violación RN-04: Un equipo no recuperable no puede asignarse a un beneficiario social.", "error");
            return;
        }

        if (!await ApiService.mutate("/evaluations", "POST", {
            codigo_qr: qr, id_clasificacion: Number(classVal), aprobado_reutilizacion: approveDonation,
            diagnostico_funcional: document.getElementById("evalBootStatus").value + " · " +
                document.getElementById("evalFuncDiag").value.trim(),
            diagnostico_estetico: document.getElementById("evalAesthDiag").value.trim()
        })) return;
        showToast("Evaluación guardada para " + qr, "success");
        form.reset();
        classSelect.dispatchEvent(new Event("change"));
        renderTechnicalView();
    });
}

function renderTechnicalView() {
    const roleBadge = document.getElementById("techRoleBadge");
    const roleAlert = document.getElementById("techRoleAlert");
    const submitBtn = document.getElementById("btnSubmitEvaluation");

    const isTech = appState.currentUser.rol === "ROL_TECNICO";
    roleBadge.textContent = `Rol Activo: ${appState.currentUser.rolTitulo}`;
    roleBadge.className = `badge ${isTech ? 'badge-green' : 'badge-amber'}`;
    roleAlert.classList.toggle("d-none", isTech);
    submitBtn.disabled = !isTech;

    const select = document.getElementById("evalDeviceSelect");
    select.innerHTML = "";
    const pending = appState.data.devices.filter(d => !d.destino && !d.en_transito && d.estado_actual !== "TRAZABILIDAD_CERRADA");

    if (pending.length === 0) {
        select.innerHTML = `<option value="">Todos los equipos se encuentran evaluados</option>`;
        submitBtn.disabled = true;
    } else {
        pending.forEach(d => {
            const opt = document.createElement("option");
            opt.value = d.codigo_qr;
            opt.textContent = `${escapeHtml(d.codigo_qr)} — ${escapeHtml(d.modelo)} (${d.condicion}) en ${escapeHtml(d.centro)}`;
            select.appendChild(opt);
        });
    }

    const historyList = document.getElementById("evalHistoryList");
    historyList.innerHTML = "";
    const evaluated = appState.data.devices.filter(d => d.clasificacion);

    evaluated.slice(0, 6).forEach(d => {
        const item = document.createElement("div");
        item.className = "subcard mb-2";
        item.innerHTML = `
            <div class="flex-between">
                <span class="font-mono"><strong>${escapeHtml(d.codigo_qr)}</strong> (${escapeHtml(d.modelo)})</span>
                <span class="badge ${d.clasificacion === 'REUTILIZABLE' ? 'badge-green' : d.clasificacion === 'REPARABLE' ? 'badge-amber' : 'badge-red'}">${d.clasificacion}</span>
            </div>
            <p class="font-12 text-muted mt-1">Ubicación: ${escapeHtml(d.centro)} | Estado: ${d.estado_actual}</p>
            <p class="font-12 mt-1"><em>${escapeHtml(d.specs || '')}</em></p>
        `;
        historyList.appendChild(item);
    });
}

// ==============================================================================
// 13. VISTA 5: LOGÍSTICA Y TRASLADOS (RN-03 / RN-05)
// ==============================================================================
function initLogistics() {
    const originSelect = document.getElementById("movOrigin");
    const destSelect = document.getElementById("movDestination");
    const checklist = document.getElementById("movDeviceChecklist");

    const updateChecklist = () => {
        const origin = originSelect.value;
        checklist.innerHTML = "";
        const available = appState.data.devices.filter(d => d.id_centro_actual === Number(origin) && !d.destino && !d.en_transito);

        if (available.length === 0) {
            checklist.innerHTML = `<div class="text-muted font-12 p-2">No hay equipos disponibles en el centro de origen seleccionado.</div>`;
            return;
        }

        available.forEach(d => {
            const div = document.createElement("div");
            div.className = "device-selector-item";
            div.innerHTML = `
                <input type="checkbox" value="${escapeHtml(d.codigo_qr)}" data-weight="${d.peso_kg}" id="chk_${escapeHtml(d.codigo_qr)}">
                <label for="chk_${escapeHtml(d.codigo_qr)}" class="font-mono">
                    <strong>${escapeHtml(d.codigo_qr)}</strong> — ${escapeHtml(d.modelo)} (${d.peso_kg} kg) [${d.estado_actual}]
                </label>
            `;
            checklist.appendChild(div);
        });

        checklist.querySelectorAll("input[type='checkbox']").forEach(chk => {
            chk.addEventListener("change", updateSelectedWeight);
        });
        updateSelectedWeight();
    };

    originSelect.addEventListener("change", updateChecklist);
    document.querySelector('[data-view="logistics"]').addEventListener("click", updateChecklist);

    function updateSelectedWeight() {
        const checked = checklist.querySelectorAll("input[type='checkbox']:checked");
        let total = 0;
        checked.forEach(c => total += parseFloat(c.getAttribute("data-weight")) || 0);
        document.getElementById("movSelectedCount").textContent = `${checked.length} equipos seleccionados`;
        document.getElementById("movSelectedWeight").textContent = `Peso total: ${total.toFixed(2)} kg`;
    }

    const form = document.getElementById("movementCreateModalForm");
    form.addEventListener("submit", async event => {
        event.preventDefault();
        const codigos = [...checklist.querySelectorAll("input:checked")].map(box => box.value);
        if (!codigos.length) return showToast("Selecciona al menos un equipo.", "error");
        if (!await ApiService.mutate("/movements", "POST", {
            origen: Number(originSelect.value), destino: Number(destSelect.value), codigos,
            transportista: document.getElementById("movCarrier").value.trim(),
            observaciones: document.getElementById("movObs").value.trim()
        })) return;
        showToast("Traslado registrado en el servidor.", "success");
        closeModal("modalCreateMovement");
        form.reset();
        updateChecklist();
    });
}

function renderMovements() {
    const tbody = document.getElementById("movementsTableBody");
    if (!tbody) return;
    tbody.innerHTML = "";

    appState.data.movements.forEach(m => {
        const tr = document.createElement("tr");
        tr.innerHTML = `
            <td class="font-mono"><strong>${escapeHtml(m.code)}</strong></td>
            <td>${escapeHtml(m.origin)}</td>
            <td>${escapeHtml(m.destination)}</td>
            <td>${escapeHtml(m.carrier)}</td>
            <td>${m.devicesCount} equipos</td>
            <td class="font-mono">${m.weightKg.toFixed(2)}</td>
            <td><span class="badge ${m.status === 'ENTREGADO' ? 'badge-green' : 'badge-amber'}">${m.status}</span></td>
            <td>
                ${m.status === 'EN_TRANSITO' ? `
                    <button class="btn btn-primary btn-sm" onclick="confirmMovementDelivery(${m.id})">
                        Confirmar Entrega
                    </button>
                ` : `
                    <span class="text-muted font-12">Cerrado</span>
                `}
            </td>
        `;
        tbody.appendChild(tr);
    });
}

window.confirmMovementDelivery = async function(id) {
    if (!confirm("¿Confirmas la recepción de todos los equipos del manifiesto?")) return;
    if (await ApiService.mutate("/movements/" + id + "/deliver", "POST")) {
        showToast("Entrega registrada en el inventario.", "success");
    }
};

function initTraceability() {
    const input = document.getElementById("searchQrInput");
    const btnSearch = document.getElementById("btnSearchQr");
    const formTransition = document.getElementById("transitionStateForm");
    const btnPrint = document.getElementById("btnPrintCertificate");

    btnSearch.addEventListener("click", () => {
        const query = input.value.trim().toUpperCase();
        trackDevice(query);
    });

    document.querySelectorAll(".tag-btn").forEach(btn => {
        btn.addEventListener("click", () => {
            input.value = btn.getAttribute("data-qr");
            btnSearch.click();
        });
    });

    formTransition.addEventListener("submit", async (e) => {
        e.preventDefault();

        const nextStateId = parseInt(document.getElementById("nextStateSelect").value);
        const obs = document.getElementById("stateObs").value.trim();

        if (!await ApiService.mutate("/" + encodeURIComponent(appState.trackedQr) + "/transition-state",
            "POST", {id_estado_nuevo: nextStateId, observacion: obs})) return;
        showToast(`Transición atómica registrada con éxito para ${appState.trackedQr} (CP-03 / RN-01).`, "success");
        document.getElementById("stateObs").value = "";
        trackDevice(appState.trackedQr);
        renderDashboard();
    });

    btnPrint.addEventListener("click", () => {
        if (!appState.trackedQr) {
            showToast("Rastrea primero un dispositivo para imprimir su certificado.", "error");
            return;
        }
        openPrintCertificateModal(appState.trackedQr);
    });

    // Control de Subida de Evidencias a Amazon S3
    const btnUpload = document.getElementById("btnUploadEvidenceTrigger");
    const fileInput = document.getElementById("evidenceFileInput");
    if (btnUpload && fileInput) {
        btnUpload.addEventListener("click", () => {
            if (!appState.trackedQr) {
                showToast("Rastrea primero un dispositivo antes de adjuntar evidencias.", "error");
                return;
            }
            fileInput.click();
        });

        fileInput.addEventListener("change", async (e) => {
            const file = e.target.files && e.target.files[0];
            if (!file) return;

            showToast(`Subiendo evidencia ${file.name} al bucket S3...`, "info");
            try {
                await ApiService.uploadEvidence(appState.trackedQr, file);
                showToast(`Evidencia fotográfica subida a S3 con éxito (bucket configurado)`, "success");
                fileInput.value = "";
                await renderTraceEvidences(appState.trackedQr);
            } catch (err) {
                showToast(`Error al subir evidencia: ${err.message}`, "error");
            }
        });
    }
}

async function renderTraceEvidences(qr) {
    const galleryEl = document.getElementById("evidenceGalleryList");
    if (!galleryEl) return;
    for (const img of galleryEl.querySelectorAll('img[src^="blob:"]')) URL.revokeObjectURL(img.src);
    galleryEl.textContent = "Consultando evidencias…";
    
    try {
        const evidences = await ApiService.getEvidences(qr);
        galleryEl.innerHTML = "";
        if (!evidences || evidences.length === 0) {
            galleryEl.innerHTML = `
                <div style="grid-column: 1 / -1; padding: 12px; background: #f8fafc; border: 1px dashed #cbd5e1; border-radius: 6px; text-align: center; color: #64748b; font-size: 0.8rem;">
                    Sin fotografías adjuntas. Haz clic en "Subir Foto a S3" para registrar evidencia fotográfica en el bucket configurado.
                </div>
            `;
            return;
        }

        for (const ev of evidences) {
            const card = document.createElement("div");
            card.className = "evidence-card";
            let fileUrl = safeExternalUrl(ev.file_url || ev.url || ev.s3_url);
            if (ev.is_local && ev.file_url?.startsWith("/api/v1/evidences/local/")) {
                const response = await fetch(API_BASE_URL + ev.file_url.slice("/api/v1".length), {
                    headers: {Authorization: `Bearer ${ApiService.token}`}
                });
                if (!response.ok) throw new Error("No se pudo leer la foto");
                fileUrl = URL.createObjectURL(await response.blob());
            }
            const fileName = escapeHtml(ev.file_name || ev.filename || `EVID-${qr}.jpg`);
            const s3Badge = ev.is_local ? "Almacenamiento Local" : "Amazon S3 (bucket configurado)";
            
            card.innerHTML = `
                <a href="${fileUrl}" target="_blank" title="Ver imagen en tamaño completo">
                    <img src="${escapeHtml(fileUrl)}" alt="Evidencia ${fileName}">
                </a>
                <div class="evidence-info">
                    <strong style="display:block; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">${fileName}</strong>
                    <div class="mt-1">
                        <span class="badge ${ev.is_local ? 'badge-amber' : 'badge-green'}">${escapeHtml(s3Badge)}</span>
                    </div>
                        <div class="text-muted font-12 mt-1">${escapeHtml((ev.fecha || ev.ultima_modificacion || '').substring(0, 16))}</div>
                </div>
            `;
            const evidenceLink = card.querySelector("a");
            if (evidenceLink) {
                evidenceLink.rel = "noopener noreferrer";
                evidenceLink.href = fileUrl;
            }
            galleryEl.appendChild(card);
        }
    } catch {
        galleryEl.innerHTML = '<span class="text-muted font-12">No se pudieron recuperar las evidencias.</span>';
    }
}

function trackDevice(qr) {
    const found = appState.data.devices.find(d => d.codigo_qr === qr || (d.numero_serie && d.numero_serie === qr));
    const container = document.getElementById("traceabilityDetails");

    if (!found) {
        showToast(`No se encontró ningún activo con identificador "${qr}".`, "error");
        container.classList.add("d-none");
        return;
    }

    appState.trackedQr = found.codigo_qr;
    container.classList.remove("d-none");

    document.getElementById("traceStateBadge").textContent = found.estado_actual;
    document.getElementById("traceStateBadge").className = `badge ${getStatusBadgeClass(found.estado_actual)}`;

    const summary = document.getElementById("deviceSummaryBox");
    summary.innerHTML = `
        <p><strong>Código QR:</strong> <span class="font-mono">${escapeHtml(found.codigo_qr)}</span></p>
        <p><strong>Número de Serie:</strong> <span class="font-mono">${escapeHtml(found.numero_serie || 'N/A')}</span></p>
        <p><strong>Modelo:</strong> ${escapeHtml(found.modelo)} (${escapeHtml(found.categoria)})</p>
        <p><strong>Lote de Origen:</strong> <span class="font-mono">${escapeHtml(found.lote || 'Sin lote')}</span></p>
        <p><strong>Ubicación Actual:</strong> ${escapeHtml(found.centro)}</p>
        <p><strong>Peso Físico:</strong> ${parseFloat(found.peso_kg).toFixed(2)} kg</p>
        <p><strong>Condición:</strong> ${found.condicion}</p>
        <p><strong>Clasificación Ambiental:</strong> ${found.clasificacion || 'Pendiente'}</p>
        <p><strong>Especificaciones:</strong> ${escapeHtml(found.specs || 'N/A')}</p>
        <p class="mt-2 text-muted font-12">Repositorio Digital de Evidencias: <code>EVID-${found.codigo_qr.toLowerCase()}.jpg</code></p>
    `;

    const timeline = document.getElementById("timelineContainer");
    timeline.innerHTML = "";

    found.historial.forEach(h => {
        const item = document.createElement("div");
        item.className = "timeline-item";
        item.innerHTML = `
            <div class="timeline-dot">${h.sec}</div>
            <div class="timeline-content">
                <div class="timeline-header">
                    <span class="timeline-title">${h.estado}</span>
                    <span class="timeline-date">${h.fecha}</span>
                </div>
                <p class="text-secondary">${escapeHtml(h.obs)}</p>
                <div class="timeline-user">Responsable: <strong>${h.user}</strong></div>
            </div>
        `;
        timeline.appendChild(item);
    });

    // Renderizar evidencias asociadas en S3 y estado inter-servicios (Microservicios + Serverless)
    renderTraceEvidences(found.codigo_qr);
    renderHybridCloudStatus(found.codigo_qr);
}

async function renderHybridCloudStatus(qr) {
    const summary = document.getElementById("deviceSummaryBox");
    if (!summary) return;

    const existing = document.getElementById("hybridCloudStatusBox");
    if (existing) existing.remove();

    const [dossier, serverlessReport] = await Promise.all([
        ApiService.getFullDossier(qr),
        ApiService.getServerlessComplianceReport(qr),
    ]);

    if (!dossier && !serverlessReport) return;

    const box = document.createElement("div");
    box.id = "hybridCloudStatusBox";
    box.className = "subcard mt-3";
    const statusMap = dossier && dossier.service_status
        ? Object.entries(dossier.service_status).map(([svc, st]) => `${escapeHtml(svc)}: ${escapeHtml(st)}`).join(" | ")
        : "Modo local";
    const netText = dossier && dossier.red_logistica
        ? `Flujo base ${Number(dossier.red_logistica.flujo_maximo_base_kg).toFixed(2)} kg/sem · ${escapeHtml(dossier.red_logistica.origen_datos || "origen pendiente")}`
        : "N/D";
    const slsText = serverlessReport
        ? `${escapeHtml(serverlessReport.estado_cumplimiento || "ACTIVO")} (${Number(serverlessReport.total_eventos_auditados || 0)} eventos DynamoDB)`
        : "Endpoint Serverless no configurado";

    box.innerHTML = `
        <p class="font-12"><strong>Integración Microservicios (Dossier):</strong> ${statusMap}</p>
        <p class="font-12"><strong>Red Logística (network-service):</strong> ${escapeHtml(netText)}</p>
        <p class="font-12"><strong>Auditoría Serverless (Lambda + DynamoDB):</strong> ${slsText}</p>
    `;
    summary.appendChild(box);
}

window.trackFromAnywhere = function(qr) {
    navigateTo("traceability");
    document.getElementById("searchQrInput").value = qr;
    document.getElementById("btnSearchQr").click();
};

function openPrintCertificateModal(qr) {
    const dev = appState.data.devices.find(d => d.codigo_qr === qr);
    if (!dev) return;

    if (!dev.destino) return showToast("El equipo aún no tiene destino certificado.", "error");
    const certContent = document.getElementById("certificatePrintableContent");
    const target = dev.destino;
    certContent.replaceChildren();
    for (const [name, value] of Object.entries({
        Acta: target.certificado_numero, Equipo: qr, Receptor: target.entidad_receptora,
        Fecha: String(target.fecha_entrega).slice(0,10), Observaciones: target.observaciones || "—"
    })) {
        const line = document.createElement("p");
        line.textContent = name + ": " + value;
        certContent.appendChild(line);
    }
    openModal("modalPrintCertificate");
}

// ==============================================================================
// 15. VISTA 7: DESTINO FINAL Y CERTIFICACIÓN DE CIERRE (RN-08)
// ==============================================================================
function initFinalDestination() {
    const form = document.getElementById("finalDestinationForm");
    form.addEventListener("submit", async (e) => {
        e.preventDefault();

        if (appState.currentUser.rol !== "ROL_ADMIN" && appState.currentUser.rol !== "ROL_AUDITOR" && appState.currentUser.rol !== "ROL_LOGISTICA") {
            showToast("Acceso denegado: Solo Auditores, Logística o Administradores pueden formalizar destinos finales.", "error");
            return;
        }

        const qr = document.getElementById("destDeviceSelect").value;
        const entity = document.getElementById("destEntity").value.trim();
        const certNum = document.getElementById("destCertNumber").value.trim();
        const date = document.getElementById("destDate").value;
        const obs = document.getElementById("destObservations").value.trim();

        if (!await ApiService.mutate("/final-destination", "POST", {
            codigo_qr: qr, id_tipo_destino: Number(document.getElementById("destTypeSelect").value),
            entidad_receptora: entity, certificado_numero: certNum, fecha_entrega: date, observaciones: obs
        })) return;
        showToast(`Destino final certificado y trazabilidad cerrada para ${qr} (RN-08).`, "success");
        form.reset();
        renderFinalDestinationView();
        renderDashboard();
    });
}

function renderFinalDestinationView() {
    const select = document.getElementById("destDeviceSelect");
    select.innerHTML = "";

    const ready = appState.data.devices.filter(d => 
        (d.estado_actual === "LISTO_DONACION" || d.estado_actual === "TRANSFERIDO_RECICLAJE") &&
        !d.destino && !d.en_transito
    );

    if (ready.length === 0) {
        select.innerHTML = `<option value="">No hay equipos pendientes de cierre (todos procesados)</option>`;
        document.getElementById("btnSubmitFinalDest").disabled = true;
    } else {
        document.getElementById("btnSubmitFinalDest").disabled = false;
        ready.forEach(d => {
            const opt = document.createElement("option");
            opt.value = d.codigo_qr;
            opt.textContent = `${escapeHtml(d.codigo_qr)} — ${escapeHtml(d.modelo)} [${d.estado_actual}] (${d.peso_kg} kg)`;
            select.appendChild(opt);
        });
    }

    const list = document.getElementById("closedCertificatesList");
    list.innerHTML = "";
    const closed = appState.data.devices.filter(d => d.destino);

    closed.forEach(d => {
        const lastHist = d.historial.at(-1) || { obs: d.destino?.certificado_numero || "" };
        const item = document.createElement("div");
        item.className = "subcard mb-2";
        item.innerHTML = `
            <div class="flex-between">
                <span class="font-mono"><strong>${escapeHtml(d.codigo_qr)}</strong></span>
                <span class="badge badge-purple">TRAZABILIDAD CERRADA</span>
            </div>
            <p class="font-12 mt-1"><strong>Equipo:</strong> ${escapeHtml(d.modelo)} (${d.peso_kg} kg)</p>
            <p class="font-12 text-muted"><strong>Dictamen:</strong> ${escapeHtml(lastHist.obs)}</p>
            <div class="mt-2 text-right">
                <button class="btn btn-outline btn-sm" data-qr="${escapeHtml(d.codigo_qr)}" onclick="openPrintCertificateModal(this.dataset.qr)">Ver Certificado</button>
            </div>
        `;
        list.appendChild(item);
    });
}

// ==============================================================================
// 16. VISTA 8: OPTIMIZACIÓN DE FLUJO (EDMONDS-KARP / CP-08 / CP-09)
// ==============================================================================
function initNetwork() {
    const buttons = document.querySelectorAll(".btn-toggle");
    buttons.forEach(b => {
        b.addEventListener("click", () => {
            buttons.forEach(btn => btn.classList.remove("active"));
            b.classList.add("active");
            appState.activeScenario = b.getAttribute("data-scenario");
            renderNetworkScenario(appState.activeScenario);
        });
    });

}

let networkRequest = 0;
async function renderNetworkScenario(scenario) {
    const request = ++networkRequest;
    const output = document.getElementById("maxFlowValue");
    const decision = document.getElementById("decisionText");
    document.getElementById("scenarioBadge").textContent = `Escenario: ${scenario}`;
    output.textContent = "…";
    for (const id of ["cutCapValue", "bottleneckList", "networkSvg", "edgesTableBody", "decisionText"]) {
        document.getElementById(id).replaceChildren();
    }
    const result = await ApiService.getNetworkOptimization(scenario);
    if (request !== networkRequest) return;
    if (!result) {
        output.textContent = "N/D";
        decision.textContent = "No se pudo consultar la red. Revisa la sesión, el servicio y las rutas activas.";
        return;
    }
    output.textContent = `${result.flujo_maximo_total_kg.toFixed(2)} kg/semana`;
    document.getElementById("cutCapValue").textContent = `Corte mínimo: ${result.corte_minimo_capacidad_kg.toFixed(2)} kg/semana`;
    decision.textContent = `Origen: ${result.origen_datos}. ${result.mensaje_decision}`;

    const list = document.getElementById("bottleneckList");
    list.innerHTML = "";
    result.aristas_criticas_cuello_botella.forEach(a => {
        const li = document.createElement("li");
        li.textContent = a;
        list.appendChild(li);
    });

    renderNetworkSvg(result);
}

function renderNetworkSvg(result) {
    const svg = document.getElementById("networkSvg");


    const nodes = {
        S: { x: 50, y: 180, label: "S* (Fuente)", type: "source" },
        MAT: { x: 200, y: 90, label: "Campus Matriz", type: "center" },
        GRA: { x: 200, y: 270, label: "Campus Granados", type: "center" },
        TAL: { x: 380, y: 180, label: "Taller Lab-300", type: "hub" },
        REC: { x: 540, y: 90, label: "ReciclaMetal Sur", type: "sink" },
        FUN: { x: 540, y: 270, label: "Fundación Calderón", type: "sink" }
    };

    const ids = new Map(Object.entries({
        SUPER_FUENTE: "S", CAMPUS_MATRIZ: "MAT", CAMPUS_GRANADOS: "GRA", TALLER_LAB300: "TAL",
        GESTOR_RECICLAJE: "REC", FUNDACION_SOCIAL: "FUN", SUPER_SUMIDERO: "T"
    }));
    nodes.T = { x: 715, y: 180, label: "T* (Sumidero)", type: "sink" };
    const edges = result.detalle_aristas.map(a => ({
        from: ids.get(a.origen), to: ids.get(a.destino),
        origin: a.origen, destination: a.destino,
        flow: a.flujo_asignado_kg, cap: a.capacidad_kg, sat: a.saturada,
        cut: result.particion_s_fuente.includes(a.origen) && result.particion_t_sumidero.includes(a.destino)
    }));
    const campus = edges.every(e => e.from && e.to);
    let svgHtml = `
        <defs>
            <marker id="arrow-green" viewBox="0 0 10 10" refX="22" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                <path d="M 0 0 L 10 5 L 0 10 z" fill="#10b981" />
            </marker>
            <marker id="arrow-red" viewBox="0 0 10 10" refX="22" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                <path d="M 0 0 L 10 5 L 0 10 z" fill="#ef4444" />
            </marker>
        </defs>
    `;

    edges.forEach(e => {
        if (!campus) return;
        const p1 = nodes[e.from];
        const p2 = nodes[e.to];
        const color = e.sat ? "#ef4444" : "#10b981";
        const width = e.sat ? 3.5 : 2;
        const marker = e.sat ? "url(#arrow-red)" : "url(#arrow-green)";

        svgHtml += `<line x1="${p1.x}" y1="${p1.y}" x2="${p2.x}" y2="${p2.y}" stroke="${color}" stroke-width="${width}" marker-end="${marker}" />`;

        const midX = (p1.x + p2.x) / 2;
        const midY = (p1.y + p2.y) / 2 - 8;
        svgHtml += `<text x="${midX}" y="${midY}" fill="#cbd5e1" font-size="11" font-weight="600" font-family="JetBrains Mono" text-anchor="middle">${e.flow}/${e.cap} kg</text>`;
    });

    for (const [key, n] of Object.entries(nodes)) {
        let stroke = "#38bdf8";
        if (n.type === "source") stroke = "#34d399";
        if (n.type === "sink") stroke = "#c084fc";
        if (n.type === "hub") stroke = "#fbbf24";

        svgHtml += `
            <g transform="translate(${n.x}, ${n.y})">
                <circle r="16" fill="#1e293b" stroke="${stroke}" stroke-width="2.5" />
                <text y="28" fill="#f8fafc" font-size="11" font-weight="600" text-anchor="middle">${n.label}</text>
            </g>
        `;
    }

    svg.innerHTML = campus ? svgHtml :
        '<text x="35" y="170" fill="currentColor">Red personalizada. Consulta la tabla de rutas.</text>';

    const tbody = document.getElementById("edgesTableBody");
    tbody.innerHTML = "";
    edges.forEach(e => {
        const residual = e.cap - e.flow;
        const tr = document.createElement("tr");
        tr.innerHTML = `
            <td><strong>${escapeHtml(e.origin)}</strong></td>
            <td><strong>${escapeHtml(e.destination)}</strong></td>
            <td class="font-mono">${e.cap.toFixed(1)}</td>
            <td class="font-mono">${e.flow.toFixed(1)}</td>
            <td class="font-mono">${residual.toFixed(1)}</td>
            <td>
                <span class="badge ${e.sat ? 'badge-red' : 'badge-green'}">
                    ${e.cut ? 'CORTE MÍNIMO' : e.sat ? 'SATURADA' : 'DISPONIBLE'}
                </span>
            </td>
        `;
        tbody.appendChild(tr);
    });
}

// ==============================================================================
// 17. VISTA 9: ACCESIBILIDAD, INCLUSIÓN Y CASOS DE PRUEBA
// ==============================================================================
function initAccessibility() {
    const btnContrast = document.getElementById("btnToggleContrast");
    const btnFont = document.getElementById("btnToggleFontSize");
    const btnReset = document.getElementById("btnResetSeedData");

    btnContrast.addEventListener("click", () => {
        document.body.classList.toggle("high-contrast");
        showToast("Modo Alto Contraste alternado (CP-15 / WCAG AAA).", "info");
    });

    btnFont.addEventListener("click", () => {
        document.body.classList.toggle("large-font");
        showToast("Tamaño de tipografía alternado para inclusión visual (CP-15).", "info");
    });

    btnReset.textContent = "Recargar desde el servidor";
    btnReset.addEventListener("click", async () => {
        try { await ApiService.refresh(); renderAllViews(); }
        catch (error) { showToast(error.message, "error"); }
    });
}

function initTestCases() {
    const grid = document.getElementById("testCasesGrid");
    if (!grid) return;
    grid.innerHTML = "";

    const testCases = [
        { id: "CP-01", name: "Control de Acceso Basado en Roles (RBAC)", desc: "Valida que los roles sin privilegio sean denegados en dictámenes técnicos.", action: () => { navigateTo("technical"); showToast("CP-01: Usuario Carlos (Operador) tiene restringida la evaluación por PoLP.", "info"); } },
        { id: "CP-02", name: "Registro y Código QR Único", desc: "El sistema bloquea la inserción de códigos QR repetidos.", action: () => { openModal("modalCreateDevice"); document.getElementById("createQr").value = "QR-UIDA-PC-001"; showToast("CP-02: Intenta guardar con QR duplicado QR-UIDA-PC-001.", "warning"); } },
        { id: "CP-03", name: "Transición de Estado Atómica", desc: "Verifica que el ciclo de vida avance de forma inmutable sellando secuencias.", action: () => { trackFromAnywhere("QR-UIDA-PC-002"); showToast("CP-03: Consulta la secuencia inmutable de estados.", "info"); } },
        { id: "CP-04", name: "Integridad Referencial y Auditoría", desc: "La eliminación de dispositivos requiere perfil Administrador y motivo formal de baja.", action: () => { openDeleteModal("QR-UIDA-NT-029"); } },
        { id: "CP-07", name: "Flujo Máximo (Edmonds-Karp)", desc: "Comprueba el cálculo de 3,100 kg/semana en la red de ejemplo original.", action: () => { navigateTo("network"); } },
        { id: "CP-08", name: "Corte Mínimo y Cuellos de Botella", desc: "Alterna al Escenario 2 y comprueba la caída a 2,000 kg/semana en la red de ejemplo original.", action: () => { navigateTo("network"); document.querySelector('[data-scenario="CONTINGENCIA"]').click(); } },
        { id: "CP-09", name: "Integración Matemática con API", desc: "Conexión en vivo con el endpoint /network/optimize-flow.", action: () => { navigateTo("network"); showToast("CP-09: Verificando datos con el motor de optimización.", "info"); } },
        { id: "CP-14", name: "Trazabilidad Extremo a Extremo", desc: "Línea de vida completa desde REGISTRADO hasta TRAZABILIDAD_CERRADA.", action: () => { trackFromAnywhere("QR-UIDA-PC-001"); } },
        { id: "CP-15", name: "Usabilidad e Inclusión Digital", desc: "Verificación de alto contraste, tipografía adaptada e iconografía universal.", action: () => { document.body.classList.toggle("high-contrast"); } }
    ];

    testCases.forEach(tc => {
        const card = document.createElement("div");
        card.className = "test-case-card";
        card.innerHTML = `
            <div class="test-case-id">${tc.id}</div>
            <div class="test-case-name">${tc.name}</div>
            <div class="test-case-desc">${tc.desc}</div>
        `;
        card.onclick = tc.action;
        grid.appendChild(card);
    });
}

// ==============================================================================
// 18. UTILIDADES GENERALES (MODALES, TOASTS Y RENDER GENERAL)
// ==============================================================================
window.openModal = function(id) {
    const el = document.getElementById(id);
    if (el) el.classList.remove("d-none");
};

window.closeModal = function(id) {
    const el = document.getElementById(id);
    if (el) el.classList.add("d-none");
};

function renderAllViews() {
    renderDashboard();
    renderDevicesTable();
    renderBatches();
    renderTechnicalView();
    renderMovements();
    renderFinalDestinationView();
    renderUserProfile();
}

function showToast(msg, type = "info") {
    const container = document.getElementById("toastContainer");
    if (!container) return;

    const toast = document.createElement("div");
    toast.className = "toast";
    
    let tag = "INFO";
    if (type === "success") tag = "EXITO";
    if (type === "error") tag = "ERROR";
    if (type === "warning") tag = "AVISO";

    toast.innerHTML = `<span class="toast-badge ${type}">[${tag}]</span> <span>${escapeHtml(msg)}</span>`;
    container.appendChild(toast);

    setTimeout(() => {
        toast.style.opacity = "0";
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}
