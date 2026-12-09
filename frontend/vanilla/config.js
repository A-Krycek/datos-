// Configuracion por entorno. No incluir IPs, credenciales ni nombres de buckets
// sensibles en app.js; el despliegue puede reemplazar estos valores.
window.ECORAEE_CONFIG = Object.freeze({
    apiBaseUrl: "",
    serverlessBaseUrl: "",
    bucketName: "",
    architectureMode: "hybrid-microservices-serverless",
});
