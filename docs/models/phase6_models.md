# Phase 6 final models: index

| | |
| --- | --- |
| Title | Phase 6 final models: index of the models, the shared artifacts, the diagrams, the checks and how to rebuild the exports |
| Label | Phase 6 final |
| Date | 12 December 2026 |
| Checked against | main at `ff567f5`; checks rerun at `d517931` on 13 December 2026 |
| Purpose | The entry point to the final models. Each model below was compared with the implementation by a repeatable check, and the raw outputs are in [consistency/](consistency/README.md). The Phase 5 models ([phase5_models.md](phase5_models.md) and the `*-phase5.mmd` diagrams) and the Phase 4 models are kept as the record of their phase; each Phase 5 file has one added line at the top that points here. [phase5_design_requirements.md](phase5_design_requirements.md) is not a model: the harness reads it (`app/harness_model.py`), so it is unchanged. |

All the models are also in one file, [exports/phase6_models.pdf](exports/phase6_models.pdf). Its appendix shows every diagram again at full page width.

## 1. Shared artifacts

| Artifact | Path on main | Version label | Purpose |
| --- | --- | --- | --- |
| Pod contract | `docs/contract/pod_contract_phase5.md`, with `docs/contract/phase5/delta.md`, `agreement.md` and `a8_request.md` | Phase 5 consolidated; "Status as of 11 December 2026" (last changed in `5af801e`, pull request 26) | The agreement between the two teams: Δ1 to Δ11 and A1 to A7 agreed, A8 proposed, Q-4 and Q-5 assumed |
| Contract section 5 | `docs/contract/pod_contract_phase5.md`, "## 5. As-built behaviour stated by Pod H", 5.1 to 5.15 | Added on 12 December 2026 (`5af801e`) | How the system behaves as built: statements, not agreed rows, except where a statement repeats an agreed row; 5.3 and the admin-key line of 5.2 are proposed; 5.14 states the Pod routes as row A9; 5.15 states that no signed chain report is produced |
| Contract audit decisions | `docs/phase6/contract_audit_decisions.md` | CA-1 to CA-10, 12 December 2026 (`5af801e`) | Why the contract was corrected and what was left unchanged |
| Report schema | `docs/contract/phase5/report.schema.json` | `schema_version` `pod-h-report-1`, JSON Schema Draft 2020-12; its title names row Δ1, agreed 22 November 2026 (`5af801e`) | The Report object of row Δ1 |
| Pod specification | `pod_spec.txt`, also served at `GET /pod_spec.txt` | No label in the file; last changed in `60d8d08`, 18 October 2026; the Phase 3 base text. `GET /v1/meta` reports `interface_version` `1.0.0-draft` | The base routes and requirements REQ-01 to REQ-15 |
| Tester access note | `docs/tester_access.md` | No label; last changed in `5af801e` | How a tester uses `/system` and `/tester` |

## 2. Models

| Model | File | Diagrams |
| --- | --- | --- |
| Context | [phase6_context_model.md](phase6_context_model.md) | [phase6_context_diagram.mmd](phase6_context_diagram.mmd) |
| Architecture and dependencies | [phase6_architecture_model.md](phase6_architecture_model.md) | [phase6_architecture.mmd](phase6_architecture.mmd) |
| Deployment | [phase6_deployment_model.md](phase6_deployment_model.md) | [phase6_deployment.mmd](phase6_deployment.mmd) |
| Interface | [phase6_interface_model.md](phase6_interface_model.md) | tables only |
| Data model at head 0011 | [phase6_data_model.md](phase6_data_model.md) | [phase6_data_schema.mmd](phase6_data_schema.mmd) |
| Behaviour | [phase6_behaviour_models.md](phase6_behaviour_models.md) | [phase6_state_machine.mmd](phase6_state_machine.mmd), [phase6_deadline_timeline.mmd](phase6_deadline_timeline.mmd), [phase6_report_read.mmd](phase6_report_read.mmd), [phase6_notification_outbox.mmd](phase6_notification_outbox.mmd), [phase6_nightly_verification.mmd](phase6_nightly_verification.mmd), [phase6_chain_head_restart.mmd](phase6_chain_head_restart.mmd) |
| Invariants and worked examples | [phase6_invariants_and_examples.md](phase6_invariants_and_examples.md) | tables only |
| Security | [phase6_security_model.md](phase6_security_model.md) | [phase6_security_trust_boundaries.mmd](phase6_security_trust_boundaries.mmd), [phase6_security_tamper_layers.mmd](phase6_security_tamper_layers.mmd) |
| Monitoring | [phase6_monitoring_model.md](phase6_monitoring_model.md) | tables only |

Every diagram source (`.mmd`) has a PNG and an SVG beside it with the same name. The first
lines of each source carry its header: title, label, date, the main commit it was checked
against, and its purpose.

Model 3 of Phase 2 was a raster image with no source. It is now recreated as the text source
[model3-timeline-phase4-source.mmd](model3-timeline-phase4-source.mmd), and its images are
`model3-timeline-phase4-source.png` and `.svg`. The original `model3-timeline-phase4.png` is kept.

## 3. Consistency checks

[consistency/README.md](consistency/README.md) lists the exact command for each check, its raw
output file and every mismatch found. One script runs all the checks:
[consistency/check_models.py](consistency/check_models.py), which uses the standard library and
the project's own dependencies.

| Check | Compares | Output |
| --- | --- | --- |
| routes | The interface model with the running app's routes, the role matrix test and the error codes in the code | [consistency/routes.txt](consistency/routes.txt) |
| schema | The data model with the catalog of a database migrated to head 0011, and the grants of the application role | [consistency/schema.txt](consistency/schema.txt), with the dump in [consistency/schema_at_head.txt](consistency/schema_at_head.txt) |
| enums | The behaviour model's enumerations with the code, and the worked deadline example | [consistency/enums.txt](consistency/enums.txt) |
| invariants | Every invariant row with a named test that exists, and every test named in any Phase 6 model | [consistency/invariants.txt](consistency/invariants.txt) |
| architecture | The dependency table with the imports under `app/` | [consistency/architecture.txt](consistency/architecture.txt), first run in [consistency/architecture_first_run.txt](consistency/architecture_first_run.txt) |
| deployment | Quoted facts with `fly.toml`, the Dockerfile, the workflows, the scripts and `app/runtime.py` | [consistency/deployment.txt](consistency/deployment.txt) |
| security | The authorisation matrix with the role matrix test; the grants with the output of `tools/m7_grants.sql`; the test-mode gate; quoted facts | [consistency/security.txt](consistency/security.txt) |
| monitoring | The `/healthz` and dashboard fields, the alerts and the counters with the code | [consistency/monitoring.txt](consistency/monitoring.txt) |

## 4. Rebuilding the exports

Toolchain:

- mermaid-cli 11.4.2 (`@mermaid-js/mermaid-cli`), the same command line as the Phase 5 exports (`-s 2 -b white`, wide pages)
- a headless Chromium
- Python 3.12

From the repository root:

```
MMDC=/path/to/mmdc MMDC_CONFIG=/path/to/puppeteer.json CHROME=/path/to/chrome \
  bash docs/models/build_exports.sh
```

[build_exports.sh](build_exports.sh) renders every `phase6_*.mmd`, and the recreated Model 3
source, to PNG and SVG beside the source. It then runs [build_pdf.py](build_pdf.py), which
writes [exports/phase6_models.pdf](exports/phase6_models.pdf) from the documents in section 2
(this index first) and the PNG files.
