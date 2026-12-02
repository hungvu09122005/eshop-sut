/**
 * Reusable Pre-request Script for EShop-HW06 Postman Collection
 * Ensures mandatory X-Student-Id header is attached to every request
 * and prints console evidence for screenshot verification.
 */
(function ensureStudentHeader() {
    const studentId =
        pm.environment.get("studentId") ||
        pm.collectionVariables.get("studentId") ||
        pm.variables.get("studentId") ||
        "";

    pm.request.headers.upsert({
        key: "X-Student-Id",
        value: String(studentId)
    });

    const hasHeader = pm.request.headers.has("X-Student-Id");
    const headerValue = pm.request.headers.get("X-Student-Id");

    console.log("=== [EShop-HW06 Pre-request] ===");
    console.log("Request:", pm.info.requestName);
    console.log("Target:", pm.request.method, pm.request.url.toString());
    console.log("X-Student-Id attached:", hasHeader, "| Value:", headerValue || "(empty - set studentId env var)");
})();
