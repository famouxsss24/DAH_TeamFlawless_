# crosscheck.ps1 — 외부 AI로 DAH 프로젝트를 1회성 교차검증 (읽기 전용)
# 사용:
#   powershell -File scripts/crosscheck.ps1 -Reviewers "codex" -Scope "src/ 전체"          # 심화(2교차)
#   powershell -File scripts/crosscheck.ps1 -Reviewers "codex,gemini" -Scope "src/ 전체"    # 레전드심화(3교차)
# 결과는 docs/reviews/<reviewer>-<timestamp>.md 에 각각 저장. 외부 AI는 파일을 수정하지 않는다.

param(
  [string]$Reviewers = "codex",
  [string]$Scope = "src/ 폴더 전체와 최근 변경 파일"
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$reviewDir = Join-Path $root "docs\reviews"
New-Item -ItemType Directory -Force $reviewDir | Out-Null
$stamp = Get-Date -Format "yyyyMMdd-HHmmss"

$prompt = @"
DAH 2026 프로젝트의 교차검증(코드리뷰)을 수행한다. 너는 외부 검증자이고, Claude Code가 작성한 설계/코드를 점검한다.

1) 먼저 다음 문서를 읽어 합의된 설계와 확정 결정을 파악한다:
   - docs/HANDOFF.md  (현황·확정 결정·다음 할 일)
   - docs/DAH2026_MASTER_PLANNING.md  (전체 설계, 섹션 번호 참조)

2) 아래 '검토 대상'을 점검한다. 특히 확정 결정 위반을 최우선으로 본다:
   - Blue 에이전트 입력에 world(진실)가 절대 포함되면 안 됨 (redact_state)
   - scorer만 world 접근, 채점 수식은 마스터플래닝 §9.3 정의를 따를 것
   - 결정성: random.seed 고정으로 동일 seed=동일 로그
   - 탐지는 불변식 기반(공격명 비의존), 공격 선택은 feasibility 가중치 룰렛
   - out_of_scope 공격은 realistic 모드에서 weight=0
   그 외 일반 버그, 단순화/중복 제거 기회도 본다.

3) 출력은 '오직 마크다운 리뷰'만. 형식:
   - 한 줄 총평 (통과 / 수정 필요)
   - 발견사항 번호 목록: 각 항목 [심각도 high/med/low], 파일:라인(알면), 문제, 제안 수정
   파일을 수정하지 말 것. 코드를 새로 작성하지 말 것. 리뷰만 출력.

검토 대상: $Scope
"@

$list = $Reviewers.Split(",") | ForEach-Object { $_.Trim().ToLower() } | Where-Object { $_ }
$produced = @()

Push-Location $root
try {
  foreach ($r in $list) {
    $out = Join-Path $reviewDir "$r-$stamp.md"
    switch ($r) {
      "codex" {
        if (-not (Get-Command codex -ErrorAction SilentlyContinue)) { Write-Host "[skip] codex 미설치"; continue }
        Write-Host "[crosscheck] Codex 검증 실행 중... (대상: $Scope)"
        & codex exec --sandbox read-only $prompt 2>&1 | Tee-Object -FilePath $out
        $produced += $out
      }
      "gemini" {
        if (-not (Get-Command gemini -ErrorAction SilentlyContinue)) {
          Write-Host "[skip] gemini 미설치 → 'npm install -g @google/gemini-cli' 후 gemini 로그인 필요"; continue
        }
        Write-Host "[crosscheck] Gemini 검증 실행 중... (대상: $Scope)"
        # 비대화 모드. 플래그는 Gemini CLI 버전에 따라 조정될 수 있음(-p/--prompt).
        & gemini -p $prompt 2>&1 | Tee-Object -FilePath $out
        $produced += $out
      }
      default { Write-Host "[skip] 알 수 없는 리뷰어: $r" }
    }
  }
} finally {
  Pop-Location
}

Write-Host "[crosscheck] 저장된 리뷰:"
$produced | ForEach-Object { Write-Host "  $_" }
