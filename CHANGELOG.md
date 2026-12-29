# Changelog

All notable changes to the **VersionRAG** enterprise platform are documented in this file.
The project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [1.5.4] - 2026-12-29

### Added
- **Centralized App Version & Config Utilities (`Settings.APP_VERSION`, `max_upload_size_bytes`, `is_extension_allowed`)**: Unified FastAPI/health metadata versioning alongside upload byte-size and extension helpers.
- **Request Correlation Tracing (`X-Request-ID`)**: ASGI middleware now propagates incoming `X-Request-ID` headers or assigns a 12-character hex correlation ID on every response.
- **Service Layer Deduplication**: Extracted `WorkspaceService._ensure_multiple_owners` for role/removal guards and unified `AuthService.register` user record persistence.
- **Interactive Component & View Accessibility**: Added keyboard activation (`Enter`/`Space`) to `Card3D`, inline benchmark error banners in `EvaluationView`, member count badges and ARIA landmarks in `SettingsView`, and accessible labels across `Sidebar` and `DashboardView`.

---

## [1.5.3] - 2026-12-07

### Added
- **Privacy-Safe Email Logging & Synthetic Detection (`EmailService.mask_email`, `is_synthetic_address`)**: Masks local-part email characters in SMTP dev/test logs and cleanly exposes synthetic domain classification.
- **Shared Auth Password Policy Validator (`validate_password_policy`)**: Eliminates duplicated uppercase and digit rules across `UserCreate` and `PasswordResetConfirm`.
- **Job & Benchmark Telemetry Properties**: Added `ProcessingJobRead.is_terminal` / `progress_percentage`, `EvaluationRunRead.precision_recall_f1` / `scenario_pass_rate`, and `WorkspaceRead.is_owner` / `can_manage`.
- **Unified Project Metrics Hydration (`ProjectService._build_project_read`)**: Deduplicated document, version, and diff metric aggregation across single and list queries.
- **UI View Filters & Accessibility**: Added risk-level toggle filtering in `TimelineView`, inline error alerts in `SymbolHistoryView`, ARIA tablist semantics in `MigrationGuideView`, and one-click document copying in `VersionDetailView`.
- **Benchmark Documentation Sync**: Updated verified automated suite count (`74/74` passing unit & integration tests).

---

## [1.5.2] - 2026-12-03

### Added
- **Retrieval Scope Validation (`QueryRequest.validate_scope`)**: Enforces valid retrieval scopes (`current`, `specific`, `compare`, `all`, `temporal`) with automatic case normalization.
- **Runtime BYOK Key Clearing (`LLMProviderService.clear_provider_key`)**: Clears provider keys cleanly and falls back safely to the deterministic offline synthesis engine.
- **Compatibility Score Engine (`CodeScannerService.compute_compatibility_score`)**: Extracted deterministic 0–100% compatibility scoring and risk grade classifier (`CRITICAL`, `HIGH`, `MODERATE`, `SAFE`).
- **Breaking Change Flag Property (`VersionComparisonResponse.has_breaking_changes`)**: Schema convenience property checking both summary tallies and line change flags.
- **Badge & Modal Accessibility**: Added ARIA dialog roles, Escape-to-close handlers (guarded during active uploads/submissions), and accessible status labels to `ChangeBadge`, `UploadModal`, and `CustomScenarioModal`.

---

## [1.5.1] - 2026-12-02

### Added
- **JWT Remaining Lifetime Inspector (`get_token_remaining_seconds`)**: Computes remaining validity seconds with safe zero clamping for expired, invalid, or mismatched tokens.
- **Rate Limiter Remaining Quota Inspector (`RateLimiter.get_remaining_attempts`)**: Exposes remaining sliding-window attempts via a shared Redis/memory count helper.
- **Embedding Cache Telemetry & Eviction (`EmbeddingService.get_cache_stats`, `clear_cache`)**: Reports active LRU cache entries, dimension, and provider tier with manual cache reset support.
- **AST Symbol Normalization (`normalize_symbol_name`)**: Strips markdown backticks and empty trailing parentheses for uniform AST node matching.
- **Accessible Modal & Inspector Controls**: Added ARIA dialog roles, Escape-to-close handling, and accessible labels across `ConfidenceBadge`, `EvidenceDrawer`, and `CommandMenu`.
- **Benchmark Documentation Sync**: Updated test suite count (`64/64` unit and integration tests passing) in benchmark documentation.

---

## [1.5.0] - 2026-11-18

### Added
- **URL-Safe Project Slugifier (`slugify_project_name`)**: Safe slug generation utility removing special characters, collapsing whitespace, and ensuring valid URL parameters.
- **Storage Upload Path Sanitizer (`StorageService.sanitize_storage_filename`)**: Directory traversal defense and unsafe character cleansing on uploaded document files.
- **Dynamic Chunk Overlap Calculator (`ChunkingService.calculate_chunk_overlap`)**: Context window overlap optimizer bounded between 0 and 50% chunk size.
- **Document Manager Search Filter & Clear Control**: Live client-side document family search filtering with quick clear action button.
- **Diff Studio Accessibility & Navigation Attributes**: Added semantic ARIA labels for comparison dropdowns, mode switchers, and clipboard patch copy triggers.
- **Health Version Uptime Instrumentation**: Exposes continuous process uptime seconds in `/api/v1/health/version` without database overhead.

---

## [1.4.0] - 2026-11-08

### Added
- **Platform Version & Runtime Metadata Probe (`/api/v1/health/version`)**: Real-time probe exposing platform version (`1.4.0`), service descriptor, environment tier, and active database dialect without database roundtrip overhead.
- **Query Markdown & Lexical Normalizer (`RAGService.normalize_query_text`)**: Automated backtick, emphasis, and markdown symbol stripping to optimize dense and lexical hybrid search matching.
- **Parser Document Text Sanitizer (`ParserService.sanitize_extracted_text`)**: CRLF to LF normalization, null-byte eradication, and multiple consecutive blank-line collapsing across Markdown, PDF, and text extractors.
- **Multi-Dimensional Diff Metrics (`DiffService.summarize_change_counts`)**: Granular change metrics aggregator computing breaking, silent, added, deprecated, removed, and modified counts.
- **Reciprocal Rank Fusion Mathematical Engine (`compute_rrf_score`)**: Isolated standalone RRF utility calculating raw and bounded [0.0, 1.0] normalized scores with configurable rank weights.
- **Precision-Recall F1 Benchmark Utilities (`EvaluationService.calculate_f1_score`, `calculate_macro_f1`)**: Harmonic and macro-averaged F1 evaluation calculations with safe division guards.
- **Query Studio Character Counter & A11y Attributes**: Live input character counter indicator, accessible ARIA labels on search textarea, and one-click citation snippet clipboard copying.
- **Navbar Controls Accessibility**: Accessible `aria-label` and `title` attributes across Workspace, Project, Notifications, and Profile navigation menus.

---

## [1.3.0] - 2026-11-06

### Added
- **Ultra-Lightweight Liveness Probe (`/api/v1/health/ping`)**: High-performance HTTP 200 liveness check endpoint for Docker / Kubernetes container probes with zero database overhead.
- **Query String Sanitization**: Whitespace trimming, line normalization, and empty question rejection on `QueryRequest` schema.
- **Docker Healthcheck Coordination**: Added native Python healthcheck command and healthy container startup dependency in `docker-compose.yml`.
- **Query Studio Session Reset**: Added quick reset control (`RotateCcw`) to clear conversation history in AI Query Studio.
- **Tenant Boundary Security Policy**: Added live policy indicator and tenant partition verification badges to Workspace Settings view.

### Enhanced
- **Document Chunk Ingestion**: Hardened `ChunkingService` against null-byte characters and empty chunk insertion.
- **Multi-Tenant Isolation Assurance**: Added regression test asserting 404 security enforcement on cross-tenant project listings.
- **Benchmark Observability**: Documented latency targets and response timing metrics across API endpoints.

---

## [1.2.0] - 2026-10-25

### Added
- **Production Code Auditor CLI (`python -m app.cli_audit`)**: Automated CI/CD gate auditing production source code against indexed AST diff graphs with `--output` JSON and formatted terminal report generation.
- **Auto-RAGAS Benchmark Exporter**: Instant JSON and CSV export utilities for benchmark runs and scenario drift tables in the evaluation workbench.
- **AST Contract Invariants**: Added strict parameter constraint mutation analysis (`ParamASTNode.has_breaking_constraint_against`) and case-insensitive symbol lookup in `FunctionASTNode`.
- **System Telemetry & Health Metrics**: Added round-trip database ping latency tracking (`database_latency_ms`) and server uptime instrumentation in `/api/v1/health`.
- **Diff View Productivity**: One-click unified diff clipboard patch copier with visual notification state.
- **A11y Navigation Enhancements**: Added semantic ARIA roles, `aria-current`, and visible focus rings across the sidebar navigation matrix.
- **Production HTTP Security Headers**: Hardened FastAPI middleware with `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, and `Referrer-Policy`.

### Optimized
- **RRF Rank Fusion Stability**: Enforced positive smoothing constant boundary guards (`safe_k = max(1, rrf_k)`) in `HybridIndexService` to prevent division-by-zero on customized rank configurations.
- **Sanitized Environment Template**: Completely overhauled `.env.example` with documented configurations for SQLite, PostgreSQL (`pgvector`), Redis sliding-window limiters, and zero-OTP setups.

---

## [1.1.0] - 2026-10-15

### Added
- **1-Click Turnkey Demo Login**: Instant one-click credentials injection (`demo@versionrag.dev`) for rapid evaluation without mandatory email OTP validation.
- **Polyglot AST & OpenAPI Parser Engine**: Structural AST parsing supporting Python `ast`, JavaScript/TypeScript API signatures, and OpenAPI 3.x / Swagger 2.0 schemas.
- **Live BYOK LLM Gateway**: Runtime provider switching between Gemini 2.0 Flash, OpenAI GPT-4o-mini, Groq, and Local Deterministic Engine.
- **Multi-Version Compatibility Matrix**: Dynamic version ambiguity resolver rendering symbol evolution across releases with lock-in controls.

---

## [1.0.0] - 2026-08-26

### Added
- **3-Stage Partitioned Hybrid Retrieval Engine**: Hard SQL version partition gate, parallel Okapi BM25 ($k_1=1.5, b=0.75$) + 256-dim pgvector HNSW dense cosine search, and Reciprocal Rank Fusion ($k=60$).
- **Distributed Redis ZSET Sliding-Window Rate Limiter**: Multi-tier login rate limiting with automatic in-memory fallback.
- **Interactive Version Comparison Studio**: Line-by-line unified diff and semantic change timeline viewer.
- **Executive Dashboard**: Real-time project overview, breaking change breakdown, and document ingestion workbench.
