# AI-Orchestrator-MCP 공통 개발 지침

## 프로젝트 목적과 설계

- 여러 Git 저장소에서 Codex와 Claude Code 등 AI 에이전트의 작업을 실행하고 조율하는 Python 기반 연구 프로젝트다. 현재 구현 범위는 소스와 설정에서 확인하고, 개발 목표와 실험 계획은 [README.md](README.md)를 참고한다.
- MCP 서버는 요청·응답을 변환하고 Orchestrator Core를 호출한다. 작업 실행, 상태, 결과, 권한 규칙은 코어에서 관리하고, 에이전트별 CLI 호출과 출력 해석은 어댑터에 둔다.
- 각 작업에는 대상 저장소와 작업 디렉터리, 필요한 컨텍스트와 실행 권한을 명시한다. 대상 저장소의 개발 지침은 그 저장소에서 수행하는 작업에 적용한다.
- 첫 기능 목표인 `v0.1.0`에서는 Codex·Claude Code의 CLI를 호출해 프롬프트 전달과 결과 수집을 검증한다. MCP 통합은 `v0.2.0`에서 진행한다.

## 협업과 검증

- 요구사항, 변경 범위, 완료 기준을 먼저 확인한다. 기획·구현·검토를 나눌 때는 대상 경로, 검증 방법, 알려진 제약을 인계한다.
- 기존 변경을 보존하고 관련 호출부와 테스트를 확인한다. 실행 경로를 변경했다면 성공·실패 처리와 결과를 확인하고, 외부 CLI를 사용한 실환경 검증과 테스트 대역을 사용한 검증을 구분해 기록한다.
- 실험 결과는 작업 조건, 측정 기준, 반복 횟수와 함께 기록한다. 연구 계획과 실제 측정 결과를 구분한다.

## Graphify와 소스 탐색

- 모든 에이전트는 여러 모듈에 걸친 의존성이나 변경 영향을 조사할 때 Graphify를 선택적으로 사용한다. 대상 저장소의 그래프가 있다면 `graphify-out/GRAPH_REPORT.md`에서 개요를 확인하고 필요한 관계만 조회한다. [Graphify 공식 저장소](https://github.com/Graphify-Labs/graphify)
- 대상 경로나 변경 범위가 명확하면 소스와 관련 테스트에서 바로 시작한다. 그래프에서 발견한 관계는 현재 소스와 호출 경로에서 확인한다.
- 제품에서의 Graphify 연동은 `v0.4.0` 컨텍스트 관리 실험에서 소스 직접 탐색과 공유 문서 방식에 견줘 평가한다.

Headroom과 Ponytail은 Claude Code 작업에 적용한다. 세부 기준은 [CLAUDE.md](CLAUDE.md)를 따른다.

## 버전 관리와 릴리스

### 정책 참조

- 버전 관리 및 릴리스 작업 전 `docs/VERSIONING.md`를 반드시 읽고 준수한다.
- 버전 관리 정책의 단일 기준 문서(SSOT)는 `docs/VERSIONING.md`이다.
- 버전 관리 정책과 관련하여 지침이 충돌할 경우 임의로 판단하지 않고 개발자에게 확인한다.

### Git 작업 절차

- 프로젝트는 GitFlow 브랜치 전략을 사용한다.
- 일반적인 개발 작업은 `develop` 또는 `feature/*` 브랜치에서 수행한다.
- `main` 브랜치에 직접 변경 사항을 반영하지 않는다.
- 기존 작업 브랜치와 변경 사항을 확인한 후 작업을 시작한다.
- 개발자의 명시적 승인 없이 Commit, Push, Merge, Rebase를 수행하지 않는다.
- Force Push, 브랜치 삭제, 커밋 이력 변경 등 파괴적인 Git 작업은 별도의 승인을 요구한다.

### 커밋 규칙

- 모든 커밋 메시지는 Conventional Commits 규칙을 준수한다.
- 커밋 유형과 Scope는 변경 사항의 실제 목적에 맞게 지정한다.
- 커밋 제목 및 본문은 한국어로 작성할 수 있다.
- 버전 증가를 목적으로 변경 사항의 커밋 유형을 임의로 변경하지 않는다.
- 커밋 메시지에 `BREAKING CHANGE` 또는 `Release-As`를 추가하기 전 개발자의 승인을 받는다.

### 릴리스 관리

- 프로젝트의 버전 관리는 Semantic Versioning을 따른다.
- 릴리스 자동화는 GitHub Actions와 Release Please를 사용한다.
- GitHub Actions의 기본 CI는 `main`·`develop` 푸시와 두 브랜치 대상 PR에서 실행한다. Release Please는 `main` 푸시에서 실행하며, 릴리스 PR의 CI와 제안 버전은 개발자가 병합 전에 검토한다.
- 다음 자동 관리 파일은 일반적인 개발 작업에서 직접 수정하지 않는다.
  - `.release-please-manifest.json`
  - `version.txt`
  - `CHANGELOG.md`
- 릴리스 설정 및 워크플로우 변경은 개발자의 승인을 받는다.
- Git Tag 및 GitHub Release를 임의로 생성하거나 삭제하지 않는다.
- Release PR을 임의로 병합하거나 종료하지 않는다.
- GitFlow의 자동 태그 생성 기능과 Release Please를 중복 사용하지 않는다.

## 작업 완료 보고

작업 완료 시 다음 내용을 개발자에게 보고한다.

- 변경된 파일 및 주요 변경 사항
- 테스트 및 검증 결과
- 잠재적인 문제 및 미해결 사항
- 호환성 및 버전에 미치는 영향
- 권장 Conventional Commit 메시지


- `pyproject.toml`의 프로젝트 버전과 `uv.lock`의 프로젝트 자체 버전은 Release Please가 관리한다.
- 일반적인 개발 작업에서는 해당 버전 필드를 임의로 변경하지 않는다.
- Python 의존성 추가 및 변경은 uv 명령어를 사용하며 `uv.lock`을 직접 편집하지 않는다.
- 의존성 변경 후 `uv lock --check`를 실행하여 Lock 파일의 유효성을 검증한다.

## Python Code Quality

### 코드 스타일 및 정적 분석

- Python 코드는 Python 3.12 기준으로 작성한다.
- 코드 스타일 및 Lint 검사는 Ruff를 사용한다.
- 코드 포맷팅은 Ruff Formatter를 사용한다.
- 정적 타입 검사는 Pyright strict 모드를 사용한다.
- 도구별 설정의 단일 기준 문서는 `pyproject.toml`이다.
- 함수 및 메서드의 매개변수와 반환값에 타입 힌트를 작성한다.
- 타입을 명확하게 표현할 수 있는 경우 불필요한 `Any` 사용을 지양한다.
- 검사 통과를 목적으로 타입 검사 수준이나 Lint 규칙을 임의로 완화하지 않는다.
- `# type: ignore`, `# pyright: ignore`, `# noqa` 등의 예외 처리는 필요한 범위에 한정하고 사용 이유를 명시한다.

### 코드 검증

Python 코드 변경 후 다음 명령어를 실행한다.

```powershell
uv lock --check
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked pyright
```

- 코드 검증 실패 시 원인을 분석하고 작업 범위 내에서 수정한다.
- 자동 수정 및 포맷팅은 승인된 작업 범위에 한정한다.
- 작업 범위와 무관한 파일을 일괄 수정하지 않는다.
- 검증을 수행하지 못했거나 실패한 경우 작업 완료 보고에 해당 사실과 원인을 명시한다.

### 의존성 관리

- Python 패키지 및 개발 도구는 uv를 통해 관리한다.
- 실행용 의존성과 개발용 의존성을 구분한다.
- `uv.lock`을 직접 편집하지 않는다.
- 코드 검증 시 `uv run --locked`를 사용하여 의존성의 임의 변경을 방지한다.

## Python Testing Policy

### 테스트 도구

- Python 자동화 테스트는 pytest를 사용한다.
- 비동기 테스트는 pytest-asyncio를 사용한다.
- 코드 커버리지 측정은 pytest-cov를 사용한다.
- 테스트 도구 설정은 `pyproject.toml`에서 통합 관리한다.

### 테스트 분류

- `tests/unit/`: 개별 함수, 클래스 및 데이터 모델 검증
- `tests/integration/`: 모듈 연동 및 통제된 외부 프로세스 실행 검증
- `tests/live/`: 실제 Codex 및 Claude Code CLI 실행 검증
- `tests/fixtures/`: 테스트용 데이터 및 가짜 외부 실행 환경

### 테스트 작성 규칙

- 테스트 파일과 함수 이름은 `test_`로 시작한다.
- 테스트 유형에 적절한 pytest Marker를 지정한다.
- 테스트는 가능한 한 독립적이고 재현 가능하게 작성한다.
- 정상 동작뿐 아니라 예외, 경계 조건 및 실패 경로를 검증한다.
- 버그 수정 시 가능한 경우 해당 버그를 재현하는 회귀 테스트를 추가한다.
- 테스트 통과를 목적으로 검증 조건을 임의로 제거하거나 완화하지 않는다.
- 테스트용 임시 파일과 실행 환경은 pytest Fixture를 활용하여 격리한다.

### 외부 AI 에이전트 실행 제한

- 일반 Unit 및 Integration 테스트에서는 실제 AI 에이전트 호출을 수행하지 않는다.
- 외부 CLI 실행 검증에는 Mock 또는 가짜 CLI 프로세스를 우선 사용한다.
- Live 테스트는 개발자의 명시적인 승인 없이 실행하지 않는다.
- Live 테스트는 일반 CI 실행 대상에 포함하지 않는다.
- 인증 정보, API Key 및 실제 사용자 데이터는 테스트 코드에 하드코딩하지 않는다.

### 테스트 검증 명령어

```powershell
uv run --locked pytest
uv run --locked pytest --cov=orchestrator --cov-report=term-missing
```

- 테스트 실패 시 원인을 분석하고 승인된 작업 범위 내에서 수정한다.
- 테스트 결과와 검증하지 못한 항목을 작업 완료 보고에 명시한다.
- 코드 커버리지 수치만을 높이기 위한 의미 없는 테스트를 작성하지 않는다.

## Continuous Integration Policy

### CI 구성

- GitHub Actions를 프로젝트의 공식 CI 환경으로 사용한다.
- CI 워크플로우는 `.github/workflows/ci.yml`에서 관리한다.
- 코드 품질 검사, 자동화 테스트, 패키지 빌드를 독립적인 Job으로 실행한다.
- 모든 필수 검증 결과는 CI Gate를 통해 종합한다.
- 자동화 테스트는 Ubuntu 및 Windows 환경에서 실행한다.

### CI 검증 규칙

- 코드 변경 후 CI에서 사용하는 검증 명령어를 로컬에서도 실행한다.
- Ruff Lint, Ruff Format, Pyright, pytest 및 패키지 빌드 검증을 수행한다.
- CI에서는 소스 코드 및 의존성 파일을 자동 수정하지 않는다.
- 일반 CI에서는 실제 AI 에이전트 호출 및 Live 테스트를 실행하지 않는다.
- 테스트 실패 또는 빌드 실패를 숨기기 위해 `continue-on-error` 등의 설정을 임의로 추가하지 않는다.
- CI 실패를 회피하기 위해 테스트, 검사 규칙 또는 필수 검증 Job을 제거하지 않는다.

### 워크플로우 관리

- CI 워크플로우 변경은 승인된 작업 범위 내에서 수행한다.
- CI 워크플로우에는 필요한 최소 권한만 부여한다.
- 인증 정보 및 Secret을 소스 코드나 실행 로그에 노출하지 않는다.
- CI와 Release Please의 역할 및 권한을 분리한다.
- 브랜치 보호 정책과 필수 상태 검사 설정을 임의로 변경하지 않는다.

### 검증 결과 보고

- 변경 사항에 대한 로컬 검증 결과를 보고한다.
- CI 실행 결과를 확인할 수 있는 경우 성공 및 실패 여부를 보고한다.
- 검증하지 못한 항목과 실패 원인을 명시한다.
- 실제로 실행하지 않은 검증을 성공한 것으로 보고하지 않는다.

## Protected Branch Policy

- `main` 및 `develop`은 GitHub Rulesets에 의해 보호되는 브랜치이다.
- 보호 브랜치에 직접 Push하거나 직접 병합한 변경 사항을 Push하지 않는다.
- 코드 변경은 승인된 Feature 또는 작업 브랜치에서 수행한다.
- Pull Request 생성, 병합 및 원격 브랜치 삭제는 개발자의 명시적인 승인에 따라 수행한다.
- 모든 Pull Request는 CI Gate 검증을 통과해야 한다.
- CI 실패를 우회하기 위해 검사 규칙, 워크플로우 또는 GitHub Rulesets를 임의로 변경하지 않는다.
- Force Push, 보호 브랜치 삭제 및 우회 권한 사용을 금지한다.
- GitFlow Finish 기능을 사용하여 보호 브랜치에 직접 변경 사항을 반영하지 않는다.
- Release Please가 생성한 Pull Request를 임의로 병합하거나 종료하지 않는다.
- 릴리스 이후 main과 develop의 동기화는 Pull Request를 통해 수행한다.
- 상세 버전 및 브랜치 관리 정책은 `docs/VERSIONING.md`를 따른다.

## Python Package Distribution Policy

### 패키지 빌드

- Python 배포 패키지는 uv 및 Hatchling을 사용하여 빌드한다.
- Wheel 및 Source Distribution(sdist)을 배포 대상으로 관리한다.
- 패키지 빌드 설정은 `pyproject.toml`에서 관리한다.
- 실제 구현되지 않은 CLI 또는 MCP 서버 실행 진입점을 등록하지 않는다.

### 배포 파일 관리

- Wheel에는 실행에 필요한 Python 패키지 및 배포 메타데이터를 포함한다.
- sdist에는 소스 빌드 및 검증에 필요한 파일을 포함한다.
- 배포 대상 파일은 명시적인 포함 및 제외 정책으로 관리한다.
- 인증 정보, 환경 변수 파일, 가상 환경, 캐시, IDE 설정 및 AI 분석 결과물을 배포 패키지에 포함하지 않는다.
- `dist/`, `build/` 및 배포 검증용 가상 환경은 Git에 커밋하지 않는다.

### 패키지 검증

- 패키지 구성 변경 시 `uv build`를 실행하여 빌드를 검증한다.
- `twine check --strict dist/*`를 통해 배포 메타데이터를 검증한다.
- Wheel 및 sdist의 독립 가상 환경 설치를 검증한다.
- 설치된 패키지의 Import 및 버전 정보가 정상인지 확인한다.
- 검증하지 않은 결과를 성공으로 보고하지 않는다.

### 배포 권한

- 버전 정보는 Release Please의 관리 정책을 따른다.
- 개발자의 명시적인 승인 없이 GitHub Release 또는 외부 패키지 저장소에 배포하지 않는다.
- 실제 AI 에이전트 호출은 패키지 빌드 및 설치 검증 과정에서 수행하지 않는다.
