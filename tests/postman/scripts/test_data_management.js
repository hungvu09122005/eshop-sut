/**
 * Reusable Test Data Management Helpers (Setup & Cleanup)
 * Tracks only resources created during the current test execution
 * so cleanup never removes seeded data or other users' records.
 */
function trackCreatedResource(collectionVarKey, resourceId) {
    if (!resourceId) return;
    let list = [];
    try {
        list = JSON.parse(pm.collectionVariables.get(collectionVarKey) || "[]");
    } catch (e) {
        list = [];
    }
    if (!list.includes(resourceId)) {
        list.push(resourceId);
    }
    pm.collectionVariables.set(collectionVarKey, JSON.stringify(list));
}

function popTrackedResource(collectionVarKey) {
    let list = [];
    try {
        list = JSON.parse(pm.collectionVariables.get(collectionVarKey) || "[]");
    } catch (e) {
        list = [];
    }
    const nextId = list.shift();
    pm.collectionVariables.set(collectionVarKey, JSON.stringify(list));
    return nextId || "";
}
