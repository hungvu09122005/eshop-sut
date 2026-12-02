/**
 * Reusable Post-response Assertion Helpers for EShop-HW06 Postman Collection
 * Embedded at collection level and extended per-request for TC_ID-mapped checks.
 */
(function runCommonAssertions() {
    const hasStudentHeader = pm.request.headers.has("X-Student-Id");
    const studentHeaderVal = pm.request.headers.get("X-Student-Id");

    console.log("=== [EShop-HW06 Post-response] ===");
    console.log("Request:", pm.info.requestName);
    console.log("Status:", pm.response.code, pm.response.status, "| Time(ms):", pm.response.responseTime);
    console.log("Content-Type:", pm.response.headers.get("Content-Type"));
    console.log("Verified X-Student-Id sent:", hasStudentHeader, "| Value:", studentHeaderVal);

    pm.test("[GLOBAL] Mandatory X-Student-Id header is attached", function () {
        pm.expect(hasStudentHeader).to.be.true;
    });

    pm.test("[GLOBAL] Response time is below 2000ms", function () {
        pm.expect(pm.response.responseTime).to.be.below(2000);
    });
})();
