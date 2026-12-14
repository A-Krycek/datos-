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

function escapeCsvCell(value) {
    const raw = String(value ?? "");
    const safe = /^[=+\-@\t\r]/.test(raw) ? `'${raw}` : raw;
    return `"${safe.replace(/"/g, '""')}"`;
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
const byId = id => document.getElementById(id);
const allowed = (...roles) => roles.includes(appState.currentUser.rol);
const canRegister = () => allowed("ROL_ADMIN", "ROL_OPERADOR");
const canMove = () => allowed("ROL_ADMIN", "ROL_LOGISTICA");
const canClose = () => allowed("ROL_ADMIN", "ROL_LOGISTICA");
const canEdit = () => canRegister() || allowed("ROL_TECNICO");

async function apiError(response) {
    const {detail} = await response.json().catch(() => ({}));
    if (typeof detail === "string") return detail;
    if (response.status === 422) return "Revisa los campos obligatorios, su formato y longitud.";
    return "No se pudo completar la operación. Código " + response.status;
}

const SESSION_TOKEN_KEY = "ecoraee_session_token";

function saveSessionToken(token) {
    try {
        if (token) sessionStorage.setItem(SESSION_TOKEN_KEY, token);
        else sessionStorage.removeItem(SESSION_TOKEN_KEY);
    } catch {}
}

function readSessionToken() {
    try {
        return sessionStorage.getItem(SESSION_TOKEN_KEY);
    } catch {
        return null;
    }
}

function clearSessionToken() {
    try {
        sessionStorage.removeItem(SESSION_TOKEN_KEY);
    } catch {}
}

function isPageReload() {
    try {
        const navEntry = performance.getEntriesByType?.("navigation")?.[0];
        if (navEntry && navEntry.type) return navEntry.type === "reload";
        return performance.navigation?.type === 1;
    } catch {
        return false;
    }
}

function buildUserFromProfile(username, role, profile) {
    const foundUser = {
        username, nombres: username, apellidos: "",
        rol: role, rolTitulo: role, permisos: [], restricciones: [],
        cargo: role, departamento: "EcoRAEE"
    };
    for (const key of ["nombres", "apellidos", "correo", "telefono", "direccion"]) {
        if (profile && profile[key]) foundUser[key] = profile[key];
    }
    return foundUser;
}

const ApiService = {
    async account(path, data) {
        const response = await fetch(API_BASE_URL + "/auth/" + path, {
            method: data ? "POST" : "GET", cache: "no-store",
            headers: {Authorization: "Bearer " + this.token, "Content-Type":"application/json"},
            body: data ? JSON.stringify(data) : undefined
        });
        if (!response.ok) throw new Error(await apiError(response));
        return response.json();
    },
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
                text.textContent = "Autenticación en línea";
                badge.title = `Conectado exitosamente con la API en ${API_BASE_URL}`;
                return true;
            }
            throw new Error();
        } catch {
            appState.apiAvailable = false;
            badge.className = "system-status-badge online";
            badge.style.background = "#fef2f2";
            badge.style.color = "#991b1b";
            text.textContent = isMixedContent ? "Se requiere una API HTTPS" : "Autenticación sin conexión";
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
        if (!response.ok) throw new Error(await apiError(response));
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
                declaredUnits: b.cantidad_declarada, declaredKg: b.peso_declarado_kg,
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
        const categories = byId("filterCategory");
        const selected = categories.value;
        categories.replaceChildren(new Option("Todas las categorías", ""));
        for (const name of [...new Set(appState.data.devices.map(d => d.categoria))].sort()) {
            categories.add(new Option(name, name));
        }
        categories.value = [...categories.options].some(o => o.value === selected) ? selected : "";
        refreshBatchFilter();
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
        if (!res.ok) throw new Error(await apiError(res));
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
    DeviceQR.init();
    initFinalDestination();
    initNetwork();
    initAccessibility();
    initTestCases();
    await ApiService.checkHealth();
    const restored = await restoreSessionOnReload();
    applyLeastPrivilege();
    renderAllViews();
    if (restored) DeviceQR.resume();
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
    if (matchMedia("(max-width: 992px)").matches) {
        byId("menuToggle").setAttribute("aria-expanded", "false");
        document.querySelector(".sidebar").classList.remove("expanded");
        window.scrollTo(0,0);
    }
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
function bindKeyboardButton(element, action) {
    if (!element) return;
    element.addEventListener("keydown", (event) => {
        if (event.key === "Enter" || event.key === " ") {
            event.preventDefault();
            action();
        }
    });
}

async function restoreSessionOnReload() {
    const storedToken = readSessionToken();
    if (!storedToken) return false;
    if (!isPageReload()) {
        clearSessionToken();
        return false;
    }
    if (!appState.apiAvailable) return false;
    ApiService.token = storedToken;
    try {
        const profile = await ApiService.account("me");
        await ApiService.refresh();
        appState.currentUser = buildUserFromProfile(profile.username, profile.role, profile);
        updateSessionUI();
        closeModal("modalLogin", true);
        return true;
    } catch {
        ApiService.token = null;
        clearSessionToken();
        return false;
    }
}

function initSessionAndAuth() {
    byId("btnLogout").onclick = async () => {
        if (ApiService.token) {
            await ApiService.account("logout", {}).catch(() => {});
        }
        ApiService.token = null;
        clearSessionToken();
        location.reload();
    };
    byId("menuToggle").onclick = event => {
        const open = document.querySelector(".sidebar").classList.toggle("expanded");
        event.currentTarget.setAttribute("aria-expanded", String(open));
    };
    // Abrir perfil desde la barra superior y barra lateral
    const headerProfile = document.getElementById("btnHeaderProfile");
    headerProfile.addEventListener("click", () => navigateTo("profile"));
    bindKeyboardButton(headerProfile, () => navigateTo("profile"));
    bindKeyboardButton(document.getElementById("sidebarProfileTrigger"), () => navigateTo("profile"));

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

        const previousToken = ApiService.token;
        const previousData = appState.data;
        byId("btnSubmitLogin").disabled = true;
        try {
            if (!appState.apiAvailable) await ApiService.checkHealth();
            const authResult = await ApiService.login(username, pass);
            const profile = await ApiService.account("me");
            await ApiService.refresh();
            resetSessionForms();
            appState.trackedQr = null;
            document.getElementById("traceabilityDetails").classList.add("d-none");
            const foundUser = buildUserFromProfile(authResult.username, authResult.role, profile);
            appState.currentUser = foundUser;
            saveSessionToken(ApiService.token);
            updateSessionUI();
            applyLeastPrivilege();
            closeModal("modalLogin", true);
            if (previousToken && previousToken !== ApiService.token) {
                fetch(`${API_BASE_URL}/auth/logout`, {
                    method: "POST",
                    cache: "no-store",
                    headers: { Authorization: `Bearer ${previousToken}` }
                }).catch(() => {});
            }
            showToast(`Sesión iniciada como: ${foundUser.nombres} ${foundUser.apellidos} (${foundUser.rolTitulo})`, "success");
            renderAllViews();
        } catch (err) {
            ApiService.token = previousToken;
            saveSessionToken(previousToken);
            appState.data = previousData;
            alertBox.className = "alert-box alert-error";
            alertBox.textContent = err.message || "Error al autenticar credenciales.";
            alertBox.classList.remove("d-none");
        } finally {
            byId("btnSubmitLogin").disabled = false;
        }
        DeviceQR.resume();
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
    byId("btnLogout").hidden = !ApiService.token;
    for (const [id, enabled] of [
        ["btnOpenCreateDevice",canRegister()], ["btnDashNewDevice",canRegister()], ["btnNewLot",canRegister()], ["btnNewMove",canMove()],
        ["btnSubmitEvaluation",role === "ROL_TECNICO" && byId("evalDeviceSelect").options.length > 1 && !byId("techEvaluationForm").inert], ["btnUploadEvidenceTrigger",canEdit()]
    ]) {
        byId(id).disabled = !enabled;
        byId(id).title = enabled ? "" : "Acción no disponible para este perfil";
    }
}

function resetSessionForms() {
    galleryRequest++;
    for (const records of drafts.values()) records.clear();
    const gallery = byId("evidenceGalleryList");
    for (const img of gallery.querySelectorAll('img[src^="blob:"]')) URL.revokeObjectURL(img.src);
    gallery.replaceChildren();
    byId("evidenceFileInput").value = "";
    delete byId("deviceEditModalForm").dataset.original;
    for (const form of document.forms) {
        form.reset();
        for (const field of form.elements) field.setCustomValidity?.("");
    }
    for (const el of document.querySelectorAll(".alert-box")) el.classList.add("d-none");
    for (const id of ["toastContainer","deviceSummaryBox","certificatePrintableContent","modalViewDeviceBody"]) byId(id).replaceChildren();
    for (const id of ["searchQrInput","filterSearch","filterState","filterCategory","filterCenter","filterBatch","deleteReason"]) byId(id).value="";
    byId("evalDeviceSelect").replaceChildren();
    byId("destDeviceSelect").replaceChildren();
    delete byId("techEvaluationForm").dataset.operation;
    byId("evalClassification").dispatchEvent(new Event("change"));
    resetRegistration();
}

function initUserProfile() {
    const profile = byId("userProfileForm");
    const password = byId("userPasswordForm");
    function bind(form, alertId, save) {
        form.addEventListener("submit",async event => {
            event.preventDefault();
            const alert = byId(alertId);
            const button = form.querySelector("[type=submit]");
            button.disabled = true;
            try {
                if (!ApiService.token) throw new Error("Inicia sesión para continuar.");
                alert.textContent = await save();
                alert.className = "alert-box alert-success";
            } catch (err) {
                alert.className = "alert-box alert-error";
                alert.textContent = err.message;
            } finally {
                button.disabled = false;
            }
        });
    }
    bind(profile,"profileSaveAlert",async () => {
        const record = await ApiService.account("me", {
            nombres: byId("userFirstName").value.trim(), apellidos: byId("userLastName").value.trim(),
            correo: byId("userEmail").value.trim(), telefono: byId("userPhone").value.trim(),
            direccion: byId("userAddress").value.trim()
        });
        Object.assign(appState.currentUser, record);
        updateSessionUI();
        renderUserProfile();
        return "Perfil guardado.";
    });
    bind(password,"passwordSaveAlert",async () => {
        const nueva = byId("pwdNew").value;
        if (nueva !== byId("pwdConfirm").value) throw new Error("Las contraseñas nuevas no coinciden.");
        await ApiService.account("password", {actual: byId("pwdCurrent").value, nueva});
        password.reset();
        clearSessionToken();
        ApiService.token = null;
        window.alert("Contraseña actualizada. Inicia sesión con tu nueva contraseña.");
        location.reload();
        return "Contraseña actualizada.";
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
            <td class="font-mono"><strong>${escapeHtml(d.codigo_qr)}</strong>${!d.tiene_foto ? '<br><button class="btn btn-outline btn-sm" onclick="trackFromAnywhere(this.closest(\'tr\').querySelector(\'strong\').textContent)">Foto pendiente</button>' : ""}</td>
            <td>${escapeHtml(d.modelo)}</td>
            <td>${escapeHtml(d.centro)}</td>
            <td>${parseFloat(d.peso_kg).toFixed(2)}</td>
            <td><span class="badge badge-gray">${escapeHtml(d.condicion)}</span></td>
            <td><span class="badge ${getStatusBadgeClass(d.estado_actual)}">${escapeHtml(d.estado_actual)}</span></td>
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
function refreshBatchFilter() {
    const field = byId("filterBatch");
    const old = field.value;
    field.replaceChildren(new Option("Todos los lotes",""));
    for (const batch of appState.data.batches) field.add(new Option(batch.code || "Sin código",batch.id));
    if (old) field.value = old;
}

let pendingPhotoQr = null;
function resetRegistration() {
    pendingPhotoQr = null;
    const form = byId("deviceCreateModalForm");
    form.reset();
    for (const field of form.querySelectorAll(":disabled")) field.disabled = false;
    byId("btnSubmitCreateDevice").textContent = "Guardar e ingresar al inventario";
    byId("createDeviceAlert").classList.add("d-none");
}

function alignCenter() {
    const batch = appState.data.batches.find(b=>b.id === Number(byId("createBatch").value));
    const center = appState.data.centers.find(c=>c.name === batch?.center);
    if (center) byId("createCenter").value = center.id;
    byId("createCenter").disabled = !!center;
}

async function openRegistration(lot="", qr="") {
    if (!canRegister()) return showToast("Se requiere un perfil de operación o administración.","warning");
    resetRegistration();
    const centers = appState.data.centers;
    if (!centers.length) return showToast("Primero registra un centro de acopio.","warning");
    byId("createCenter").replaceChildren(...centers.map(c => new Option(c.name, c.id)));
    byId("createBatch").replaceChildren(new Option("Sin lote asignado", ""),
        ...appState.data.batches.map(b => new Option(b.code || "Sin código", b.id)));
    byId("createBatch").value = lot;
    alignCenter();
    byId("createQr").value = qr;
    openModal("modalCreateDevice");
}

async function checkPhoto(file) {
    if (!file || !["image/jpeg","image/png","image/webp"].includes(file.type) || !file.size || file.size > 5242880)
        throw new Error("Selecciona una foto JPG, PNG o WebP de hasta 5 MiB.");
    const image = new Image();
    const url = URL.createObjectURL(file);
    try {
        image.src = url;
        await image.decode();
        if (image.naturalWidth * image.naturalHeight > 25000000) throw new Error();
    } catch {
        throw new Error("La foto no se pudo leer o supera los 25 megapíxeles. Selecciona otra.");
    } finally {
        URL.revokeObjectURL(url);
    }
}

function initDevicesCrud() {
    byId("createBatch").addEventListener("change",alignCenter);
    byId("filterBatch").addEventListener("change",renderDevicesTable);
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
        byId("filterBatch").value = "";
        renderDevicesTable();
    });

    document.getElementById("btnExportDevicesCsv").addEventListener("click", exportDevicesCsv);
    byId("btnOpenCreateDevice").onclick = () => openRegistration();

    const btnGenModal = document.getElementById("btnModalGenQr");
    const qrModalInput = document.getElementById("createQr");
    qrModalInput.onchange = () => { qrModalInput.value = qrModalInput.value.trim().toUpperCase(); };
    btnGenModal.addEventListener("click", () => {
        const rand = crypto.getRandomValues(new Uint32Array(1))[0].toString(16).toUpperCase().padStart(8, "0");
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
            alertBox.textContent = "Es obligatorio adjuntar una fotografía del equipo como evidencia.";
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
            codigo_qr: qr, categoria: category, modelo: model, peso_kg: weight,
            numero_serie: byId("createSerial").value.trim() || null,
            id_lote: Number(byId("createBatch").value) || null,
            id_condicion: byId("createCondition").selectedIndex + 1,
            id_centro_inicial: Number(byId("createCenter").value),
            specs: byId("createSpecs").value.trim() || null,
            observaciones: byId("createObs").value.trim() || null
        };

        if (submit.disabled) return;
        try {
            submit.disabled = true;
            await checkPhoto(photoFile);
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
            submit.disabled = false;
            closeModal("modalCreateDevice");
            createForm.reset();
            alertBox.classList.add("d-none");
            renderAllViews();
            openViewModal(qr);
        } catch (err) {
            alertBox.className = "alert-box alert-error";
            if (pendingPhotoQr) await ApiService.refresh().then(renderAllViews).catch(()=>{});
            const message = err instanceof TypeError ? "No se pudo conectar con el servidor." : err.message;
            alertBox.textContent = pendingPhotoQr ? `Equipo ${qr} guardado. ${message} Reintenta la carga.` : message;
            if (pendingPhotoQr) submit.textContent = "Reintentar fotografía";
            alertBox.classList.remove("d-none");
            alertBox.scrollIntoView({block:"nearest"});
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
            revision: Number(editForm.dataset.revision),
            numero_serie: document.getElementById("editSerial").value.trim(),
            peso_kg: weight,
            id_condicion: document.getElementById("editCondition").selectedIndex + 1,
            specs: document.getElementById("editSpecs").value.trim(),
            observaciones: document.getElementById("editObs").value.trim()
        };

        const original = JSON.parse(editForm.dataset.original);
        for (const key of Object.keys(original)) if (updatedData[key] === original[key]) delete updatedData[key];
        if (Object.keys(updatedData).length === 1) return showToast("No hay cambios que guardar.");
        if (!await ApiService.mutate("/" + encodeURIComponent(qr), "PATCH", updatedData)) {
            await ApiService.refresh().then(renderAllViews).catch(()=>{});
            return;
        }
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
        opt.textContent = `${b.code} (${b.generator})`;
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
        if (byId("filterBatch").value && d.id_lote !== Number(byId("filterBatch").value)) return false;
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
            <td class="font-mono"><strong>${escapeHtml(d.codigo_qr)}</strong>${!d.tiene_foto ? '<br><button class="btn btn-outline btn-sm" onclick="trackFromAnywhere(this.closest(\'tr\').querySelector(\'strong\').textContent)">Foto pendiente</button>' : ""}</td>
            <td class="font-mono text-muted">${escapeHtml(d.numero_serie || '—')}</td>
            <td>
                <div><strong>${escapeHtml(d.modelo)}</strong></div>
                <small class="text-muted">${escapeHtml(d.categoria)}</small>
            </td>
            <td>${escapeHtml(d.centro)}</td>
            <td class="font-mono">${parseFloat(d.peso_kg).toFixed(2)}</td>
            <td><span class="badge badge-gray">${escapeHtml(d.condicion)}</span></td>
            <td><span class="badge ${getStatusBadgeClass(d.estado_actual)}">${escapeHtml(d.estado_actual)}</span></td>
            <td>
                <div class="action-btn-group">
                    <button class="btn btn-outline btn-sm" data-qr="${escapeHtml(d.codigo_qr)}" onclick="openViewModal(this.dataset.qr)">Detalle y QR</button>
                    <button class="btn btn-secondary btn-sm" data-qr="${escapeHtml(d.codigo_qr)}" onclick="openEditModal(this.dataset.qr)" ${!canEdit() || d.destino || d.en_transito ? 'disabled title="Edición no disponible para este rol o estado"' : ""}>Editar</button>
                    <button class="btn btn-danger btn-sm btn-delete-action" data-qr="${escapeHtml(d.codigo_qr)}" onclick="openDeleteModal(this.dataset.qr)" ${!isAdmin || d.destino || d.en_transito ? 'disabled title="Baja no disponible para este rol o estado"' : ''}>Baja</button>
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
                    <p><strong>Condición Física:</strong> ${escapeHtml(dev.condicion)}</p>
                    <p><strong>Clasificación Ambiental:</strong> ${escapeHtml(dev.clasificacion || 'Pendiente de Evaluación')}</p>
                    <p><strong>Detalle Hardware:</strong> ${escapeHtml(dev.specs || 'Estándar')}</p>
                    <p><strong>Observaciones:</strong> ${escapeHtml(dev.observaciones || 'Sin novedades')}</p>
                </div>
            </div>
            <section id="qrLabelPanel">
                <h4>Etiqueta QR del equipo</h4>
                <canvas id="deviceQrLabel" role="img"></canvas>
                <div class="qr-actions">
                    <button type="button" class="btn btn-primary btn-sm" id="downloadQr">Descargar PNG</button>
                    <button type="button" class="btn btn-outline btn-sm" id="printQr">Imprimir etiqueta</button>
                </div>
                <p class="qr-note" id="qrLabelNote"></p>
            </section>
        </div>
    `;

    DeviceQR.render(dev);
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
    byId("deviceEditModalForm").dataset.revision = dev.revision;
    document.getElementById("editSerial").value = dev.numero_serie || "";
    document.getElementById("editWeight").value = dev.peso_kg;
    document.getElementById("editCondition").value = dev.condicion;
    document.getElementById("editCenter").replaceChildren(new Option(dev.centro, dev.centro));
    document.getElementById("editCenter").disabled = true;
    document.getElementById("editSpecs").value = dev.specs || "";
    document.getElementById("editObs").value = dev.observaciones || "";

    byId("deviceEditModalForm").dataset.original = JSON.stringify({
        numero_serie: dev.numero_serie || "", peso_kg: dev.peso_kg, id_condicion: dev.id_condicion,
        specs: dev.specs || "", observaciones: dev.observaciones || ""
    });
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
        const row = [
            d.codigo_qr,
            d.numero_serie || "",
            d.categoria,
            d.modelo,
            d.lote,
            d.centro,
            d.peso_kg,
            d.condicion,
            d.estado_actual,
            d.clasificacion || ""
        ].map(escapeCsvCell).join(",");
        csv += row + "\n";
    });

    const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.setAttribute("href", url);
    link.setAttribute("download", `ecoraee_inventario_${new Date().toISOString().substring(0, 10)}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    setTimeout(() => URL.revokeObjectURL(url), 1000);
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
            generator: byId("batchGenerator").selectedOptions[0].textContent,
            center: document.getElementById("batchCenter").value,
            date: new Date().toISOString().substring(0, 10),
            declaredUnits: parseInt(document.getElementById("batchUnits").value),
            declaredKg: parseFloat(document.getElementById("batchWeight").value),
            status: "EN_RECEPCION",
            notes: byId("batchNotes").value.trim()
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
        const devs = appState.data.devices.filter(d => d.id_lote === b.id);
        const actualKg = devs.reduce((sum, d) => sum + (parseFloat(d.peso_kg) || 0), 0);
        const excess = [];
        if (devs.length > b.declaredUnits) excess.push((devs.length - b.declaredUnits) + " unidades");
        if (b.declaredKg != null && actualKg > b.declaredKg + 1e-6) {
            excess.push((actualKg - b.declaredKg).toFixed(2) + " kg");
        }
        const progressPct = Math.min(((devs.length / b.declaredUnits) * 100), 100).toFixed(0);

        const card = document.createElement("div");
        card.className = "batch-card";
        card.innerHTML = `
            <div class="batch-header">
                <span class="batch-code">${escapeHtml(b.code)}</span>
                <span class="badge ${b.status === 'PROCESADO' ? 'badge-green' : 'badge-amber'}">${escapeHtml(b.status)}</span>
            </div>
            <p><strong>Generador:</strong> ${escapeHtml(b.generator)}</p>
            <p class="text-muted font-12"><strong>Centro:</strong> ${escapeHtml(b.center)} | <strong>Fecha:</strong> ${escapeHtml(b.date)}</p>
            
            <div class="mt-3">
                <div class="flex-between font-12">
                    <span>Equipos ingresados: <strong>${devs.length}</strong> / ${Number(b.declaredUnits)}</span>
                    <span>${progressPct}%</span>
                </div>
                <div class="chart-bar-track mt-1">
                    <div class="chart-bar-fill" style="width: ${progressPct}%;"></div>
                </div>
            </div>

            <div class="flex-between font-12 mt-2 text-muted">
                <span>Peso declarado: <strong>${b.declaredKg == null ? "Sin declarar" : b.declaredKg.toFixed(1) + " kg"}</strong></span>
                <span>Peso medido: <strong>${actualKg.toFixed(2)} kg</strong></span>
            </div>

            ${excess.length ? `<p class="alert-box alert-error">Revisar lote. Exceso de ${escapeHtml(excess.join(" y "))}.</p>` : ""}
            <p class="mt-2 text-muted font-12"><em>${escapeHtml(b.notes || '')}</em></p>

            <div class="mt-3 flex-between">
                <button class="btn btn-outline btn-sm" data-batch="${Number(b.id)}" onclick="filterByBatch(this.dataset.batch)">Ver ${devs.length} Equipos</button>
                <button class="btn btn-secondary btn-sm" onclick="openRegistration(${Number(b.id)})" ${canRegister()?"":"disabled"}>Agregar Ítem</button>
            </div>
        `;
        container.appendChild(card);
    });
}

function filterByBatch(code) {
    navigateTo("devices");
    byId("btnResetFilters").click();
    byId("filterBatch").value = code;
    renderDevicesTable();
}

// ==============================================================================
// 12. VISTA 4: TALLER Y EVALUACIÓN TÉCNICA (RN-02 / RN-04)
// ==============================================================================
// Keep the selected QR and its draft together even when a refresh reorders options.
// Datos en memoria de esta sesión. Nunca trasladar un borrador a otro QR.
const drafts = new Map();

function bindDraft(form, select) {
    const fields = [...form.querySelectorAll("input,textarea,select")].filter(field => field !== select);
    const records = new Map();
    drafts.set(form, records);
    select.addEventListener("change", () => {
        const previous = select.dataset.qr;
        const qr = select.value;
        if (previous === qr) return;
        if (previous) {
            records.set(previous, {
                operation: form.dataset.operation,
                values: fields.map(field => field.type === "checkbox" ? field.checked : field.value)
            });
        }
        form.reset();
        select.value = qr;
        select.dataset.qr = qr;
        const draft = records.get(qr);
        delete form.dataset.operation;
        if (draft) {
            if (draft.operation) form.dataset.operation = draft.operation;
            fields.forEach((field, i) => {
                if (field.type === "checkbox") field.checked = draft.values[i];
                else field.value = draft.values[i];
            });
        }
        if (form.id === "techEvaluationForm") updateDonation();
    });
}

function showCandidates(select, devices, empty) {
    const previous = select.value;
    const form = select.form;
    const records = drafts.get(form);
    const valid = new Set(devices.map(d => d.codigo_qr));
    for (const qr of records?.keys() || []) if (!valid.has(qr)) records.delete(qr);
    select.replaceChildren(new Option(devices.length ? "Selecciona un dispositivo" : empty, ""),
        ...devices.map(d => new Option(
            `${d.codigo_qr} — ${d.modelo} · ${d.estado_actual} · ${d.centro}`, d.codigo_qr)));
    if (valid.has(previous)) {
        select.value = previous;
    } else if (previous) {
        form.reset();
        delete form.dataset.operation;
        if (form.id === "techEvaluationForm") updateDonation();
    }
    select.dataset.qr = select.value;
}

function updateDonation() {
    const valid = byId("evalClassification").value === "1" && byId("evalBootStatus").value === "OK";
    byId("evalApproveDonation").disabled = !valid;
    if (!valid) byId("evalApproveDonation").checked = false;
    byId("rn04ViolationWarning").classList.toggle("d-none",valid || !byId("evalBootStatus").value);
}

function initTechnicalEvaluation() {
    const form = byId("techEvaluationForm");
    const select = byId("evalDeviceSelect");
    const button = byId("btnSubmitEvaluation");
    bindDraft(form, select);
    for (const id of ["evalClassification","evalBootStatus"]) byId(id).onchange = updateDonation;
    form.oninput = () => { delete form.dataset.operation; };
    updateDonation();
    form.onsubmit = async event => {
        event.preventDefault();
        if (button.disabled || !allowed("ROL_TECNICO")) return;
        const qr = select.value;
        const pieza = byId("partName").value.trim() || null;
        const estado_pieza = byId("partCondition").value.trim() || null;
        if (!!pieza !== !!estado_pieza) return showToast("Completa la pieza y su condición.","error");
        form.dataset.operation ||= crypto.randomUUID();
        const data = {
            codigo_qr:qr, encendido:byId("evalBootStatus").value, operacion:form.dataset.operation,
            id_clasificacion:Number(byId("evalClassification").value),
            aprobado_reutilizacion:byId("evalApproveDonation").checked,
            diagnostico_funcional:byId("evalFuncDiag").value.trim(),
            diagnostico_estetico:byId("evalAesthDiag").value.trim(), pieza, estado_pieza
        };
        button.disabled = true;
        form.inert = true;
        try {
            if (!await ApiService.mutate("/evaluations","POST",data)) return;
            form.reset();
            select.value = "";
            delete form.dataset.operation;
            updateDonation();
            renderTechnicalView();
            drafts.get(form).delete(qr);
            showToast("Evaluación guardada para " + qr,"success");
        } finally {
            form.inert = false;
            button.disabled = !allowed("ROL_TECNICO") || select.options.length < 2;
        }
    };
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
    const pending = appState.data.devices.filter(d => !d.destino && !d.en_transito && d.estado_actual !== "TRAZABILIDAD_CERRADA");
    showCandidates(select,pending,"Sin equipos disponibles");
    submitBtn.disabled = !isTech || !pending.length || select.form.inert;

    const historyList = document.getElementById("evalHistoryList");
    historyList.innerHTML = "";
    const evaluated = appState.data.devices.filter(d => d.clasificacion);

    evaluated.forEach(d => {
        const item = document.createElement("div");
        item.className = "subcard mb-2";
        item.innerHTML = `
            <div class="flex-between">
                <span class="font-mono"><strong>${escapeHtml(d.codigo_qr)}</strong> (${escapeHtml(d.modelo)})</span>
                <span class="badge ${d.clasificacion === 'REUTILIZABLE' ? 'badge-green' : d.clasificacion === 'REPARABLE' ? 'badge-amber' : 'badge-red'}">${escapeHtml(d.clasificacion)}</span>
            </div>
            <p class="font-12 text-muted mt-1">Ubicación: ${escapeHtml(d.centro)} | Estado: ${escapeHtml(d.estado_actual)}</p>
            <p class="font-12 mt-1">${escapeHtml(d.evaluacion.diagnostico_funcional)}</p>
            ${d.evaluacion.pieza ? `<p>Pieza recuperada · ${escapeHtml(d.evaluacion.pieza)} (${escapeHtml(d.evaluacion.estado_pieza)})</p>` : ""}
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
                <input type="checkbox" value="${escapeHtml(d.codigo_qr)}" data-weight="${Number(d.peso_kg)}" id="chk_${escapeHtml(d.codigo_qr)}">
                <label for="chk_${escapeHtml(d.codigo_qr)}" class="font-mono">
                    <strong>${escapeHtml(d.codigo_qr)}</strong> — ${escapeHtml(d.modelo)} (${Number(d.peso_kg)} kg) [${escapeHtml(d.estado_actual)}]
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
            <td>${Number(m.devicesCount)} equipos</td>
            <td class="font-mono">${m.weightKg.toFixed(2)}</td>
            <td><span class="badge ${m.status === 'ENTREGADO' ? 'badge-green' : 'badge-amber'}">${escapeHtml(m.status)}</span></td>
            <td>
                ${m.status === 'EN_TRANSITO' && canMove() ? `
                    <button class="btn btn-primary btn-sm" onclick="confirmMovementDelivery(${Number(m.id)})">
                        Confirmar Entrega
                    </button>
                ` : `
                    <span class="text-muted font-12">Sin acciones</span>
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
        const query = input.value.trim();
        if (query.includes("://") || query.startsWith("#qr=")) {
            DeviceQR.openLink(query);
        } else {
            trackDevice(query.toUpperCase());
        }
    });

    input.addEventListener("keydown", event => {
        if (event.key === "Enter") btnSearch.click();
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

            const qr = appState.trackedQr;
            const token = ApiService.token;
            fileInput.value = "";
            if (!qr || !token) return;
            btnUpload.disabled = true;
            showToast(`Subiendo evidencia para ${qr}…`, "info");
            try {
                await checkPhoto(file);
                if (token !== ApiService.token || qr !== appState.trackedQr) return;
                await ApiService.uploadEvidence(qr, file);
                if (token !== ApiService.token) return;
                showToast(`Fotografía guardada para ${qr}.`, "success");
                if (qr === appState.trackedQr) await renderTraceEvidences(qr);
                await ApiService.refresh().then(renderAllViews).catch(() => {
                    showToast("Foto guardada. Vuelve a consultar el inventario.", "info");
                });
            } catch (err) {
                if (token === ApiService.token) showToast(`Error al subir evidencia: ${err.message}`, "error");
            } finally {
                btnUpload.disabled = !canEdit();
            }
        });
    }
}

let galleryRequest = 0;
async function renderTraceEvidences(qr) {
    const galleryEl = document.getElementById("evidenceGalleryList");
    if (!galleryEl) return;
    const request = ++galleryRequest;
    for (const img of galleryEl.querySelectorAll('img[src^="blob:"]')) URL.revokeObjectURL(img.src);
    galleryEl.textContent = "Consultando evidencias…";
    
    try {
        const evidences = await ApiService.getEvidences(qr);
        if (request !== galleryRequest || qr !== appState.trackedQr) return;
        galleryEl.innerHTML = "";
        if (!evidences || evidences.length === 0) {
            galleryEl.innerHTML = `
                <div style="grid-column: 1 / -1; padding: 12px; background: #f8fafc; border: 1px dashed #cbd5e1; border-radius: 6px; text-align: center; color: #64748b; font-size: 0.8rem;">
                    Sin fotografías adjuntas. Usa «Subir foto» si tu perfil permite agregar evidencias.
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
                const blob = await response.blob();
                if (request !== galleryRequest || qr !== appState.trackedQr) return;
                fileUrl = URL.createObjectURL(blob);
            }
            const rawName = ev.file_name || ev.filename || `EVID-${qr}.jpg`;
            const s3Badge = ev.is_local ? "Almacenamiento Local" : "Amazon S3 (bucket configurado)";

            const link = document.createElement("a");
            link.target = "_blank";
            link.rel = "noopener noreferrer";
            link.title = "Ver imagen en tamaño completo";
            if (fileUrl) link.href = fileUrl;

            const img = document.createElement("img");
            if (fileUrl) img.src = fileUrl;
            img.alt = `Evidencia ${rawName}`;
            link.appendChild(img);

            const info = document.createElement("div");
            info.className = "evidence-info";
            const nameEl = document.createElement("strong");
            nameEl.style.cssText = "display:block; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;";
            nameEl.textContent = rawName;

            const badgeWrap = document.createElement("div");
            badgeWrap.className = "mt-1";
            const badge = document.createElement("span");
            badge.className = `badge ${ev.is_local ? "badge-amber" : "badge-green"}`;
            badge.textContent = s3Badge;
            badgeWrap.appendChild(badge);

            const dateEl = document.createElement("div");
            dateEl.className = "text-muted font-12 mt-1";
            dateEl.textContent = String(ev.fecha || ev.ultima_modificacion || "").substring(0, 16);

            info.append(nameEl, badgeWrap, dateEl);
            card.append(link, info);
            galleryEl.appendChild(card);
        }
    } catch {
        if (request !== galleryRequest || qr !== appState.trackedQr) return;
        galleryEl.innerHTML = '<span class="text-muted font-12">No se pudieron recuperar las evidencias.</span>';
    }
}

function trackDevice(qr, exactQr = false) {
    const found = appState.data.devices.find(d => d.codigo_qr === qr)
        || (!exactQr && appState.data.devices.find(d => d.numero_serie && d.numero_serie.toUpperCase() === qr));
    const container = document.getElementById("traceabilityDetails");

    if (!found) {
        showToast(`No se encontró ningún activo con identificador "${qr}".`, "error");
        container.classList.add("d-none");
        appState.trackedQr = null;
        return;
    }

    if (appState.trackedQr !== found.codigo_qr) byId("stateObs").value = "";
    byId("transitionStateForm").hidden = found.estado_actual !== "REGISTRADO" || found.en_transito ||
        !allowed("ROL_ADMIN","ROL_LOGISTICA","ROL_TECNICO");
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
        <p><strong>Condición:</strong> ${escapeHtml(found.condicion)}</p>
        <p><strong>Clasificación Ambiental:</strong> ${escapeHtml(found.clasificacion || 'Pendiente')}</p>
        <p><strong>Especificaciones:</strong> ${escapeHtml(found.specs || 'N/A')}</p>
        <p><strong>Encendido:</strong> ${escapeHtml(found.evaluacion?.encendido || "Sin verificar")}</p>
        <p><strong>Pieza recuperada:</strong> ${found.evaluacion?.pieza
            ? escapeHtml(found.evaluacion.pieza + " · " + found.evaluacion.estado_pieza)
            : "Sin registro en el último dictamen"}</p>
    `;

    const labelButton = document.createElement("button");
    labelButton.className = "btn btn-outline btn-sm mt-2";
    labelButton.textContent = "Ver etiqueta QR";
    labelButton.onclick = () => openViewModal(found.codigo_qr);
    summary.append(labelButton);

    const timeline = document.getElementById("timelineContainer");
    timeline.innerHTML = "";

    found.historial.forEach(h => {
        const item = document.createElement("div");
        item.className = "timeline-item";

        const dot = document.createElement("div");
        dot.className = "timeline-dot";
        dot.textContent = String(h.sec);

        const content = document.createElement("div");
        content.className = "timeline-content";

        const header = document.createElement("div");
        header.className = "timeline-header";
        const title = document.createElement("span");
        title.className = "timeline-title";
        title.textContent = h.estado || "";
        const dateSpan = document.createElement("span");
        dateSpan.className = "timeline-date";
        dateSpan.textContent = h.fecha || "";
        header.append(title, dateSpan);

        const obsP = document.createElement("p");
        obsP.className = "text-secondary";
        obsP.textContent = h.obs || "";

        const userDiv = document.createElement("div");
        userDiv.className = "timeline-user";
        userDiv.append("Responsable: ");
        const userStrong = document.createElement("strong");
        userStrong.textContent = h.user || "";
        userDiv.appendChild(userStrong);

        content.append(header, obsP, userDiv);
        item.append(dot, content);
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

    const request = galleryRequest;
    const [dossier, serverlessReport] = await Promise.all([
        ApiService.getFullDossier(qr),
        ApiService.getServerlessComplianceReport(qr),
    ]);

    if (request !== galleryRequest || qr !== appState.trackedQr || (!dossier && !serverlessReport)) return;

    const box = document.createElement("div");
    box.id = "hybridCloudStatusBox";
    box.className = "subcard mt-3";
    const statusMap = dossier && dossier.service_status
        ? Object.entries(dossier.service_status).map(([svc, st]) => `${svc}: ${st}`).join(" | ")
        : "Modo local";
    const netText = dossier && dossier.red_logistica
        ? `Flujo base ${Number(dossier.red_logistica.flujo_maximo_base_kg).toFixed(2)} kg/sem · ${dossier.red_logistica.origen_datos || "origen pendiente"}`
        : "N/D";
    const slsText = serverlessReport
        ? `${serverlessReport.estado_cumplimiento || "ACTIVO"} (${Number(serverlessReport.total_eventos_auditados || 0)} eventos DynamoDB)`
        : "Endpoint Serverless no configurado";

    for (const [label, value] of [
        ["Integración Microservicios (Dossier): ", statusMap],
        ["Red Logística (network-service): ", netText],
        ["Auditoría Serverless (Lambda + DynamoDB): ", slsText],
    ]) {
        const p = document.createElement("p");
        p.className = "font-12";
        const strong = document.createElement("strong");
        strong.textContent = label;
        p.append(strong, value);
        box.appendChild(p);
    }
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
    bindDraft(byId("finalDestinationForm"),byId("destDeviceSelect"));
    const form = document.getElementById("finalDestinationForm");
    form.addEventListener("submit", async (e) => {
        e.preventDefault();

        if (!canClose()) {
            showToast("Acceso denegado: Solo Logística o Administradores pueden formalizar destinos finales.", "error");
            return;
        }

        const qr = document.getElementById("destDeviceSelect").value;
        const entity = document.getElementById("destEntity").value.trim();
        const certNum = document.getElementById("destCertNumber").value.trim();
        const date = document.getElementById("destDate").value;
        const obs = document.getElementById("destObservations").value.trim();

        if (form.inert || !confirm(`¿Cerrar definitivamente ${qr} para ${entity} con acta ${certNum}?`)) return;
        form.inert = true;
        try {
        if (!await ApiService.mutate("/final-destination", "POST", {
            codigo_qr: qr, id_tipo_destino: Number(document.getElementById("destTypeSelect").value),
            entidad_receptora: entity, certificado_numero: certNum, fecha_entrega: date, observaciones: obs
        })) return;
        showToast(`Destino final certificado y trazabilidad cerrada para ${qr} (RN-08).`, "success");
        form.reset();
        renderFinalDestinationView();
        drafts.get(form).delete(qr);
        } finally {
            form.inert = false;
        }
        renderDashboard();
    });
}

function renderFinalDestinationView() {
    const select = document.getElementById("destDeviceSelect");

    const ready = appState.data.devices.filter(d => 
        (d.estado_actual === "LISTO_DONACION" || d.estado_actual === "TRANSFERIDO_RECICLAJE") &&
        !d.destino && !d.en_transito
    );

    showCandidates(select,ready,"Sin equipos aptos para cierre");
    byId("btnSubmitFinalDest").disabled = !ready.length || !canClose();
    byId("btnSubmitFinalDest").title = canClose() ? "" : "Solo administración o logística";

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
            <p class="font-12 mt-1"><strong>Equipo:</strong> ${escapeHtml(d.modelo)} (${Number(d.peso_kg)} kg)</p>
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

function example(predicate, action = d=>trackFromAnywhere(d.codigo_qr)) {
    const device = appState.data.devices.find(predicate);
    if (device) action(device);
    else showToast("No hay un equipo con ese estado en la sesión actual.","warning");
}

function renderExamples() {
    const tags = document.querySelector(".quick-tags");
    tags.replaceChildren();
    for (const d of appState.data.devices.slice(0,4)) {
        const button = document.createElement("button");
        button.className = "tag-btn";
        button.textContent = d.codigo_qr + " · " + d.estado_actual;
        button.onclick = () => trackFromAnywhere(d.codigo_qr);
        tags.append(button);
    }
}

function initTestCases() {
    const grid = document.getElementById("testCasesGrid");
    if (!grid) return;
    grid.innerHTML = "";

    const testCases = [
        { id: "CP-01", name: "Permisos de evaluación", desc: "Comprueba si el perfil actual puede evaluar.", action: () => navigateTo("technical") },
        { id: "CP-02", name: "Código QR único", desc: "Prueba un código existente en el alta.", action: () => example(d=>true, d=>openRegistration("",d.codigo_qr)) },
        { id: "CP-03", name: "Transición de estado", desc: "Consulta un equipo registrado.", action: () => example(d=>d.estado_actual==="REGISTRADO") },
        { id: "CP-04", name: "Baja justificada", desc: "Abre la baja de un equipo disponible con perfil administrador.", action: () => allowed("ROL_ADMIN") ? example(d=>!d.destino&&!d.en_transito,d=>openDeleteModal(d.codigo_qr)) : showToast("Se requiere administración.","warning") },
        { id: "CP-07", name: "Flujo Máximo (Edmonds-Karp)", desc: "Comprueba el cálculo de 3,100 kg/semana en la red de ejemplo original.", action: () => { navigateTo("network"); } },
        { id: "CP-08", name: "Corte Mínimo y Cuellos de Botella", desc: "Alterna al Escenario 2 y comprueba la caída a 2,000 kg/semana en la red de ejemplo original.", action: () => { navigateTo("network"); document.querySelector('[data-scenario="CONTINGENCIA"]').click(); } },
        { id: "CP-09", name: "Integración Matemática con API", desc: "Conexión en vivo con el endpoint /network/optimize-flow.", action: () => { navigateTo("network"); showToast("CP-09: Verificando datos con el motor de optimización.", "info"); } },
        { id: "CP-14", name: "Trazabilidad Extremo a Extremo", desc: "Línea de vida completa desde REGISTRADO hasta TRAZABILIDAD_CERRADA.", action: () => example(d=>d.destino) },
        { id: "CP-15", name: "Usabilidad e Inclusión Digital", desc: "Verificación de alto contraste, tipografía adaptada e iconografía universal.", action: () => { document.body.classList.toggle("high-contrast"); } }
    ];

    testCases.forEach(tc => {
        const card = document.createElement("div");
        card.className = "test-case-card";
        card.tabIndex = 0;
        card.setAttribute("role", "button");
        card.innerHTML = `
            <div class="test-case-id">${tc.id}</div>
            <div class="test-case-name">${tc.name}</div>
            <div class="test-case-desc">${tc.desc}</div>
        `;
        card.onclick = tc.action;
        bindKeyboardButton(card, tc.action);
        grid.appendChild(card);
    });
}

// ==============================================================================
// 18. UTILIDADES GENERALES (MODALES, TOASTS Y RENDER GENERAL)
// ==============================================================================
const dialogOpener = new WeakMap();
const focusable = modal => [...modal.querySelectorAll("button,input,select,textarea,a[href]")]
    .filter(el => !el.disabled && el.offsetWidth && el.tabIndex >= 0);

window.openModal = function(id) {
    const modal = byId(id);
    if (!modal) return;
    dialogOpener.set(modal, document.activeElement);
    modal.classList.remove("d-none");
    modal.setAttribute("role","dialog");
    modal.setAttribute("aria-modal","true");
    modal.querySelector(".modal-close")?.setAttribute("aria-label","Cerrar");
    const elements = focusable(modal);
    (elements.find(el=>el.matches("input,select,textarea")) || elements[0])?.focus();
};

window.closeModal = function(id, signedIn = false) {
    const modal = byId(id);
    if (!modal || (id === "modalCreateDevice" && byId("btnSubmitCreateDevice").disabled)) return;
    if (id === "modalCreateDevice") resetRegistration();
    if (id === "modalQrScanner") DeviceQR.stop();
    if (id === "modalLogin") {
        byId("loginModalForm").reset();
        if (!signedIn) DeviceQR.cancel();
    }
    modal.classList.add("d-none");
    dialogOpener.get(modal)?.focus();
};

document.addEventListener("keydown", event => {
    const modal = document.querySelector(".modal-backdrop:not(.d-none)");
    if (!modal) return;
    if (event.key === "Escape") closeModal(modal.id);
    if (event.key !== "Tab") return;
    const els = focusable(modal);
    if (!els.length) return;
    const edge = event.shiftKey ? els[0] : els.at(-1);
    if (document.activeElement === edge || !modal.contains(document.activeElement)) {
        event.preventDefault();
        (event.shiftKey ? els.at(-1) : els[0]).focus();
    }
});

document.addEventListener("input", event => {
    const field = event.target;
    if (field.matches("textarea[required],input[type=text][required]")) {
        field.setCustomValidity(field.value && !field.value.trim() ? "Escribe algo más que espacios." : "");
    }
});
document.addEventListener("reset", event => {
    for (const field of event.target.elements) field.setCustomValidity?.("");
});

function renderAllViews() {
    renderDashboard();
    renderDevicesTable();
    renderBatches();
    renderTechnicalView();
    renderMovements();
    renderFinalDestinationView();
    renderUserProfile();
    applyLeastPrivilege();
    renderExamples();
}

function showToast(msg, type = "info") {
    const container = document.getElementById("toastContainer");
    if (!container) return;

    const tags = { info: "INFO", success: "EXITO", error: "ERROR", warning: "AVISO" };
    const safeType = Object.prototype.hasOwnProperty.call(tags, type) ? type : "info";
    const toast = document.createElement("div");
    toast.className = "toast";

    const badge = document.createElement("span");
    badge.className = `toast-badge ${safeType}`;
    badge.textContent = `[${tags[safeType]}]`;

    const textSpan = document.createElement("span");
    textSpan.textContent = String(msg ?? "");

    toast.append(badge, " ", textSpan);
    container.replaceChildren(toast);

    setTimeout(() => {
        toast.style.opacity = "0";
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}
