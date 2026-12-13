# KonamCAD Headless API Architecture

**Status:** Proposed architecture baseline  
**Scope:** Architecture and interface design only. This document does not authorize production deployment, paid infrastructure, public API launch, or release publication.

## 1. Purpose

Make KonamCAD CAD capabilities available to external applications through a stable, secure, versioned interface. The same execution capabilities should serve AI assistants, engineering software, developer applications, and automation platforms without a separate CAD-engine integration for each client.

The architecture is API-first: REST is the universal application interface and MCP is an AI-tool interface. Both call the same application service and approved CAD-operation layer.

KonamCAD remains an independently usable CAD product. ChatGPT, Claude and other clients are consumers of the service, not owners of CAD execution or the platform's customer and policy model.

## 2. Goals and non-goals

### Goals
- Execute supported CAD tasks without an interactive desktop session.
- Expose stable REST operations and an MCP server.
- Support long-running jobs, status inspection, safe cancellation and secure result retrieval.
- Preserve native document compatibility and export supported interchange formats.
- Isolate customer jobs and enforce authentication, authorization, quotas, resource limits and auditability.
- Support local development and eventual remote/cloud deployment.
- Keep the API gateway independent from the CAD runtime.

### Non-goals for the first release
- Replacing the desktop application or building a full web CAD editor.
- Exposing unrestricted Python, shell, filesystem or arbitrary macro execution to remote callers.
- Promising every workbench or GUI-dependent feature works headlessly.
- Committing to a cloud provider, paid queue, paid database or billing vendor before evaluation.
- Launching a public production service as part of this documentation milestone.

## 3. Architecture overview

~~~mermaid
flowchart TD
    C[External clients: ChatGPT, Claude, apps, automation] --> R[REST API]
    C --> M[MCP server]
    R --> G[Shared API and application service]
    M --> G
    G --> A[Authentication, authorization, quotas, audit]
    G --> Q[Job queue and job state]
    Q --> W[Isolated headless CAD workers]
    W --> E[KonamCAD / FreeCAD command-line runtime]
    E --> O[Validated CAD operation handlers]
    O --> D[Native documents and exports]
    D --> S[Object storage]
    G --> P[(PostgreSQL metadata)]
    G --> H[Webhook delivery]
    S --> C
~~~

This is a logical architecture, not a mandatory one-process-per-box deployment. Early development may run components together; production separation should follow measured isolation, reliability and scaling needs.

| Component | Responsibility |
|---|---|
| REST API | Versioned HTTP contract, validation and serialization |
| MCP server | Discoverable AI tools mapped to shared application operations |
| Shared application service | Use cases, job lifecycle, idempotency and policy enforcement |
| Job queue | Dispatch work and recover/retry according to explicit semantics |
| Metadata store | Tenant ownership, status, timestamps, resource accounting and artifact references |
| Headless workers | Execute bounded jobs in isolated runtime environments |
| CAD operation layer | Approved typed operations over the CAD application API |
| Object storage | Native documents, intermediate artifacts, exports and previews |
| Webhook delivery | Notify authorized clients of material job events |

## 4. Headless CAD runtime

The first technical investigation must establish the supported command-line runtime and startup behavior for the KonamCAD build. FreeCAD command-line/headless capabilities are the starting point; do not assume every GUI feature or workbench is available in command-line mode.

### Worker model

Start with a disposable isolated worker process or container per job (or a small bounded pool after isolation is demonstrated). A worker should:

1. Receive a job identifier and narrowly scoped input manifest.
2. Fetch only input files authorized for that job.
3. Start the supported headless KonamCAD runtime.
4. Load required modules explicitly.
5. Execute a registered operation handler.
6. Recompute and validate the resulting document and geometry.
7. Export requested formats and produce a machine-readable result manifest.
8. Upload artifacts, report resource usage and final status, then exit.

A persistent worker pool may reduce startup overhead but introduces state-leakage, crash-recovery and cross-job contamination risks. Benchmark disposable workers first; adopt persistent workers only after reset and isolation tests prove adequate.

### Headless compatibility policy

Each operation must declare its support status:

- **headless_supported:** works without GUI services.
- **requires_gui:** requires a GUI session or view provider.
- **unsupported:** not exposed through the service.
- **experimental:** available only behind an explicit capability flag.

Keep geometric computation and document behavior in App-side or workbench App-side layers wherever possible. GUI presentation, view providers, task panels and interactive previews must not become hidden dependencies of headless computation. Follow [repository architecture guidance](../contrib/guidelines/architecture.md).

Rendering and thumbnail generation are separately validated capabilities, not assumptions about every headless operation.

## 5. REST API contract

Use Python FastAPI as the proposed gateway framework, subject to a technical spike confirming compatibility with the deployment and worker model. Publish an OpenAPI 3 specification as a generated and tested contract.

Use the versioned prefix /v1.

### Initial resource model

| Endpoint | Purpose |
|---|---|
| POST /v1/jobs | Submit an approved CAD operation |
| GET /v1/jobs/{job_id} | Read status and progress |
| POST /v1/jobs/{job_id}/cancel | Request cancellation when safe |
| GET /v1/jobs/{job_id}/result | Obtain result metadata and authorized download links |
| POST /v1/documents | Upload a document or input artifact |
| GET /v1/documents/{document_id} | Read document metadata |
| POST /v1/exports | Request an export from an authorized document |
| GET /v1/capabilities | Discover operations, formats and capability flags |
| GET /v1/health/live | Liveness probe |
| GET /v1/health/ready | Readiness probe |

The initial implementation may reduce this surface if a smaller contract is sufficient. Do not add endpoints without a defined use case and authorization rule.

### Example job request

~~~json
{
  "operation": "model.create_box",
  "operation_version": "1",
  "inputs": {
    "length_mm": 200,
    "width_mm": 100,
    "height_mm": 150
  },
  "outputs": ["FCStd", "STEP"],
  "client_request_id": "client-generated-id"
}
~~~

The operation schema owns units, bounds, defaults, validation and compatibility. Units must be explicit; do not rely on implicit document or locale units.

### Example accepted response

~~~json
{
  "job_id": "job_example",
  "status": "queued",
  "created_at": "2026-12-13T00:00:00Z",
  "status_url": "/v1/jobs/job_example"
}
~~~

These are illustrative shapes, not finalized wire contracts. Final schemas must define error envelopes, pagination, timestamps, precision, maximum payload sizes and compatibility rules.

### Job lifecycle

~~~text
queued -> running -> succeeded
                  -> failed
                  -> cancelled
queued -> cancelled
running -> cancelling -> cancelled
~~~

A job must not report success until required artifacts have been validated and their metadata committed. Retries must distinguish transient infrastructure failures from non-repeatable CAD operations. Use idempotency keys or client request IDs to prevent accidental duplicate submissions.

Progress events should be coarse and meaningful (queued, started, stage changed, completed, failed), not a high-frequency stream of internal logs.

## 6. MCP interface

Provide an MCP server mapping curated tools to the same shared application service used by REST. MCP must not contain a second CAD implementation or bypass gateway policy.

### Initial candidate tools
- konamcad_get_capabilities
- konamcad_submit_job
- konamcad_get_job
- konamcad_cancel_job
- konamcad_get_result
- konamcad_inspect_document
- konamcad_export_document

As the operation catalogue matures, add typed convenience tools such as create_box, create_cylinder, inspect_geometry, calculate_volume and generate_technical_drawing. These call registered operations, not arbitrary code.

### Transport
- **Local development:** stdio may be offered for a locally installed runtime and trusted developer workflows.
- **Remote service:** use MCP Streamable HTTP with authentication, origin validation, request limits and tenant authorization.
- Do not assume every ChatGPT or third-party client supports every MCP transport or deployment mode. Maintain a compatibility matrix and test each target client before advertising support.

MCP tool descriptions must state units, input limits, side effects, expected duration, output types and whether an operation changes an existing document.

## 7. Approved CAD operation layer

Remote callers submit named operations with JSON-schema-validated inputs. They do not submit Python source, shell commands, arbitrary macro files or arbitrary filesystem paths.

Each operation registration should define:
- Stable operation name and semantic version.
- Input and output schemas.
- Required modules and headless capability.
- Unit conventions and numeric constraints.
- Whether it creates, reads or modifies a document.
- Resource/time limits and expected side effects.
- Validation rules and failure categories.
- Supported output formats.
- Tests, including invalid-input and adversarial cases.

Operations should be small, composable and deterministic where practical. Document mutation must use explicit document identifiers and ownership checks. Destructive operations require clear semantics and must never be inferred from ambiguous natural-language instructions.

## 8. Security, tenancy and governance

Security is a core architectural requirement, not a later add-on.

### Identity and authorization
- Authenticate API clients using revocable credentials; use scoped API keys for initial machine-to-machine access and evaluate OAuth 2.1 for delegated user authorization.
- Store only hashed API-key verifiers; show secrets only at creation and support rotation/revocation.
- Associate every job, document, artifact and webhook endpoint with a tenant and authorized principal.
- Enforce authorization at every resource lookup and download, not only at job submission.
- Keep administrative and customer permissions separate.

### Execution isolation
- Run workers as non-root with a read-only base filesystem where practical.
- Give each job a dedicated temporary workspace and scoped credentials.
- Deny outbound network access by default; allow only explicitly required endpoints.
- Enforce CPU, memory, process, disk, wall-clock and output-size limits.
- Validate file type by content as well as extension; limit archive expansion and reject path traversal.
- Never mount host secrets, Docker sockets or unrelated customer data into a worker.
- Clean up workspaces and temporary credentials after completion, including on failure.
- Treat uploaded documents and generated macros as untrusted input. Do not execute embedded scripts during ordinary document inspection.

### API and platform controls
- TLS for all remote traffic.
- Request size limits, rate limits and per-tenant concurrency/usage quotas.
- Strict CORS and Origin validation where browser clients are supported.
- CSRF protection where cookie-based browser authentication is used.
- Redacted structured logs; never log API secrets or sensitive file contents.
- Audit security-relevant events, permission changes, job submission/cancellation and artifact access.
- Signed, short-lived artifact download URLs or an authenticated download proxy.
- Webhook signatures, timestamps, replay protection, retry policy and endpoint verification.
- Dependency scanning, container image provenance and patch process.

The API and MCP server must not expose an unrestricted interpreter or worker control channel.

## 9. Data and storage model

Use a relational database for control-plane metadata and object storage for binary artifacts. PostgreSQL is the proposed metadata store; S3-compatible storage is the proposed artifact interface. These are logical choices, not commitments to a specific vendor.

Core records:
- tenants
- principals
- api_credentials
- jobs
- job_events
- documents
- artifacts
- operation_versions
- usage_records
- webhook_endpoints
- audit_events

Store tenant ownership, content hashes, media type, size, retention metadata and object references. Avoid putting large binary CAD files in PostgreSQL.

Define retention and deletion policies before onboarding external customers. Customer data must not be used for training or shared across tenants by default.

## 10. Observability and reliability

Measure and report:
- Job queue delay, execution duration and outcome by operation/version.
- Worker startup failures, crashes, timeouts and resource-limit terminations.
- Export and validation failures by format.
- API latency, rate-limit events and authentication failures.
- Storage usage and artifact delivery failures.
- Per-tenant usage and concurrency.

Use correlation IDs across REST/MCP requests, jobs, worker logs and webhook deliveries. Separate customer-visible error codes from internal diagnostics. Do not expose stack traces, host paths, secrets or other tenants' identifiers.

Define readiness checks that verify required dependencies without starting a costly CAD job. Establish backup/restore and disaster-recovery expectations before production launch.

## 11. Deployment and cost strategy

Develop and validate locally first. A containerized Linux worker is the preferred deployment unit because it provides a reproducible runtime boundary. Keep the API gateway stateless where possible.

Candidate deployment shape:
- API/MCP gateway service.
- PostgreSQL metadata database.
- Queue or durable job-dispatch mechanism.
- Isolated worker containers.
- S3-compatible artifact storage.
- Webhook dispatcher.

Do not select Redis, a managed queue, a cloud provider or paid infrastructure solely by convention. Compare a minimal database-backed queue, Redis-backed queue and managed options against reliability, operational complexity, free-tier limits and measured workload. No paid service or recurring commitment is authorized by this design.

## 12. Developer experience

Publish:
- OpenAPI specification and interactive API reference.
- Python SDK generated or maintained against the public contract.
- CLI for local testing and automation.
- Webhook event reference and verification examples.
- MCP setup examples for compatible clients.
- Example workflows and sample CAD files.
- A capability matrix showing operation, runtime and format support.

The SDK and CLI are clients of the public API; they must not become separate sources of business logic.

## 13. Testing and acceptance gates

### Architecture spike

Before implementation, prove:
1. The current KonamCAD build can start in the chosen Linux headless mode.
2. A minimal document can be created, recomputed, saved and reopened.
3. A supported geometry operation can export to STEP and STL where those exporters are available.
4. A GUI-dependent operation is correctly identified and rejected or routed to a separately validated rendering capability.
5. A worker can be terminated and restarted without corrupting another job.
6. Two simultaneous jobs cannot access each other's files or metadata.

### API and MCP validation
- OpenAPI schema validation and contract tests.
- Authentication, authorization and cross-tenant denial tests.
- Invalid input, boundary, oversized file and malformed document tests.
- Idempotency, cancellation, timeout, retry and worker-crash tests.
- Artifact integrity and download authorization tests.
- Webhook signature and replay tests.
- MCP tool schema, authorization and error mapping tests.
- Load tests for queueing and bounded concurrency.

### Release gate

No production launch until the owner-approved release scope has passing required CI, security review, deployment rollback plan, cost estimate, data-retention policy and operational runbook. Public availability and paid commitments remain owner-approval gated.

## 14. Phased delivery

| Phase | Deliverable | Exit evidence |
|---|---|---|
| 0. Runtime feasibility | Linux headless proof of concept | Reproducible create/recompute/save/reopen/export evidence |
| 1. Operation layer | Small typed operation registry | Unit and integration tests; no arbitrary code execution |
| 2. REST foundation | FastAPI service, jobs and OpenAPI | Contract, auth, lifecycle and artifact tests |
| 3. MCP integration | MCP server over shared service | Tool discovery and invocation tests through supported clients |
| 4. Multi-tenant hardening | Isolation, quotas, audit, retention and observability | Security and concurrency test evidence |
| 5. Developer ecosystem | SDK, CLI, webhooks and docs | Working examples and compatibility matrix |
| 6. Controlled service launch | Production deployment and customer onboarding | Explicit owner approval and release gates satisfied |

Each phase should be delivered in small, independently reviewable batches. Do not start a later phase by assuming an earlier phase passed.

## 15. Decisions and open questions

### Architecture decisions proposed here
1. REST is the universal API; MCP is an additional AI-facing interface.
2. REST and MCP share one application service and operation registry.
3. Remote callers use approved typed operations, never unrestricted Python or shell execution.
4. Long-running CAD work is asynchronous and represented by durable job resources.
5. Headless compatibility is declared per operation and verified with tests.
6. Customer artifacts are stored separately from relational metadata.
7. Tenant isolation and bounded worker execution are mandatory before external multi-customer access.

### Questions to resolve through spikes, not guesses
- Which exact KonamCAD/FreeCAD command-line executable and initialization sequence are reliable in the target Linux build?
- Which modules and workbenches can be loaded headlessly, and which require GUI services?
- What are worker startup cost, memory profile and safe concurrency on realistic jobs?
- Which exporters and importers are available in the chosen build and packaging configuration?
- Is a disposable process/container per job affordable, or is a safely resettable worker pool required?
- Which queue and storage implementation meets reliability requirements at the lowest sustainable cost?
- Which remote MCP clients and authentication profiles will be supported at launch?
- What usage units, subscription limits and retention periods should the commercial service adopt?

## 16. Reference material

- [KonamCAD repository architecture guidance](../contrib/guidelines/architecture.md)
- [FreeCAD developer handbook](https://www.freecad.org/dev/)
- [FreeCAD build handbook](https://www.freecad.org/dev/setup/build/)
- [Model Context Protocol specification](https://modelcontextprotocol.io/specification/)
- [MCP transports](https://modelcontextprotocol.io/specification/2025-03-26/basic/transports)
- [FastAPI documentation](https://fastapi.tiangolo.com/)
- [OpenAPI specification](https://spec.openapis.org/oas/latest.html)

---

**Implementation boundary:** This document establishes the proposed architecture baseline. The next engineering milestone is Phase 0 runtime feasibility, not immediate production deployment or unrestricted API exposure.
