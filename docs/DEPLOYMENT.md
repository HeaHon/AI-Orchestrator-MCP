# 배포 및 CI/CD 정책

## 1. 문서 목적

본 문서는 AI-Orchestrator-MCP 프로젝트의 지속적 통합(CI), 지속적 전달(CD), 패키지 배포 및 릴리스 복구 정책을 정의한다.

다음 사항을 주요 목적으로 한다.

- 일관된 코드 품질 및 테스트 환경 유지
- 자동화된 Python 패키지 빌드 및 검증
- 버전 관리와 패키지 배포 자동화
- 배포 결과물의 무결성 보장
- 잘못된 패키지 및 버전의 배포 방지
- 배포 실패 시 안전한 복구 절차 제공
- 개발자와 AI 에이전트 간 동일한 배포 정책 유지

버전 관리, 브랜치 및 커밋 정책은 [VERSIONING.md](VERSIONING.md)를 따른다.

## 2. 배포 전략

본 프로젝트는 Continuous Delivery 방식을 사용한다.

코드 검사, 테스트, 패키지 빌드, 버전 관리 및 패키지 배포 과정은 자동화하되, 실제 릴리스 발행 여부는 개발자가 Release PR을 검토하고 병합하여 결정한다.

| 항목 | 정책 |
|---|---|
| CI/CD 플랫폼 | GitHub Actions |
| 버전 관리 | Release Please |
| 버전 체계 | Semantic Versioning |
| Python 기준 버전 | Python 3.12 |
| 의존성 관리 | uv |
| 패키지 빌드 | Hatchling |
| 패키지 검증 | Twine 및 자체 검증 스크립트 |
| 무결성 검증 | SHA-256 |
| 배포 대상 | GitHub Releases |
| 배포 형식 | Wheel 및 sdist |
| 인증 | GITHUB_TOKEN (CI/CD), GitHub App 설치 토큰 (Release Please/Sync Develop) |
| 릴리스 승인 | 개발자의 Release PR 병합 |

현재 배포 범위에는 PyPI, TestPyPI, Docker 이미지, 클라우드 서버 및 별도의 패키지 저장소 배포를 포함하지 않는다.

배포 대상의 추가 또는 변경은 별도의 설계 검토를 거쳐 결정한다.

## 3. CI/CD 구성 요소

| 도구 | 역할 |
|---|---|
| GitHub Actions | 자동화 워크플로우 실행 |
| GitHub Rulesets | 브랜치 보호 및 필수 검사 강제 |
| Release Please | 버전 계산, Release PR, Tag 및 Release 관리 |
| uv | Python 환경 및 의존성 관리 |
| Ruff | 정적 코드 검사 및 포맷 검사 |
| Pyright | 정적 타입 검사 |
| pytest | 단위 테스트 및 통합 테스트 |
| pytest-cov | 테스트 커버리지 측정 |
| Hatchling | Wheel 및 sdist 빌드 |
| Twine | 배포 패키지 메타데이터 검증 |
| verify_distribution.py | 배포 파일 구성 및 무결성 검증 |
| GitHub CLI | Release Assets 및 동기화 PR 관리 |
| GitHub App | 자동화 PR 및 릴리스 인증 |
| Branch Policy | PR 출발·대상 브랜치 및 Bot 검사 |
| Sync Develop | 릴리스 커밋의 develop 동기화 |

## 4. 전체 자동화 구조

```text
Feature Branch
      |
      v
Pull Request -> Develop
      |
      +-- CI Gate / Branch Policy 검사
      +-- Squash Merge
      |
      v
Pull Request -> Main
      |
      +-- CI Gate / Branch Policy 검사
      +-- Merge Commit
      |
      v
Release Please
      |
      +-- 커밋 분석
      +-- 다음 버전 계산
      +-- Release PR 생성 또는 갱신
      |
      v
개발자 Release PR 검토 및 병합
      |
      v
Release Please
      |
      +-- Git Tag 생성
      +-- GitHub Release 생성
      |
      v
Reusable CD Workflow
      |
      +-- 빌드 대상 검증
      +-- 패키지 빌드
      +-- 패키지 검증
      +-- 독립 설치 검증
      +-- 체크섬 생성
      +-- Artifact 업로드
      |
      v
Publish GitHub Release Assets
      |
      +-- Artifact 다운로드
      +-- 무결성 재검증
      +-- Release Assets 업로드
      +-- 원격 배포 파일 검증
      |
      v
배포 완료
      |
      v
Sync Develop (GitHub App)
      +-- 릴리스 SHA 검증 및 동기화 필요 여부 확인
      +-- Sync 브랜치 및 PR 생성 또는 재사용
      +-- Merge Commit Auto Merge 요청
      +-- Branch Policy / CI Gate 통과 후 병합
      v
Develop 동기화 완료 (실제 병합 확인)
```

## 5. GitHub Actions 워크플로우

### 5.1 CI Workflow

파일: `.github/workflows/ci.yml`

CI 워크플로우는 코드 품질, 테스트 및 패키지 빌드 가능 여부를 검증한다.

실행 조건:

- main 브랜치 Push
- develop 브랜치 Push
- main 대상 Pull Request
- develop 대상 Pull Request
- 수동 실행

주요 Job:

| Job | 역할 |
|---|---|
| Quality | Ruff, Formatter, Pyright 및 의존성 검사 |
| Test | Windows 및 Linux 단위·통합 테스트 |
| Build | Python 패키지 빌드 및 설치 검증 |
| CI Gate | 전체 필수 검사 결과 통합 |

CI Gate는 필수 검사 결과를 통합하며, 검사 실패 시 보호 브랜치 병합을 차단하는 기준으로 사용한다.

실제 외부 AI 에이전트를 호출하는 Live Test는 기본 CI 검사에 포함하지 않는다.

### 5.2 Release Please Workflow

파일: `.github/workflows/release-please.yml`

Release Please는 main 브랜치를 기준으로 릴리스 버전을 관리한다.

주요 역할:

- Conventional Commits 분석
- 다음 릴리스 버전 계산
- CHANGELOG.md 갱신
- 버전 관련 파일 갱신
- Release PR 생성 및 갱신
- Git Tag 생성
- GitHub Release 생성
- 실제 릴리스 생성 시 CD 워크플로우 호출

Release PR이 생성되거나 갱신되는 것만으로는 실제 패키지 배포가 실행되지 않는다.

Release PR 병합 이후 실제 릴리스가 생성되고 `release_created` 출력값이 `true`인 경우에만 자동 CD를 호출한다.

### 5.3 CD Workflow

파일: `.github/workflows/cd.yml`

CD 워크플로우는 Python 배포 패키지를 빌드하고 검증하며, 필요한 경우 GitHub Release에 업로드한다.

다음 두 가지 실행 방식을 지원한다.

- Release Please에서 `workflow_call`을 통한 자동 호출
- 개발자가 `workflow_dispatch`를 통한 수동 실행

CD 워크플로우는 다음 두 Job으로 구성된다.

| Job | 역할 | 권한 |
|---|---|---|
| build-package | 소스 검증, 패키지 빌드, 검증 및 Artifact 생성 | contents: read |
| publish-release | Release 검증 및 Assets 업로드 | contents: write |

패키지 빌드와 실제 배포 권한을 분리하여 최소 권한 원칙을 적용한다.

### 5.4 Branch Policy Workflow

파일: `.github/workflows/branch-policy.yml`

main/develop 대상 PR의 opened, synchronize, reopened, edited, ready_for_review 이벤트에서 실행한다. 동일 저장소 여부, 출발·대상 브랜치 및 자동화 PR 작성자를 검사한다. 권한은 `permissions: {}`이며 필수 검사 이름은 `Branch Policy`이다. 상세 허용 목록과 보안 한계는 VERSIONING.md를 따른다.

### 5.5 Sync Develop Workflow

파일: `.github/workflows/sync-develop.yml`

Release Please의 실제 릴리스 생성 및 CD 성공 후 `workflow_call`로 호출하는 구조이며 수동 `workflow_dispatch`도 지원한다. main에서 실행하고 `release_tag`(vX.Y.Z), `expected_commit_sha`(40자리 SHA)는 필수, `mode`는 `validate`(기본) 또는 `sync`이다.

| 모드 | 동작 |
|---|---|
| validate | 릴리스·커밋·동기화 필요 여부 및 로컬 병합 결과 검사, 원격 변경 없음 |
| sync | 검증 후 브랜치 Push, PR 생성/재사용 및 Auto Merge 요청 |

이미 릴리스 SHA가 develop의 조상이면 정상 생략한다. sync 모드는 저장소 Auto Merge 및 Merge Commit 허용 여부를 확인한다. 기존 PR 이력에서 종료되었거나 대상이 변경된 PR을 발견하면 중단한다. 기존 브랜치는 예상 병합 트리와 부모 커밋이 일치할 때만 재사용한다. 신규 Push는 빈 expected value의 `--force-with-lease`로 기존 브랜치 덮어쓰기를 방지한다.

PR의 작성자, 저장소, 대상, Head/Base SHA를 검증하고 `gh pr merge --auto --merge --match-head-commit`으로 요청한다. `enabled`는 대기 상태, `merged`는 즉시 병합된 상태다. Outputs는 `sync_required`, `sync_branch`, `release_sha`, `pr_number`, `pr_url`, `auto_merge_status`이며 실패 시에도 가능한 범위에서 Summary를 출력한다.

동시 실행 그룹은 `sync-develop`, `cancel-in-progress: false`이다. 이는 모든 대기 실행을 보존하는 FIFO 큐가 아니며, Auto Merge 대기 기간까지 잠그지 않는다. 연속 릴리스는 실제 develop 이력과 PR 상태를 확인한다.

## 6. CD 실행 모드

### 6.1 Validate Mode

패키지를 빌드하고 검증하지만 GitHub Release에는 업로드하지 않는다.

주요 용도:

- 개발 중 패키지 구성 검증
- 배포 환경 변경 검증
- 의존성 및 빌드 설정 검증
- 특정 브랜치 또는 커밋의 배포 가능 여부 확인

### 6.2 Release Mode

패키지를 빌드하고 검증한 후 기존 GitHub Release에 Assets를 업로드한다.

다음 조건을 충족해야 한다.

- main 브랜치의 워크플로우에서 실행
- 유효한 릴리스 버전 Tag 사용
- Git Tag가 가리키는 Commit 확인
- 패키지 버전과 Tag 버전 일치
- Expected Commit SHA가 제공된 경우 실제 Commit SHA와 일치
- 해당 GitHub Release 존재
- Draft 또는 Prerelease가 아닌 정상 Release
- 모든 패키지 검증 통과

CD 워크플로우는 새로운 Git Tag 또는 GitHub Release를 직접 생성하지 않는다.

## 7. CD 입력 인터페이스

| 입력 | 필수 여부 | 설명 |
|---|---|---|
| ref | 필수 | 빌드 대상 Git Branch, Tag 또는 Commit SHA |
| mode | 실행 방식에 따름 | validate 또는 release |
| expected_commit_sha | 선택 | 예상 빌드 대상 Commit SHA |

자동 릴리스에서는 Release Please가 생성한 Tag와 Commit SHA를 CD에 전달한다.

수동 실행 시 Expected Commit SHA는 선택 사항이지만, 릴리스 복구 작업에서는 실제 릴리스 Commit SHA를 명시하는 것을 권장한다.

## 8. 인증 및 권한 정책

| 실행 영역 | 인증 | 권한 정책 |
|---|---|---|
| CI / CD Build | GITHUB_TOKEN | contents: read |
| CD Publish | GITHUB_TOKEN | contents: write |
| Branch Policy | 별도 토큰 없음 | permissions: {} |
| Release Please | GitHub App 설치 토큰 | Contents, Pull requests, Issues 쓰기 |
| Sync Develop validate | GitHub App 설치 토큰 | Contents, Pull requests 읽기 |
| Sync Develop sync | GitHub App 설치 토큰 | Contents, Pull requests 쓰기 |

Reusable Workflow의 GITHUB_TOKEN 권한은 호출자가 허용한 범위를 넘지 않는다. App 설치 토큰은 별도 인증이며 발급 시 작업별 권한을 제한한다. PAT는 사용하지 않는다.

### 8.1 GitHub App 설정

| 저장소 설정 | 이름 | 용도 |
|---|---|---|
| Actions Variable | `DEV_AUTOMATION_APP_ID` | App ID |
| Actions Variable | `DEV_AUTOMATION_BOT_LOGIN` | 실제 App Bot 로그인 이름 |
| Actions Secret | `DEV_AUTOMATION_PRIVATE_KEY` | PEM 개인 키 |

App은 필요한 저장소에만 설치하고 Contents/Pull requests/Issues 권한을 승인된 범위에서 부여한다. Metadata 읽기는 기본 권한이다. 워크플로우 파일 변경을 포함하는 Push는 추가 Workflows 권한이 필요할 수 있으므로 실제 오류와 권한 요구를 확인한 후 승인받는다. 보호 브랜치 우회 권한은 부여하지 않는다.

Sync Develop은 `actions/create-github-app-token@v2`로 설치 토큰을 발급한다. 개인 키와 토큰을 로그, 문서, Git에 기록하지 않는다. 같은 App의 개인 키는 해당 App의 다른 설치에도 접근할 수 있으므로 Sandbox와 운영 환경은 별도 App/키로 격리하는 것을 권장한다. 키 노출 시 폐기·교체하고 영향 범위를 확인한다.

### 8.2 저장소 병합 설정

Allow merge commits, Allow squash merging, Allow auto-merge를 활성화하고 Rebase Merge는 비활성화하는 정책이다. main은 Merge Commit만, develop은 Merge/Squash를 허용하며 CI Gate와 Branch Policy 및 최신 브랜치 조건을 요구한다. Auto Merge 설정은 저장소 전체에 적용되지만 자동화 요청은 Sync PR에만 한정한다. 실제 원격 설정은 별도로 확인한다.

선택적 Protect Sync Branches Ruleset은 `sync/*` 강제 Push 방지용이다. 일반 Push나 삭제까지 차단하지 않으므로 App 전용 수정 권한을 보장하지 않는다. `--match-head-commit`도 요청 시점 검사이며 이후 변경을 영구적으로 제한하지 않는다.

## 9. Python 패키지 구성

### 9.1 Wheel

Wheel은 Python 패키지 설치를 위한 배포 형식이다.

파일 이름:

```text
ai_orchestrator_mcp-{version}-py3-none-any.whl
```

주요 포함 대상:

- orchestrator Python 패키지
- Python 패키지 메타데이터
- 라이선스 파일

개발용 테스트, GitHub Actions 설정, AI 지침서 및 개발 환경 파일은 Wheel에 포함하지 않는다.

### 9.2 Source Distribution

sdist는 Python 소스 기반 빌드 및 설치를 위한 배포 형식이다.

파일 이름:

```text
ai_orchestrator_mcp-{version}.tar.gz
```

주요 포함 대상:

- Python 패키지 소스 코드
- 패키지 빌드 설정
- 프로젝트 메타데이터
- 라이선스
- 버전 관리 관련 파일
- 배포 대상으로 지정된 테스트 및 예제

정확한 포함 범위는 `pyproject.toml`의 Hatchling sdist 설정을 기준으로 한다.

sdist에 테스트 코드를 포함하는 경우 해당 테스트가 요구하는 프로젝트 내부 모듈의 포함 여부도 검토해야 한다.

### 9.3 GitHub Source Code Archive

GitHub는 Release Tag를 기준으로 다음 소스 코드 아카이브를 자동 제공한다.

- Source code (zip)
- Source code (tar.gz)

해당 파일은 Python sdist와 별개의 저장소 소스 코드 스냅샷이다.

프로젝트의 연구 및 오픈소스 기여 목적을 고려하여 현재는 저장소 소스 코드 아카이브의 기본 구성을 유지한다.

### 9.4 배포 제외 대상

Python 배포 패키지에는 배포 형식별 허용 범위를 벗어난 개발 환경 파일이 포함되어서는 안 된다.

주요 제외 대상:

- 가상 환경
- Python 캐시 및 임시 파일
- 테스트 결과 및 커버리지 파일
- Git 저장소 내부 데이터
- IDE 환경 설정
- 환경 변수 및 인증 정보
- Live Test
- GitHub Actions 설정
- AI 에이전트 지침서
- 기타 배포와 무관한 개발용 파일

민감한 정보는 배포 패키지 제외 설정에만 의존하지 않고 Git 저장소에 추적되지 않도록 관리한다.

## 10. 배포 패키지 검증

CD 워크플로우는 배포 전에 다음 검사를 수행한다.

| 검사 | 검증 내용 |
|---|---|
| 입력 검증 | 실행 모드 및 Git Ref 형식 |
| 소스 검증 | 실제 빌드 대상 Commit SHA |
| 의존성 검증 | uv.lock 일관성 |
| 버전 검증 | 프로젝트 버전 관련 파일 일치 |
| 패키지 빌드 | Wheel 및 sdist 생성 |
| 메타데이터 검증 | Twine strict 검사 |
| 파일 검증 | 패키지 이름 및 파일 개수 |
| 내부 구성 검증 | 필수 파일 및 금지 파일 검사 |
| Wheel 설치 검증 | 독립 환경 설치 및 Import |
| sdist 설치 검증 | 독립 환경 빌드 및 설치 |
| 무결성 검증 | SHA-256 체크섬 생성 및 검사 |

자체 패키지 검증 스크립트는 다음 경로에서 관리한다.

```text
scripts/verify_distribution.py
```

검증 스크립트는 배포 패키지의 구성과 무결성을 확인하기 위한 도구이며, 모든 보안 취약점을 탐지하는 종합 보안 검사 도구는 아니다.

필수 검사에 실패한 패키지는 배포하지 않는다.

## 11. 배포 결과물

정상적인 GitHub Release에는 다음 세 개의 CD 생성 파일이 포함된다.

```text
ai_orchestrator_mcp-{version}-py3-none-any.whl
ai_orchestrator_mcp-{version}.tar.gz
SHA256SUMS.txt
```

GitHub가 자동 생성하는 소스 코드 아카이브는 별도로 제공된다.

Release Please가 GitHub Release를 먼저 생성하고 CD가 이후 Assets를 업로드하므로, 배포가 완료되기 전에는 Release에 Python 패키지가 존재하지 않을 수 있다.

따라서 Release의 존재만으로 배포 완료를 판단하지 않는다.

CD Publish Job의 성공 여부와 실제 Assets의 무결성 검증 결과를 확인해야 한다.

## 12. Artifact 관리

패키지 빌드 및 검증이 완료된 결과물은 GitHub Actions Artifact로 보관한다.

Artifact 이름은 다음 형식을 사용한다.

```text
distribution-{version}-{commit_sha}-{run_id}-{run_attempt}
```

Artifact에는 다음 파일을 포함한다.

- Wheel
- sdist
- SHA256SUMS.txt

Artifact의 기본 보존 기간은 14일이다.

Workflow Run ID와 Run Attempt를 포함하여 전체 워크플로우 재실행 시 발생할 수 있는 Artifact 이름 충돌을 방지한다.

배포 실패 시에는 가능한 한 기존에 검증된 Artifact를 재사용한다.

## 13. 배포 파일 보호 정책

Release Assets는 다음 정책에 따라 관리한다.

| 기존 파일 상태 | 처리 방식 |
|---|---|
| 파일 없음 | 신규 업로드 |
| 동일 이름 및 동일 내용 | 검증 후 업로드 생략 |
| 동일 이름 및 다른 내용 | 배포 중단 |
| 일부 파일만 존재 | 기존 파일 검증 후 누락 파일 업로드 |

기존 Release Assets를 자동으로 삭제하거나 덮어쓰지 않는다.

GitHub CLI의 `--clobber` 옵션을 사용하지 않는다.

업로드 전 기존 파일을 검사하고, 업로드 완료 후 원격 파일을 다시 다운로드하여 원본과 비교한다.

이미 발행된 패키지에 결함이 존재하는 경우 기존 버전을 수정하는 것보다 새로운 수정 버전을 릴리스하는 것을 기본 원칙으로 한다.

## 14. 로컬 사전 검증

프로젝트 루트에서 다음 명령어를 실행한다.

```powershell
uv sync --locked
uv lock --check

uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked pyright

uv run --locked pytest -v
```

패키지 빌드 및 검증이 필요한 경우 다음 명령어를 추가 실행한다.

```powershell
uv build

uv run --locked twine check --strict dist/*.whl dist/*.tar.gz
```

현재 프로젝트 버전을 읽어 자체 배포 검증을 수행한다.

```powershell
$version = (Get-Content version.txt -Raw).Trim()

uv run --locked python -m scripts.verify_distribution --dist dist --version $version
```

빌드 전에 dist 디렉터리에 다른 버전의 패키지가 남아 있는지 확인한다.

워크플로우 파일을 수정한 경우 actionlint를 사용한 검사를 권장한다.

```powershell
actionlint
```

## 15. 릴리스 절차

정상적인 릴리스는 다음 순서로 진행한다.

1. Feature Branch에서 기능 개발 및 검증
2. Develop 대상 Pull Request 생성
3. CI Gate 및 Branch Policy 통과 후 Squash Merge
4. Main 대상 Pull Request 생성
5. CI Gate 및 Branch Policy 통과 후 Merge Commit
6. Release Please 실행 결과 확인
7. Release PR의 버전 및 변경 이력 검토
8. Release PR의 CI Gate 및 Branch Policy 결과 확인
9. 개발자의 Release PR 병합
10. Release Please의 Git Tag 및 GitHub Release 생성
11. CD 자동 실행 및 패키지 검증
12. Release Assets 업로드 결과 확인
13. 최종 배포 무결성 확인
14. CD 성공 후 Sync Develop 자동 호출 및 PR/Auto Merge 요청
15. 필수 검사 통과와 실제 Merge Commit 병합 확인
16. 릴리스 SHA의 develop 포함 여부 및 버전 파일 확인

버전 관리 및 브랜치 동기화는 VERSIONING.md의 정책을 따른다.

## 16. 수동 CD 실행

### 16.1 Validate Mode

GitHub Actions에서 CD 워크플로우를 선택하고 Run workflow를 실행한다.

| 항목 | 입력값 예시 |
|---|---|
| Use workflow from | main |
| ref | develop |
| mode | validate |
| expected_commit_sha | 공란 또는 대상 Commit SHA |

Validate Mode에서는 GitHub Release 및 Release Assets를 변경하지 않는다.

### 16.2 Release Mode

이미 생성된 GitHub Release의 배포 복구 또는 재검증을 위해 사용한다.

| 항목 | 입력값 예시 |
|---|---|
| Use workflow from | main |
| ref | v0.1.0 |
| mode | release |
| expected_commit_sha | 실제 릴리스 Commit SHA |

위 버전은 실행 방법을 설명하기 위한 예시이며, 실제 실행 시에는 존재하는 릴리스 Tag를 사용한다.

수동 Release Mode 실행은 개발자의 승인하에 진행한다.

### 16.3 수동 Sync Develop 실행

CD 복구 후 자동 동기화가 누락되었을 때 개발자 승인하에 실행한다. 먼저 Release Assets의 배포 및 무결성 검증을 완료한다. 수동 Sync는 CD 성공 자체를 검증하지 않는다.

```powershell
git fetch origin --tags
git rev-parse "v0.1.0^{commit}"
```

| 항목 | 입력값 예시 |
|---|---|
| Use workflow from | main |
| release_tag | v0.1.0 |
| expected_commit_sha | 위 명령의 실제 40자리 SHA |
| mode | validate 또는 sync |

예시 태그는 실제 릴리스 태그로 바꾼다. validate로 먼저 확인할 수 있으며 sync 실행은 원격 변경을 수반한다.

## 17. 배포 완료 기준

다음 조건을 모두 충족해야 정상적인 배포 완료로 판단한다.

- Release Please 실행 성공
- Git Tag 및 GitHub Release 생성 확인
- 릴리스 버전과 패키지 버전 일치
- 빌드 대상 Commit SHA 검증 성공
- 패키지 빌드 및 메타데이터 검사 성공
- 배포 패키지 내부 구성 검사 성공
- Wheel 및 sdist 독립 설치 검증 성공
- SHA-256 무결성 검사 성공
- Release Assets 업로드 또는 기존 파일 검증 성공
- 원격 배포 파일 최종 검증 성공

배포 완료와 동기화 완료는 별도로 판단한다. 동기화 완료는 실제 PR 병합(또는 이미 반영된 릴리스)과 다음 명령의 종료 코드 0으로 확인한다.

```powershell
git fetch origin --prune --tags
git merge-base --is-ancestor "v0.1.0^{commit}" origin/develop
$LASTEXITCODE
```

버전 파일과 CHANGELOG도 확인한다. Auto Merge가 enabled인 것만으로 완료 처리하지 않는다.

## 18. 실패 및 복구 정책

### 18.1 기본 원칙

- 검증 실패를 무시하지 않는다.
- 실패 원인을 확인하기 전에 반복적으로 배포하지 않는다.
- 기존 릴리스 및 배포 파일을 임의로 변경하지 않는다.
- 가능한 경우 기존 검증 Artifact를 재사용한다.
- 복구 이후 최종 무결성을 다시 검증한다.

### 18.2 실패 유형별 대응

| 실패 유형 | 대응 방법 |
|---|---|
| 잘못된 Git Ref | 입력값 확인 및 수정 |
| Commit SHA 불일치 | Tag 및 실제 Commit 확인 |
| 버전 불일치 | 버전 관리 파일 및 Release 확인 |
| 의존성 설치 실패 | Lock 파일 및 네트워크 상태 확인 |
| 패키지 빌드 실패 | 빌드 설정 및 소스 코드 검토 |
| 패키지 검증 실패 | 배포 구성 및 검증 로그 확인 |
| Artifact 다운로드 실패 | Artifact 이름 및 보존 기간 확인 |
| GitHub API 일시 오류 | 실패 Job 재실행 검토 |
| 부분적인 Assets 업로드 | 기존 Artifact 기반 복구 |
| 기존 Assets 내용 충돌 | 자동 복구 중단 및 개발자 판단 |
| 업로드 후 무결성 불일치 | 원격 파일과 검증 원본 비교 |

### 18.3 복구 우선순위

1. 실패한 Job만 재실행
2. 필요한 경우 전체 워크플로우 재실행
3. 기존 Tag를 대상으로 CD 수동 실행
4. 개발자의 승인에 따른 수동 복구

실패 Job 재실행 시 기존 Artifact 및 Job Outputs를 사용할 수 있는지 확인해야 한다.

전체 재실행 또는 수동 CD 실행은 패키지를 다시 빌드할 수 있으므로 기존 배포 파일과 해시가 달라질 가능성이 있다.

현재 배포 정책은 동일 소스에 대한 완전한 재현 가능 빌드를 보장하지 않는다.

기존 파일과 재빌드 파일이 다를 경우 자동 덮어쓰지 않고 원인을 조사한다.

### 18.4 Release Please 재실행 주의 사항

이미 GitHub Release가 생성된 경우 Release Please를 재실행하더라도 `release_created` 출력값이 다시 `true`가 되지 않을 수 있다.

따라서 Release Please 재실행을 일반적인 CD 복구 방법으로 사용하지 않는다.

### 18.5 Immutable Releases

현재 배포 구조는 Release 생성 이후 CD가 Assets를 추가하는 방식이다.

GitHub의 Immutable Releases 설정은 이러한 배포 방식과 충돌할 수 있으므로 활성화 전에 호환성을 검토해야 한다.

불변 릴리스 정책을 도입할 경우 Draft Release 기반 배포 등 전체 릴리스 절차의 변경을 검토한다.

### 18.6 Sync Develop 실패 및 복구

| 상황 | 대응 |
|---|---|
| CD 실패 | 기존 Artifact 기반 배포 복구 후 수동 Sync 검토 |
| 병합 충돌 | 자동 merge abort, 개발자가 직접 충돌 해결 |
| 오래된 Sync 브랜치 / develop 변경 | 자동 갱신·Force Push 없이 중단, 수동 복구 |
| 기존 브랜치 트리 또는 부모 불일치 | 중단하고 임의 변경 조사 |
| 종료된 PR / 대상 변경 | 자동 재생성 금지, 개발자 판단 |
| Auto Merge 또는 필수 검사 실패 | 설정과 로그 확인, 우회 금지 |
| 이미 동기화된 릴리스 | 정상 생략 |

실패 시 Summary와 실제 PR 상태를 확인한다. 기존 Auto Merge 요청은 워크플로우 실패만으로 해제되지 않을 수 있으므로 복구 전에 개발자가 필요시 해제한다. 기존 PR과 브랜치를 무단 삭제하지 않는다.

충돌 또는 오래된 브랜치 복구 예시:

```powershell
git fetch origin --tags
git switch develop
git pull --ff-only origin develop
git switch -c feature/release-sync-recovery
git merge --no-ff "v0.1.0^{commit}"
```

충돌을 직접 해결하고 진행 중인 개발 변경과 릴리스 버전 정보를 보존한다. 승인 후 PR을 생성하고 필수 검사 통과 후 반드시 Merge Commit으로 develop에 병합한다. Squash/Rebase는 릴리스 조상 이력을 보존하지 못할 수 있다. 이미 더 최신 릴리스가 반영되었는지도 확인한다.

동기화 브랜치는 자동 삭제하지 않는다. 릴리스 SHA가 develop에 포함되고 PR이 병합되었으며 추가 작업이 없음을 확인한 뒤 승인받아 `git push origin --delete sync/release-v0.1.0`으로 정리할 수 있다. 저장소 전체 자동 브랜치 삭제 설정은 변경하지 않는다.

## 19. 배포 테스트 환경

실제 릴리스 생성 및 실패 복구 검증은 운영 저장소와 분리된 Sandbox 저장소에서 수행할 수 있다.

9-9 단계의 Sandbox 통합 테스트는 비공개 저장소 기능 제한으로 생략한다. 9-8 전달본의 YAML/Bash 정적 검사와 실제 GitHub 인증·PR 생성·자동 병합 검증은 별개다. 원격 통합 검증은 완료로 기록하지 않으며 첫 정식 릴리스에서 확인한다.

향후 환경이 허용될 때 검증할 대상:

- Release PR 생성
- Git Tag 및 GitHub Release 생성
- Release Please와 CD 자동 연동
- 실제 Release Assets 업로드
- 배포 패키지 설치
- 중복 배포 방지
- 부분 배포 복구
- 기존 파일 충돌 감지
- 실패 Job 재실행
- GitHub App 인증, Branch Policy, Sync PR 자동 생성 및 Auto Merge
- 충돌, 오래된 브랜치, 중복 PR 및 수동 종료 처리

운영 저장소의 버전 이력을 테스트 목적으로 변경하지 않는다.

Sandbox 전용 코드, 테스트용 버전 및 의도적으로 변조된 파일은 운영 저장소에 반영하지 않는다.

검증 결과는 실제 실행 로그를 기준으로 판단하며, 실행하지 않은 테스트를 성공으로 기록하지 않는다.

## 20. 사용자 패키지 설치 및 검증

GitHub Release에서 Wheel 또는 sdist를 다운로드한 후 독립된 Python 환경에 설치할 수 있다.

Wheel 설치 예시:

```powershell
uv venv --python 3.12 .venv

uv pip install --python .venv/Scripts/python.exe ./ai_orchestrator_mcp-0.1.0-py3-none-any.whl
```

sdist 설치 예시:

```powershell
uv pip install --python .venv/Scripts/python.exe ./ai_orchestrator_mcp-0.1.0.tar.gz
```

실제 설치 시에는 다운로드한 릴리스 버전에 맞는 파일 이름을 사용한다.

다운로드한 패키지의 무결성은 SHA256SUMS.txt와 비교하여 확인한다.

```powershell
Get-Content SHA256SUMS.txt

Get-FileHash *.whl -Algorithm SHA256

Get-FileHash *.tar.gz -Algorithm SHA256
```

## 21. 향후 개선 사항

프로젝트 규모 및 배포 요구 사항에 따라 다음 항목을 검토할 수 있다.

- 재현 가능한 패키지 빌드
- PyPI 및 TestPyPI 배포
- OIDC 기반 Trusted Publishing
- 패키지 서명 및 Provenance Attestation
- SBOM 생성
- 의존성 취약점 검사
- GitHub Actions 보안 강화
- 배포 환경 승인 정책
- Immutable Releases 지원
- 장기 배포 Artifact 보존 정책
- Sync 브랜치 수정 권한 격리 및 안전한 자동 갱신
- 연속 릴리스 동기화 큐 및 자동 병합 상태 추적

위 항목은 향후 개선 대상으로 관리하며 현재 배포 환경에 구현된 기능으로 간주하지 않는다.

## 22. 관련 문서

- [프로젝트 README](../README.md)
- [버전 관리 정책](VERSIONING.md)
- [AI 에이전트 공통 지침](../AGENTS.md)
