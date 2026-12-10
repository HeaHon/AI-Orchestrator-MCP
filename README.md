# AI-Orchestrator-MCP

An MCP-based multi-agent orchestration framework for AI-assisted software development.

AI-Orchestrator-MCP는 Codex와 Claude Code 같은 AI 에이전트에 소프트웨어 개발 작업을 맡기고, 실행 결과를 수집·검증하는 Python 기반 연구 프로젝트입니다. SQLiteMemoryEngine 같은 대상 저장소는 자체 작업 지침과 컨텍스트를 관리합니다. 작업 실행과 조율 기능은 이 독립 저장소에서 개발해 여러 프로젝트에서 재사용할 수 있도록 설계합니다.

## 현재 상태

이 저장소는 초기 설계 단계입니다. GitHub Actions의 기본 CI와 Release Please 설정이 들어 있습니다. 다음 목표는 요구사항과 실행 경계를 정리한 뒤 `v0.1.0`에서 두 에이전트의 CLI 호출을 검증하는 것입니다. Python 실행기, 설치 절차, MCP 서버는 개발 예정입니다.

## 아키텍처

MCP 서버는 요청과 응답을 변환하는 인터페이스로 두고, 에이전트 선택·실행과 작업 상태 관리는 Orchestrator Core에 둡니다. MCP 서버와 향후 CLI, REST API, 데스크톱 GUI는 같은 코어를 호출할 수 있습니다. 에이전트마다 다른 CLI 호출 방식과 출력 형식은 어댑터에서 처리합니다. [MCP 아키텍처](https://modelcontextprotocol.io/docs/learn/architecture)

```mermaid
flowchart LR
    Client["MCP 클라이언트"] --> Server["MCP 인터페이스"]
    Server --> Core["Orchestrator Core"]
    Other["향후 CLI · REST API · GUI"] -.-> Core
    Core --> Codex["Codex 어댑터"]
    Core --> Claude["Claude Code 어댑터"]
    Codex --> CodexCLI["Codex CLI"]
    Claude --> ClaudeCLI["Claude Code CLI"]
```

작업마다 대상 저장소의 작업 디렉터리, 컨텍스트, 실행 권한을 지정합니다. 코어는 작업에 지정된 권한을 어댑터 실행에 적용하고, 상태와 결과를 일관된 형식으로 반환합니다.

### 예정 디렉터리

| 경로 | 역할 |
| --- | --- |
| `src/orchestrator/adapters/` | 공통 실행 인터페이스와 Codex·Claude Code CLI 어댑터 |
| `src/orchestrator/core/`, `src/orchestrator/models/` | 작업 조율, 상태·결과 모델, 실행 권한 정책 |
| `src/orchestrator/server.py`, `src/orchestrator/tools/` | MCP 서버 진입점과 작업 위임 도구 |
| `tests/`, `examples/` | 자동 검증과 호출 예제 |
| `docs/ARCHITECTURE.md`, `docs/RESEARCH.md` | 상세 설계와 실험 기록 |
| `pyproject.toml`, `config.example.toml` | Python 패키지 설정과 실행 설정 예제 |

## 로드맵

각 버전은 예정된 기능과 학습 목표를 나타냅니다. CLI 연동 결과에 따라 후속 범위를 조정합니다.

| 목표 버전 | 주제 | 확인할 동작 | 학습 목표 |
| --- | --- | --- | --- |
| `v0.1.0` | 에이전트 실행 | 대상 디렉터리에서 Codex·Claude Code CLI에 프롬프트를 전달하고 출력·종료 코드를 수집한다. | CLI, 하위 프로세스 |
| `v0.2.0` | MCP 통합 | 두 에이전트의 MCP 클라이언트에서 같은 서버 도구를 호출해 상대 에이전트에 작업을 맡기고 결과를 받는다. | MCP, 도구 호출 |
| `v0.3.0` | 작업 관리 | 작업 ID로 상태와 결과를 조회하고, 취소와 시간 초과를 구분한다. | 오케스트레이션, 작업 수명 주기 |
| `v0.4.0` | 컨텍스트 관리 | 저장소 지침·공유 문서·작업별 자료를 전달하고, Graphify를 활용한 컨텍스트 제공 방식을 선택적으로 실험한다. | 컨텍스트 엔지니어링 |
| `v0.5.0` | 에이전트 협업 | 기획·구현·검토 역할을 나누고 작업 위임과 교차 검증을 수행한다. | 멀티 에이전트, 하네스 설계 |
| `v0.6.0` | 병렬 실행 | Git Worktree로 병렬 작업의 변경을 격리하고, 작업 중복과 통합 충돌을 확인한다. | 동시성, 작업 격리 |
| `v0.7.0` | 워크플로 자동화 | 작업 라우팅, 검증 루프, 재시도 조건과 종료 기준을 적용한다. | 워크플로 설계, 반복 검증 |
| `v1.0.0` | 안정화 | 공개 인터페이스와 사용 절차를 문서화하고 여러 대상 저장소에서 전체 작업 흐름을 검증한다. | 통합, 호환성, 안정화 |

## 연구 계획

같은 작업과 완료 기준으로 실행 방식을 비교합니다. 모델·CLI 버전, 권한, 시작 코드, 반복 횟수와 실패 사례를 기록하고, 측정할 수 없는 지표는 그 이유를 남깁니다. 실험 절차와 결과는 `docs/RESEARCH.md`에 기록할 예정입니다.

| 연구 항목 | 비교 대상 | 측정 지표 |
| --- | --- | --- |
| 토큰 사용량 | 단일 에이전트 / 멀티 에이전트 | 에이전트별 입력·출력 및 작업 전체 사용량 |
| 작업 완료 시간 | 단일 에이전트의 직접 구현 / 작업 위임 | 요청부터 검증 완료까지 걸린 시간 |
| 코드 품질 | 단일 검토 / 교차 검토 | 동일 테스트의 통과율, 발견한 결함 |
| 컨텍스트 효율 | 소스 직접 탐색 / 공유 문서 / Graphify | 컨텍스트 토큰, 탐색 시간, 관련 파일 확인 정확도 |
| 통신 방식 | CLI 직접 호출 / MCP 도구 호출 | 호출 지연, 오류율 |
| 작업 정확도 | 단일 분석 / 독립적인 복수 분석 | 요구사항 충족률, 누락 항목 |
| 병렬 개발 | 순차 실행 / 병렬 실행 | 전체 소요 시간, 충돌 수와 해결 시간 |

## 개발과 릴리스

| 문서 | 내용 |
| --- | --- |
| [AGENTS.md](./AGENTS.md) | 공통 협업·검증 규칙과 Graphify 사용 기준 |
| [CLAUDE.md](./CLAUDE.md) | Claude Code 작업 지침과 Headroom·Ponytail 사용 범위 |
| [docs/VERSIONING.md](./docs/VERSIONING.md) | GitFlow, 승인 절차, Conventional Commits, SemVer 및 릴리스 정책 |

- **개발 흐름** · 일반 작업은 `develop` 또는 `feature/*`에서 진행합니다. 릴리스할 변경은 PR로 `main`에 반영합니다.
- **CI/CD** · 기본 CI는 `main`·`develop` 푸시와 두 브랜치 대상 PR에서 Runner 환경과 체크아웃을 검증합니다. Python 빌드·테스트와 패키지 배포 자동화는 후속 작업입니다. [CI 워크플로](./.github/workflows/ci.yml)
- **릴리스** · Release Please는 `main`의 커밋을 바탕으로 버전과 변경 이력을 제안합니다. 개발자가 릴리스 PR을 검토·병합하면 태그와 GitHub Release를 생성하는 흐름입니다. [Release Please 워크플로](./.github/workflows/release-please.yml)

## 라이선스

[MIT License](./LICENSE)
