# HHI REPOSITORY NAMESPACE NORMALIZATION MAP

## Canonical Naming Pattern
Preferred pattern:

HHI_<Domain>_<Function>

Examples:
- HHI_GOV_01
- HHI_Privacy_Operations
- HHI_Local_AI_Governance_Framework

## Legacy / Transitional Names

privacy_ops
-> HHI_Privacy_Operations

## Notes
Normalization should preserve:
- remote continuity
- DOI continuity
- telemetry continuity
- replay continuity
- release lineage

Do NOT rename repositories without validating:
- Git remotes
- DOI bindings
- GitHub Actions
- cross-repo references
- telemetry exporters
