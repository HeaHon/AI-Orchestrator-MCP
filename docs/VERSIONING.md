# AI-Orchestrator-MCP 버전 관리 및 릴리스 정책

이 문서는 AI-Orchestrator-MCP의 버전 관리 및 릴리스 정책 기준이다. 팀원과 AI 에이전트는 이 기준에 따라 변경을 기록하고, 개발자는 제안된 버전과 포함 범위를 검토한다.

- **기록 기준일** · 2026-12-11 (초기 정책), 2026-12-17 (9-10 정책 갱신)
- **설정 상태** · CI/CD, Release Please, Branch Policy 및 자동 동기화 정책을 정의한다. GitHub에서 실행된 결과와 원격 릴리스 이력은 별도로 확인한다. [기본 CI](../.github/workflows/ci.yml), [Release Please 워크플로](../.github/workflows/release-please.yml)
- **초기 버전** · `0.0.0`은 매니페스트에 설정한 초기 기준 버전이며, 첫 기능 릴리스의 목표 버전은 `0.1.0`이다. [Release Please 매니페스트](../.release-please-manifest.json)

## 1. 버전과 태그

버전 문자열은 SemVer 2.0.0의 `MAJOR.MINOR.PATCH` 형식을 따른다. Git 태그에는 `v`를 붙인다. 예를 들어 버전 파일에는 `0.1.0`을, Git 태그에는 `v0.1.0`을 사용한다. `0.0.0`은 계산의 시작점이므로 그 자체를 발행할 필요는 없다. 변경 이력은 `CHANGELOG.md`에 기록한다. [Semantic Versioning 2.0.0](https://semver.org/lang/ko/)

| 구분 | 증가 기준 |
| --- | --- |
| MAJOR | `1.0.0` 이후 공개 API에 하위 호환성이 깨지는 변경이 포함될 때 |
| MINOR | 하위 호환성을 유지하면서 기능을 추가할 때. 프로젝트의 `0.x.x` 개발 기간에는 호환성이 깨지는 변경도 MINOR로 처리한다. |
| PATCH | 하위 호환성을 유지하면서 버그를 수정하거나 성능을 개선할 때 |

`0.x.x`는 초기 개발 기간이다. `1.0.0`은 안정적인 공개 API를 처음 명시하는 릴리스로 정하며 개발자가 전환을 승인한다. 일반 릴리스에서는 직전 릴리스 이후 포함된 변경 중 가장 큰 증가 수준을 한 번 적용한다. 예를 들어 `0.1.0` 이후 `fix`만 포함하면 `0.1.1`, `feat`와 `fix`가 함께 포함되면 `0.2.0`, 호환성이 깨지는 변경이 포함되면 초기 개발 정책에 따라 `0.2.0`을 예상한다.

**실제 자동 계산값은 달라질 수 있다.** 기존 태그와 릴리스 이력, 기준 커밋과 버전, Release Please의 릴리스 유형과 버전 전략, 인식한 커밋에 따라 결과가 달라진다. 첫 릴리스 승인 전에 기존 태그의 이름과 대상 커밋, 연결된 GitHub Release를 확인한다. 첫 릴리스 PR에서 제안 버전과 포함 커밋을 검토하고, 태그가 `v` 접두사만 사용하는 형식인지 확인한다. `0.x.x`에서 호환성이 깨지는 변경을 MINOR로 계산하는지도 검증한다. [Release Please 매니페스트 문서](https://github.com/googleapis/release-please/blob/main/docs/manifest-releaser.md)

## 2. Python 패키지 버전 관리

Python 패키지의 버전은 Release Please를 통해 프로젝트 버전과 동기화한다.

### 자동 관리 대상

| 파일 | 관리 대상 |
|---|---|
| `.release-please-manifest.json` | 릴리스 버전 |
| `version.txt` | 프로젝트 버전 |
| `pyproject.toml` | Python 패키지 버전 |
| `uv.lock` | 프로젝트 자체 패키지 버전 |
| `CHANGELOG.md` | 릴리스 변경 이력 |

### 관리 규칙

- 모든 프로젝트 버전은 Semantic Versioning을 따른다.
- 개발자 및 AI 에이전트는 버전 증가를 목적으로 버전 필드를 임의로 수정하지 않는다.
- Release Please는 `extra-files` 설정을 통해 Python 패키지 버전을 동기화한다.
- 일반적인 의존성 변경은 `uv add`, `uv remove`, `uv sync`, `uv lock` 등의 명령어를 사용한다.
- `uv.lock`은 Git에서 추적하며 일반 개발 작업에서 직접 편집하지 않는다.
- Release PR 병합 전 모든 버전 관리 파일의 버전 일치 여부와 Lock 파일 유효성을 검증한다.
- 버전 불일치 또는 Lock 파일 검증 실패가 발생하면 문제를 해결하기 전까지 Release PR을 병합하지 않는다.

## 3. Conventional Commits

커밋 제목은 `type(scope): description`으로 작성한다. `scope`는 선택 사항이므로 생략하면 `type: description`이 된다. 제목의 설명은 한국어로 작성할 수 있다. 본문과 꼬리말은 필요할 때 작성하고 각 부분을 빈 줄로 구분한다. 어떤 유형이든 하위 호환성이 깨지는 변경에는 제목의 `!` 또는 `BREAKING CHANGE:` 꼬리말을 사용한다. 영향 범위와 마이그레이션 방법도 함께 기록한다. [Conventional Commits 1.0.0](https://www.conventionalcommits.org/ko/v1.0.0/)

| 유형 | 용도 | 프로젝트의 버전 증가 기준 |
| --- | --- | --- |
| `feat` | 기능 추가 | MINOR |
| `fix` | 버그 수정 | PATCH |
| `perf` | 성능 개선 | PATCH |
| `refactor` | 동작을 유지하는 코드 구조 개선 | 없음 |
| `docs` | 문서 변경 | 없음 |
| `style` | 코드 서식과 스타일 정리 | 없음 |
| `test` | 테스트 추가 또는 수정 | 없음 |
| `build` | 빌드 시스템과 의존성 변경 | 없음 |
| `ci` | CI 워크플로우 변경 | 없음 |
| `chore` | 기타 유지보수 | 없음 |
| `revert` | 이전 변경 되돌리기 | 되돌리기가 현재 공개 동작에 미치는 영향에 따라 개발자가 판단 |
| `!` 또는 `BREAKING CHANGE:` | 모든 유형에 적용할 수 있는 호환성 변경 표시 | `0.x.x`에서는 MINOR, `1.0.0` 이후에는 MAJOR |

이 표는 팀의 분류 기준이다. 자동화 검증 시 선택한 릴리스 유형에서 `perf` 단독 변경이 PATCH 릴리스 PR을 만드는지, 문서·유지보수 변경만 있을 때 의도대로 동작하는지 확인한다. [Release Please의 릴리스 PR 생성 조건](https://github.com/googleapis/release-please#release-please-bot-does-not-create-a-release-pr-why)

**Scope 예시** · `mcp`(MCP 서버·프로토콜), `agent`(AI 에이전트), `orchestrator`(작업 오케스트레이션), `router`(작업 분배·라우팅), `context`(컨텍스트), `memory`(메모리), `config`(환경·설정), `workflow`(작업 흐름), `release`(버전·릴리스), `deps`(외부 의존성). 프로젝트 구조에 맞춰 필요한 범위를 선택하거나 추가한다.

```text
feat(mcp): MCP 서버 초기 구조 구현
fix(router): 작업 분배 시 잘못된 에이전트 선택 오류 수정
perf(memory): 메모리 조회 성능 개선
refactor(context): 컨텍스트 관리 구조 개선
ci(release): Release Please 워크플로우 추가
docs: 버전 관리 정책 문서화
```

```text
feat(config)!: 에이전트 설정 키를 workers로 변경

BREAKING CHANGE: 기존 agents 설정 키를 workers로 바꿔야 한다.
```

## 4. GitFlow와 Release Please의 역할

| 브랜치 | 운영 방식 |
| --- | --- |
| `feature/*` | `develop`에서 분기해 기능을 구현하고 `develop`으로 PR을 연다. |
| `develop` | 기능 변경을 통합한다. 릴리스할 변경은 `main`으로 PR을 연다. |
| `release/*` | 필요할 때 `develop`에서 분기해 릴리스 후보를 안정화한다. `develop`으로 PR을 열어 통합하며 `main`으로 직접 PR을 열지 않는다. |
| `hotfix/*` | 긴급 수정은 `main`에서 분기해 `main`으로 PR을 연다. 수정 내용은 `develop`에도 동기화한다. |
| `sync/release-vX.Y.Z` | GitHub App이 릴리스 커밋을 develop에 통합하기 위해 생성하는 전용 브랜치다. |
| `main` | 릴리스 대상 브랜치다. 개발 변경을 반영하고 Release Please가 생성한 릴리스 PR을 병합한다. |

GitFlow는 브랜치와 변경사항의 통합을 관리한다. `develop → main`에는 **Merge Commit**을 사용해 개별 Conventional Commits를 보존한다. GitHub PR에서는 **Create a merge commit**을 선택한다. Fork 클라이언트의 GitFlow를 사용할 때는 태그를 자동 생성하는 `Release Finish`와 `Hotfix Finish` 동작을 피하고 PR로 병합한다. [GitFlow 원문](https://nvie.com/posts/a-successful-git-branching-model/), [GitHub PR 병합 방식](https://docs.github.com/en/pull-requests/reference/pull-request-merges)

Release Please는 `main`의 커밋을 분석해 버전을 제안하고, 릴리스 PR에 버전 파일과 `CHANGELOG.md` 변경을 담는다. 개발자가 릴리스 PR을 승인하고 병합하면 Release Please가 Git 태그와 GitHub Release를 생성한다. 일반 릴리스의 버전 계산과 태그·GitHub Release 생성은 Release Please로 일원화한다. `release/*`는 릴리스 후보를 안정화하는 브랜치이며, Release Please의 릴리스 PR은 버전 및 변경 이력을 `main`에 반영하는 PR이다. [Release Please 공식 문서](https://github.com/googleapis/release-please#whats-a-release-pr)

## 5. 브랜치 보호 및 병합 정책

### 보호 브랜치

GitHub Rulesets를 사용하여 `main` 및 `develop` 브랜치를 보호한다.

- Protect Main: main 브랜치 보호
- Protect Develop: develop 브랜치 보호

### 공통 보호 규칙

- 보호 브랜치에 대한 직접 Push를 금지한다.
- 모든 변경 사항은 Pull Request를 통해 병합한다.
- CI Gate와 Branch Policy 상태 검사를 필수로 통과해야 한다.
- 병합 대상 브랜치의 최신 변경 사항을 반영하여 검증한다.
- Force Push 및 보호 브랜치 삭제를 금지한다.
- 해결되지 않은 리뷰 대화가 있는 경우 병합하지 않는다.
- 관리자 및 AI 에이전트에 별도의 우회 권한을 부여하지 않는다.
- 개인 연구 프로젝트 단계에서는 필수 리뷰 승인 수를 0으로 유지한다.

### 브랜치 병합 정책

| 출발 브랜치 | 대상 | 병합 방식 및 조건 |
|---|---|---|
| `develop` | `main` | 수동 Merge Commit |
| `hotfix/*` | `main` | 수동 Merge Commit |
| Release Please 전용 브랜치 | `main` | 허용된 Bot 작성자, 개발자 수동 Merge Commit |
| `feature/*`, `release/*`, `hotfix/*` | `develop` | 수동 Squash 또는 Merge Commit |
| `main` | `develop` | 수동 Merge Commit (복구 등) |
| `sync/release-vX.Y.Z` | `develop` | 등록된 App Bot 작성자, Merge Commit 자동 병합 요청 |

그 외 조합과 외부 저장소 PR은 Branch Policy에서 차단한다. Release Please 브랜치는 `release-please--branches--main` 또는 `release-please--branches--main--components--AI-Orchestrator-MCP`이며 작성자는 기존 `github-actions[bot]` 또는 `DEV_AUTOMATION_BOT_LOGIN`이다. Sync PR은 등록된 App Bot만 허용한다.

Branch Policy는 PR의 병합 가능 여부를 검사하며 PR 생성 자체를 금지하지 않는다. `pull_request` 기반 검사이므로 PR에서 검사 코드를 변경할 수 있고 작성자 검사는 모든 커밋의 작성자를 보증하지 않는다. 신뢰된 개발자 중심의 운영 정책이다.

Squash Merge의 최종 메시지는 Conventional Commits를 따른다. 릴리스 이력을 보존해야 하는 동기화 및 복구 PR에는 Squash/Rebase를 사용하지 않는다. GitFlow Finish로 보호 브랜치에 직접 Push하지 않는다.

### Release Please 연동

- Release Please는 main에서 GitHub App 설치 토큰으로 실행한다. 기존 Bot PR은 전환 호환성을 위해 허용한다.
- Release PR은 Branch Policy와 CI Gate를 통과한 후 개발자가 직접 병합한다.
- 실제 릴리스 생성 및 CD 성공 후 Sync Develop을 호출한다. 자동 병합은 Sync PR에만 요청한다.
- 저장소의 Allow auto-merge 설정은 전역 설정이므로 다른 PR의 자동 병합을 기술적으로 금지하는 것은 아니다. 운영 정책으로 제한한다.
- GitHub App에 보호 브랜치 우회 권한을 부여하지 않는다.
- 선택적 Protect Sync Branches Ruleset은 강제 Push 방지용이며 일반 Push까지 차단하지 않는다. 실제 설정은 원격에서 확인한다.

### 정책 변경

브랜치 보호 정책, 필수 상태 검사 및 우회 권한은 개발자의 명시적인 승인 없이 변경하지 않는다.

### Merge Commit Convention

브랜치 간 병합 작업의 목적과 반영된 변경 사항을 명확하게 식별하기 위해 프로젝트 전용 `merge` 커밋 타입을 사용한다.

커밋 메시지 형식:

`merge(<scope>): <description>`

- Develop → Main 병합은 `merge` 타입을 사용한다.
- Main → Develop 동기화는 `merge(sync)` 타입을 사용한다.
- Feature → Develop Squash Merge는 기존 Conventional Commits 규칙을 유지한다.
- Scope는 병합되는 작업의 주요 영역을 기준으로 지정한다.
- 제목에는 병합된 작업의 핵심 내용을 작성한다.
- 본문에는 주요 변경 사항을 요약한다.
- `merge` 타입은 독립적인 기능 변경이나 버전 증가를 목적으로 사용하지 않는다.
- `merge` 타입은 CHANGELOG 표시 대상에서 제외한다.
- Release Please가 생성한 Release PR의 커밋 메시지는 임의로 변경하지 않는다.
- 병합 커밋에 포함된 기존 Conventional Commit은 그대로 보존한다.

## 6. GitHub Actions 실행 정책

| 브랜치 | 기본 CI 자동 실행 | Release Please 자동 실행 |
| --- | --- | --- |
| `feature/*` | `main` 또는 `develop` 대상 PR의 소스일 때 | 실행 안 함 |
| `develop` | 브랜치 푸시(병합으로 발생한 푸시 포함), `develop` 대상 PR | 실행 안 함 |
| `release/*` | `main` 또는 `develop` 대상 PR의 소스일 때 | 실행 안 함 |
| `hotfix/*` | `main` 또는 `develop` 대상 PR의 소스일 때 | 실행 안 함 |
| `sync/release-vX.Y.Z` | develop 대상 PR | 실행 안 함 |
| `main` | 브랜치 푸시(병합으로 발생한 푸시 포함), `main` 대상 PR | `main` 푸시 |

기본 CI의 `pull_request.branches` 필터는 PR의 대상 브랜치를 기준으로 한다. 작업 브랜치에 푸시한 변경은 `main` 또는 `develop` 대상 PR에 반영될 때 PR CI에서 확인한다. 기본 CI와 Release Please는 `workflow_dispatch`로 수동 실행할 수 있으며, Release Please의 릴리스 대상 브랜치는 `main`이다. CI는 코드 품질, 테스트 및 패키지 빌드를 검증한다. CD의 상세 정책은 [DEPLOYMENT.md](DEPLOYMENT.md)를 따른다. [GitHub Actions 워크플로우 이벤트](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)

GitHub App 설치 토큰을 사용하여 자동 생성 PR의 후속 CI와 Branch Policy 실행을 유도한다. 기존 GITHUB_TOKEN 생성 PR은 실행 승인이 필요할 수 있다. 워크플로우 실행 승인과 릴리스 PR 병합 승인은 별개이며 실제 실행 결과를 확인한다.

## 7. 릴리스 및 배포 연동 정책

Release Please는 프로젝트의 버전 관리, Release PR 생성, Git Tag 생성 및 GitHub Release 생성을 담당한다.

실제 Python 패키지 빌드, 검증 및 Release Assets 업로드는 CD 워크플로우에서 담당한다.

Release PR의 생성 또는 갱신은 실제 릴리스 발행을 의미하지 않는다.

개발자가 Release PR을 검토하고 병합한 이후 Release Please가 실제 릴리스를 생성하면 CD 워크플로우가 자동으로 실행된다.

GitHub Release가 생성되었더라도 CD 배포가 완료되지 않았을 수 있으므로 Release의 존재만으로 정상 배포를 판단하지 않는다.

### 릴리스 보호

- Git Tag를 임의로 생성하거나 수정하지 않는다.
- 이미 발행된 릴리스 버전을 재사용하지 않는다.
- 기존 Release Assets를 임의로 삭제하거나 덮어쓰지 않는다.
- 배포 실패를 해결하기 위해 릴리스 버전을 임의로 변경하지 않는다.
- 기존 패키지에 결함이 있는 경우 새로운 수정 버전의 릴리스를 우선 검토한다.
- 실제 릴리스 발행 여부는 개발자가 결정한다.

### 릴리스 테스트

Sandbox는 원격 통합 검증용으로 사용할 수 있으나 9-9 단계는 비공개 저장소 기능 제한으로 생략한다. 정적 검사와 실제 GitHub 통합 검증을 구분하고 첫 정식 릴리스에서 자동 동기화를 확인한다.

운영 저장소의 버전 이력에 테스트용 릴리스를 생성하지 않는다.

CI/CD 구조, 패키지 배포 절차, 무결성 검증 및 실패 복구 정책은 [DEPLOYMENT.md](DEPLOYMENT.md)를 따른다.

## 8. 릴리스 승인과 동기화

1. 릴리스할 변경을 PR로 `main`에 병합한다. Release Please가 `main`을 대상으로 릴리스 PR을 만들거나 갱신한다.
2. 개발자가 제안 버전, 대상 변경, `CHANGELOG.md`, 버전 파일, 호환성 변경 안내와 해당 PR의 CI 결과를 확인한다.
3. 개발자가 릴리스 PR을 승인하고 병합한다. Release Please 실행 후 GitHub Release와 `vMAJOR.MINOR.PATCH` 태그가 생성되었는지, 태그가 해당 릴리스 커밋을 가리키는지 확인한다.
4. CD 배포 완료 및 원격 Assets 검증 결과를 확인한다.
5. CD 성공 후 Sync Develop이 검증된 릴리스 SHA를 최신 develop에 병합한 `sync/release-vX.Y.Z` 브랜치를 생성하거나 검증 후 재사용한다.
6. App Bot이 develop 대상 PR을 생성하거나 재사용하고 Merge Commit 자동 병합을 요청한다. 필수 검사 통과 후 실제 병합 여부를 확인한다.
7. 릴리스 커밋이 develop의 조상인지, 버전 파일과 CHANGELOG가 반영되었는지 확인한다. 충돌, 오래된 브랜치, 종료된 PR은 자동 복구하지 않고 DEPLOYMENT.md의 절차를 따른다.

팀원과 AI 에이전트는 변경의 성격을 커밋에 표시하고, 호환성 변경이나 버전 불일치를 PR에 기록한다. 릴리스 승인과 예외 결정은 개발자가 맡는다.

## 9. 예외 처리

| 상황 | 처리 |
| --- | --- |
| 기존 태그나 릴리스 확인 | 첫 릴리스 PR을 병합하기 전에 기존 태그, 대상 커밋, GitHub Releases를 대조한다. 확인 결과에 맞춰 기준 버전과 다음 버전을 정한다. |
| 제안 버전·변경 이력 불일치 또는 CI 누락·실패 | 병합을 보류한다. 기준 이력, 커밋 메시지, Release Please 설정 또는 CI 실행 조건을 점검하고 수정한 뒤 PR을 다시 검토한다. |
| 긴급 수정 | `hotfix/* → main`으로 수정 PR을 검토·병합한다. 일반 릴리스 승인 절차를 거쳐 발행하고 수정과 릴리스 변경을 `develop`에 반영한다. |
| 릴리스 PR 병합 후 자동화 실패 | Actions 로그와 이미 생성된 태그·GitHub Release를 확인한다. 원인을 해결하고 누락된 작업을 재실행할 때 중복 생성 여부를 확인한다. |
| 자동화 도입 전 수동 발행이 꼭 필요한 경우 또는 버전 강제 지정 | 개발자가 대상 SHA, 버전, 사유를 PR이나 이슈에 기록하고 승인한다. 자동화 도입 전 수동 발행 이력은 릴리스 기준 이력에 반영한다. 자동화에서 버전을 예외적으로 지정한 경우에도 릴리스 PR을 검토한다. |
| 발행 후 결함 확인 | 기존 태그와 릴리스 코드를 보존하고, 수정 또는 되돌리기 변경을 검토해 새 버전으로 발행한다. |

## 10. 공식 참고 자료

- 버전 번호, 공개 API와 초기 개발 규칙. [Semantic Versioning 2.0.0 한국어 명세](https://semver.org/lang/ko/)
- 커밋 메시지 구성과 호환성 변경 표기. [Conventional Commits 1.0.0 한국어 명세](https://www.conventionalcommits.org/ko/v1.0.0/)
- 브랜치 모델과 병합 방식. [GitFlow 원문](https://nvie.com/posts/a-successful-git-branching-model/), [GitHub PR 병합 방식](https://docs.github.com/en/pull-requests/reference/pull-request-merges)
- 릴리스 PR, Actions 연동, 버전 초기화 및 태그 설정. [Release Please](https://github.com/googleapis/release-please), [Release Please Action](https://github.com/googleapis/release-please-action), [매니페스트 설정](https://github.com/googleapis/release-please/blob/main/docs/manifest-releaser.md)
- CI 실행 이벤트와 자동화에서 생성한 PR의 실행 조건. [GitHub Actions 워크플로우 이벤트](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows), [워크플로우 트리거](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/trigger-a-workflow)
