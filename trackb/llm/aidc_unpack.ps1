# AIDC 트랙B 3일차: aidc_images.tar(이미지)와 aidc_models.tar(모델)를 풀어 설치. 교육용
# 사용 (두 tar가 있는 폴더를 -Src로. 생략하면 이 스크립트가 있는 폴더):
#   PS> powershell -ExecutionPolicy Bypass -File aidc_unpack.ps1 -Src C:\aidc
#   PS> powershell -ExecutionPolicy Bypass -File F:\aidc_t7\aidc_unpack.ps1          # T7에서 바로
param([string]$Src = $PSScriptRoot, [string]$Dest = "C:\aidc")
$need = @("vllm/vllm-openai:v0.36.0", "ollama/ollama:latest", "nvidia/cuda:12.8.0-base-ubuntu24.04", "aidc-llm-client:latest")
function Step($m) { Write-Host "`n=== $m ===" -ForegroundColor Cyan }
function Ok($m)   { Write-Host "  OK  $m" -ForegroundColor Green }
function Fail($m) { Write-Host "`n실패: $m" -ForegroundColor Red; Read-Host "Enter를 누르면 닫힙니다"; exit 1 }
function DirGB($p) { if (Test-Path $p) { [math]::Round(((Get-ChildItem $p -Recurse -File -Force -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum) / 1GB, 1) } else { 0 } }
function FileGB($p) { if (Test-Path $p) { [math]::Round((Get-Item $p).Length / 1GB, 1) } else { 0 } }

$Src = $Src.TrimEnd('\'); $Dest = $Dest.TrimEnd('\')
New-Item -ItemType Directory -Force $Dest | Out-Null

Step "0. 확인"
docker info *> $null
if ($LASTEXITCODE -ne 0) { Fail "Docker Desktop이 실행 중이 아닙니다. 켜고 고래 아이콘이 멈춘 뒤 다시 실행하세요." }
Ok "Docker 실행 중"
$img = "$Src\aidc_images.tar"; $mod = "$Src\aidc_models.tar"
Write-Host "  이미지 파일: $img ($(FileGB $img)GB)"
Write-Host "  모델 파일  : $mod ($(FileGB $mod)GB)"

Step "1. 이미지 등록 (docker load, 5~10분)"
$have = docker images --format "{{.Repository}}:{{.Tag}}"
$missing = $need | Where-Object { $have -notcontains $_ }
if (-not $missing) { Ok "이미 4개 모두 있음, 건너뜀" }
elseif ((FileGB $img) -lt 10) { Fail "aidc_images.tar가 없거나 너무 작습니다 ($(FileGB $img)GB, 정상 약 12.8GB)." }
else {
  docker load -i $img
  if ($LASTEXITCODE -ne 0) { Fail "docker load 실패" }
  Ok "이미지 등록 완료"
}

Step "2. 모델 풀기 (3~8분, 진행 표시 없음)"
if (((DirGB "$Dest\huggingface") -ge 3) -and ((DirGB "$Dest\ollama") -ge 4)) {
  Ok "이미 있음, 건너뜀 (huggingface $(DirGB "$Dest\huggingface")GB, ollama $(DirGB "$Dest\ollama")GB)"
} elseif ((FileGB $mod) -lt 8) {
  Fail "aidc_models.tar가 없거나 깨진 파일입니다 ($(FileGB $mod)GB, 정상 약 8.7GB). 38.7MB짜리는 지우고 정상 파일을 받으세요."
} else {
  $have = docker images --format "{{.Repository}}:{{.Tag}}"
  if ($have -notcontains "alpine:latest") {
    if (Test-Path "$Src\alpine.tar") { docker load -i "$Src\alpine.tar" | Out-Null } else { docker pull alpine | Out-Null }
  }
  foreach ($d in "huggingface", "ollama") { Remove-Item "$Dest\$d" -Recurse -Force -ErrorAction SilentlyContinue }
  Write-Host "  푸는 중... 프롬프트가 다시 나올 때까지 기다리세요"
  docker run --rm -v "${Src}:/src:ro" -v "${Dest}:/out" alpine tar -xf /src/aidc_models.tar -C /out
  if ($LASTEXITCODE -ne 0) { Fail "모델 풀기 실패. 이 화면을 강사에게 보여 주세요." }
  Ok "풀기 완료"
}
New-Item -ItemType Directory -Force "$Dest\vllm_cache", "$Dest\flashinfer" | Out-Null

Step "3. 최종 확인"
$have = docker images --format "{{.Repository}}:{{.Tag}}"
$bad = 0
foreach ($i in $need) { if ($have -contains $i) { Ok $i } else { Write-Host "  없음 $i" -ForegroundColor Red; $bad++ } }
$min = @{ "huggingface" = 3; "ollama" = 4 }
foreach ($d in "huggingface", "ollama") {
  $g = DirGB "$Dest\$d"
  if ($g -ge $min[$d]) { Ok "$Dest\$d (${g}GB)" } else { Write-Host "  부족 $Dest\$d (${g}GB)" -ForegroundColor Red; $bad++ }
}
if ($bad -eq 0) {
  Write-Host "`n완료: 3일차 실습 준비가 끝났습니다." -ForegroundColor Green
  if ($Src -eq $Dest) {
    $a = Read-Host "C:\aidc의 tar 파일 2개를 지워 공간을 확보할까요? (y/n)"
    if ($a -eq "y") { Remove-Item "$Dest\aidc_images.tar", "$Dest\aidc_models.tar", "$Dest\alpine.tar" -ErrorAction SilentlyContinue; Ok "tar 파일 삭제" }
  }
} else { Write-Host "`n확인 필요: 빨간 줄이 $bad 개 있습니다. 강사에게 이 화면을 보여 주세요." -ForegroundColor Red }
Read-Host "Enter를 누르면 닫힙니다"
