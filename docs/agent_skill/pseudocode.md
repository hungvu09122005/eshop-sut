# Pseudocode — Agent Skill `api-test-generator`

Tài liệu này trình bày mã giả thuật toán cho toàn bộ pipeline 10 bước trong `skills/api-test-generator/scripts/generate_test_cases.py` và `validate_test_cases.py`.

---

## 1. Main Orchestrator

```text
ALGORITHM RunApiTestGenerator(specPath, targetFeature, outputDir, minCasesThreshold)
INPUT:
    specPath          : Path to API Specification (.yaml | .json | .md)
    targetFeature     : Optional feature code/name filter
    outputDir         : Destination directory for artifacts
    minCasesThreshold : Recommended minimum number of generated test cases
OUTPUT:
    ExitCode (0 = PASSED, 1 = FAILED) + (.xlsx, .json, .md, validation_report.json)

BEGIN
    IF NOT FileExists(specPath) THEN
        PRINT_ERR("Specification file not found: " + specPath)
        RETURN 1
    END IF

    // Step 1: Read & normalize API Specification
    spec <- LoadAndNormalizeSpec(specPath)
    secReqs <- Set(spec.security_requirements OR DEFAULT_SEC_01_TO_07)

    IF targetFeature IS NOT EMPTY THEN
        selectedFeatures <- FilterFeatures(spec.features, targetFeature)
        IF selectedFeatures IS EMPTY THEN
            PRINT_ERR("Feature not found in spec")
            RETURN 1
        END IF
        featureLabel <- Upper(selectedFeatures[0].code)
    ELSE
        selectedFeatures <- spec.features
        featureLabel <- "ALL"
    END IF

    allCases <- EmptyList()
    FOR EACH feature IN selectedFeatures DO
        cases <- GenerateForFeature(feature, secReqs)
        AppendAll(allCases, cases)
    END FOR

    // Step 10 (initial export prior to validation gate)
    xlsxPath <- JoinPath(outputDir, featureLabel + "_generated_by_skill.xlsx")
    jsonPath <- JoinPath(outputDir, featureLabel + "_generated_by_skill.json")
    mdPath   <- JoinPath(outputDir, featureLabel + "_generated_by_skill.md")
    valPath  <- JoinPath(outputDir, featureLabel + "_validation_report.json")

    ExportExcel(xlsxPath, featureLabel, allCases, spec.api_name)
    ExportJson(jsonPath, spec.api_name, featureLabel, allCases)

    // Step 9: Automated Validation Gate
    validationResult <- ValidateTestSuite(xlsxPath, minCasesThreshold)
    WriteJson(valPath, validationResult)
    ExportMarkdown(mdPath, spec.api_name, featureLabel, allCases, validationResult)

    IF validationResult.status == "PASSED" THEN
        RETURN 0
    ELSE
        RETURN 1
    END IF
END
```

---

## 2. Step 1–3: Spec Ingestion, Endpoint & Parameter Extraction

```text
FUNCTION LoadAndNormalizeSpec(specPath)
BEGIN
    rawText <- ReadFile(specPath)
    ext <- LowerCase(Extension(specPath))

    IF ext == ".json" THEN
        data <- ParseJSON(rawText)
    ELSE IF ext IN {".yaml", ".yml"} THEN
        data <- ParseYAML(rawText)
    ELSE IF ext == ".md" THEN
        data <- ParseMarkdownApiSpec(rawText)
    ELSE
        THROW UnsupportedFormatError(ext)
    END IF

    IF "features" NOT IN data AND "endpoints" IN data THEN
        WrapSingleFeatureStructure(data)
    END IF
    RETURN data
END

FUNCTION ExtractEndpointContext(endpoint)
BEGIN
    ctx.method <- UpperCase(endpoint.method)
    ctx.path <- endpoint.path
    ctx.endpointLabel <- ctx.method + " " + ctx.path
    ctx.auth <- endpoint.auth OR "none"
    ctx.roles <- endpoint.roles OR ["public"]
    ctx.idorSensitive <- Boolean(endpoint.idor_sensitive)
    ctx.successStatus <- endpoint.success_status OR (201 IF ctx.method == "POST" ELSE 200)

    params <- DeepCopy(endpoint.parameters OR [])
    // Auto-extract inline path tokens (:id or {id}) if omitted from parameters list
    FOR EACH token IN RegexFindAll(ctx.path, ":(name)|{(name)}") DO
        IF token NOT IN {p.name | p IN params WHERE p.location == "path"} THEN
            Append(params, {name: token, location: "path", type: "integer", required: true, min: 1})
        END IF
    END FOR

    ctx.pathParams   <- [p IN params WHERE p.location == "path"]
    ctx.queryParams  <- [p IN params WHERE p.location == "query"]
    ctx.headerParams <- [p IN params WHERE p.location == "header"]
    ctx.bodyFields   <- DeepCopy(endpoint.body_schema OR [])
    RETURN ctx
END
```

---

## 3. Step 4–8: Test Case Generation per Technique & Security Rule

```text
FUNCTION GenerateForFeature(feature, secReqs)
BEGIN
    fcode <- UpperCase(feature.code)
    contexts <- [ExtractEndpointContext(ep) FOR ep IN feature.endpoints]
    rawCases <- EmptyList()

    FOR EACH ctx IN contexts DO
        // Positive Happy Path + Response Schema Validation + Enum partitions + Empty GET list
        AppendAll(rawCases, GeneratePositiveAndSchemaCases(fcode, ctx))

        // Step 4 & 5: Equivalence Partitioning + Boundary Value Analysis
        AppendAll(rawCases, GenerateEpAndBvaCases(fcode, ctx))

        // Negative (Missing Required Fields, Malformed JSON, 404 Not Found)
        AppendAll(rawCases, GenerateNegativeAndErrorCases(fcode, ctx))

        // Step 7: Security Risks (SEC-01 .. SEC-07)
        AppendAll(rawCases, GenerateSecurityCases(fcode, ctx, secReqs))
    END FOR

    // Business Rules (Decision Table) + Duplicate Conflict
    AppendAll(rawCases, GenerateBusinessRuleCases(fcode, feature, contexts))

    // Step 6: State Transition Analysis (Explicit State Machine + Repeat Delete)
    AppendAll(rawCases, GenerateStateTransitionCases(fcode, feature, contexts))

    // Deduplicate on (Endpoint, Lower(Scenario)) and assign sequential TC_ID
    uniqueCases <- DeduplicateByEndpointAndScenario(rawCases)
    FOR idx FROM 1 TO Length(uniqueCases) DO
        uniqueCases[idx - 1].TC_ID <- Format("{0}-TC-{1:03d}", fcode, idx)
    END FOR

    RETURN uniqueCases
END

FUNCTION GenerateEpAndBvaCases(fcode, ctx)
BEGIN
    cases <- EmptyList()
    baseBody <- BuildBaselineValidBody(ctx.bodyFields)

    FOR EACH p IN ctx.pathParams DO
        IF p.type IN {"integer", "number"} THEN
            EmitCase(cases, BVA invalid lower bound (p.min - 1) -> expected 400/404)
            EmitCase(cases, EP invalid type string "abc" -> expected 400/404)
        END IF
    END FOR

    FOR EACH field IN ctx.bodyFields DO
        IF field.type IN {"integer", "number"} THEN
            step <- (1 IF field.type == "integer" ELSE 0.01)
            IF "min" IN field THEN
                EmitCase(cases, field = field.min - step -> 400 [Invalid Lower])
                EmitCase(cases, field = field.min        -> successStatus [Valid Lower])
                IF "max" NOT IN field OR field.min + step <= field.max THEN
                    EmitCase(cases, field = field.min + step -> successStatus [Valid Inside])
                END IF
            END IF
            IF "max" IN field THEN
                EmitCase(cases, field = field.max - step -> successStatus [Valid Inside])
                EmitCase(cases, field = field.max        -> successStatus [Valid Upper])
                EmitCase(cases, field = field.max + step -> 400 [Invalid Upper])
            END IF
            EmitCase(cases, field = "invalid_number" -> 400 [EP Wrong Type])
        ELSE IF field.type == "string" THEN
            IF "minLength" IN field AND field.minLength > 0 THEN
                EmitCase(cases, len = minLength - 1 -> 400)
            END IF
            IF "maxLength" IN field THEN
                EmitCase(cases, len = maxLength + 1 -> 400)
            END IF
            IF field.enum EXISTS THEN
                EmitCase(cases, field = "INVALID_ENUM_OPTION" -> 400)
            END IF
            IF field.format == "date" THEN
                EmitCase(cases, field = "invalid-date-format" -> 400)
            END IF
            IF field.required THEN
                EmitCase(cases, field = "" -> 400 [Empty Required String])
            END IF
        END IF
    END FOR
    RETURN cases
END

FUNCTION GenerateSecurityCases(fcode, ctx, secReqs)
BEGIN
    cases <- EmptyList()
    IF "SEC-01" IN secReqs AND ctx.auth != "none" THEN
        EmitCase(cases, Missing Authorization header -> 401)
        EmitCase(cases, Forged/invalid Bearer JWT -> 401)
    END IF
    IF "SEC-02" IN secReqs AND ctx.roles == ["admin"] THEN
        EmitCase(cases, Regular user token calls Admin endpoint -> 403)
    END IF
    IF "SEC-03" IN secReqs AND ctx.idorSensitive THEN
        EmitCase(cases, User A accesses User B resource (IDOR/BOLA) -> 403/404)
    END IF
    IF "SEC-04" IN secReqs THEN
        EmitCase(cases, SQLi payload "' OR 1=1--" on path/query/body -> 400/404, no 500)
        IF ctx.method IN {"POST", "PUT", "PATCH"} AND HasStringBodyField(ctx) THEN
            EmitCase(cases, XSS payload "<script>alert('XSS')</script>" -> 400/201 sanitized)
        END IF
    END IF
    IF "SEC-05" IN secReqs AND ctx.method IN {"POST", "PUT", "PATCH"} AND ctx.bodyFields NOT EMPTY THEN
        EmitCase(cases, Mass Assignment extra fields {role: "admin", is_admin: true} -> 400/200 ignored)
    END IF
    IF "SEC-06" IN secReqs AND HasFinancialOrQuotaFieldWithoutMin(ctx.bodyFields) THEN
        EmitCase(cases, Negative business numeric value (-100) -> 400)
    END IF
    IF "SEC-07" IN secReqs THEN
        EmitCase(cases, Unsupported HTTP method -> 404/405)
    END IF
    RETURN cases
END
```

---

## 4. Step 9: Validation Gate Algorithm (`validate_test_cases.py`)

```text
FUNCTION ValidateTestSuite(inputPath, minCasesThreshold)
BEGIN
    (headers, rows) <- LoadTestCases(inputPath)   // Supports .xlsx and .json
    errors <- EmptyList()
    warnings <- EmptyList()

    CheckAll11RequiredColumnsPresent(headers, errors)
    IF Length(rows) == 0 THEN AddError("Empty suite")
    IF Length(rows) < minCasesThreshold THEN AddWarning("Below threshold")

    FOR EACH row IN rows DO
        AssertNonEmptyRequiredCells(row, errors)
        AssertMatchesRegexAndUnique(row.TC_ID, "^[A-Z0-9_-]+-TC-\\d{3,}$", seenIDs, errors)
        AssertValidEndpointPattern(row.Endpoint, errors)
        codes <- ParseAndValidateHttpStatusRange100To599(row.ExpectedStatus, errors)
        AssertPriorityInEnum(row.Priority, {"Critical", "High", "Medium", "Low"}, errors)
        RecordCoverageFlags(codes, row.Technique, warnings)
        AssertNoDuplicateEndpointScenario(row.Endpoint, row.Scenario, seenScenarios, errors)
    END FOR

    AssertSuiteHasPositive2xx(errors)
    AssertSuiteHasNegative4xx(errors)
    AssertSuiteHasSchemaValidation(errors)
    WarnIfMissingSecurityTesting(warnings)

    RETURN {
        status: ("PASSED" IF Length(errors) == 0 ELSE "FAILED"),
        errors: errors,
        warnings: warnings,
        summary: AggregateCounts(...)
    }
END
```
