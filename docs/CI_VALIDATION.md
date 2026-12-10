# CI Validation Report

| Scenario | Target Job | Expected | Validation |
|---|---|---|---|
| 정상 상태 | 전체 Job | Success | PASS |
| Ruff Lint 위반 | Code Quality | Failure | PASS |
| Ruff Format 위반 | Code Quality | Failure | PASS |
| Pyright 타입 오류 | Code Quality | Failure | PASS |
| pytest 테스트 실패 | Tests | Failure | PASS |
| 버전 불일치 | Tests | Failure | PASS |
| Lock 파일 불일치 | 전체 선행 Job | Failure | PASS |
| 패키지 빌드 오류 | Package Build | Failure | PASS |
| 오류 복구 | 전체 Job | Success | PASS |

## Notes
