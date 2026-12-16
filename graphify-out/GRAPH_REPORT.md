# Graph Report - AI-Orchestrator-MCP  (2026-12-17)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 122 nodes · 224 edges · 16 communities (5 shown, 11 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 5 edges (avg confidence: 0.95)
- Token cost: 65,361 input · 241 output

## Graph Freshness
- Built from commit: `5c19da96`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Distribution Package Validation
- Distribution Validation Tests
- Fake Agent Process Tests
- Package Import Smoke Tests
- Test Environment Smoke Tests
- Shared Pytest Fixtures
- SHA-256 Checksum Generation
- Validation CLI and Fake Agent
- Version Synchronization Tests
- Release Please Config
- Project Package Name

## God Nodes (most connected - your core abstractions)
1. `DistributionValidationError` - 16 edges
2. `validate_sdist()` - 10 edges
3. `validate_wheel()` - 10 edges
4. `validate_metadata()` - 10 edges
5. `parse_metadata()` - 9 edges
6. `PackageMetadata` - 8 edges
7. `validate_required_files()` - 8 edges
8. `verify_distribution()` - 8 edges
9. `validate_archive_paths()` - 8 edges
10. `run_fake_agent()` - 8 edges

## Surprising Connections (you probably didn't know these)
- `test_parse_metadata_missing_version()` --uses--> `DistributionValidationError`  [INFERRED]
  tests/unit/test_distribution_validation.py → scripts/verify_distribution.py
- `test_validate_forbidden_paths()` --uses--> `DistributionValidationError`  [INFERRED]
  tests/unit/test_distribution_validation.py → scripts/verify_distribution.py
- `test_validate_metadata_name_mismatch()` --uses--> `DistributionValidationError`  [INFERRED]
  tests/unit/test_distribution_validation.py → scripts/verify_distribution.py
- `test_validate_metadata_version_mismatch()` --uses--> `DistributionValidationError`  [INFERRED]
  tests/unit/test_distribution_validation.py → scripts/verify_distribution.py
- `test_validate_missing_required_files()` --uses--> `DistributionValidationError`  [INFERRED]
  tests/unit/test_distribution_validation.py → scripts/verify_distribution.py

## Import Cycles
- None detected.

## Communities (16 total, 11 thin omitted)

### Community 0 - "Distribution Package Validation"
Cohesion: 0.17
Nodes (6): DistributionValidationError, parse_metadata(), validate_required_files(), validate_sdist(), validate_wheel(), verify_distribution()

### Community 1 - "Distribution Validation Tests"
Cohesion: 0.22
Nodes (12): PackageMetadata, validate_archive_paths(), validate_metadata(), test_parse_metadata(), test_parse_metadata_missing_version(), test_validate_allowed_paths(), test_validate_forbidden_paths(), test_validate_metadata() (+4 more)

### Community 2 - "Fake Agent Process Tests"
Cohesion: 0.26
Nodes (4): run_fake_agent(), test_failed_process_execution(), test_process_working_directory(), test_successful_process_execution()

### Community 4 - "Test Environment Smoke Tests"
Cohesion: 0.27
Nodes (3): test_async_execution(), test_project_root_fixture(), test_temporary_file()

### Community 6 - "SHA-256 Checksum Generation"
Cohesion: 0.31
Nodes (4): calculate_sha256(), generate_checksums(), test_calculate_sha256(), test_generate_checksums()

## Knowledge Gaps
- **1 isolated node(s):** `ai-orchestrator-mcp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 54 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **11 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `DistributionValidationError` connect `Distribution Package Validation` to `Distribution Validation Tests`?**
  _High betweenness centrality (0.046) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `DistributionValidationError` (e.g. with `test_parse_metadata_missing_version()` and `test_validate_forbidden_paths()`) actually correct?**
  _`DistributionValidationError` has 5 INFERRED edges - model-reasoned connections that need verification._
- **What connects `ai-orchestrator-mcp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Why does `test_project_versions_are_synchronized()` connect `Version Synchronization Tests` to `Fake Agent Process Tests`?**
  _High betweenness centrality (0.044) - this node is a cross-community bridge._