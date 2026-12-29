# AIDC 트랙B 3일차: 실습실 PC가 인터넷에서 직접 받기. 교육용
# 실행: powershell -ExecutionPolicy Bypass -File aidc_net_install.ps1
param([string]$Dest = "C:\aidc")
$need = @("vllm/vllm-openai:v0.36.0", "ollama/ollama:latest", "nvidia/cuda:12.8.0-base-ubuntu24.04", "aidc-llm-client:latest")
function Step($m) { Write-Host "`n=== $m ===" -ForegroundColor Cyan }
function Ok($m)   { Write-Host "  OK  $m" -ForegroundColor Green }
function Fail($m) { Write-Host "`n실패: $m" -ForegroundColor Red; Read-Host "Enter를 누르면 닫힙니다"; exit 1 }
function DirGB($p) { if (Test-Path $p) { [math]::Round(((Get-ChildItem $p -Recurse -File -Force -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum) / 1GB, 1) } else { 0 } }

New-Item -ItemType Directory -Force $Dest, "$Dest\huggingface", "$Dest\ollama", "$Dest\vllm_cache", "$Dest\flashinfer" | Out-Null
Start-Transcript -Path "$Dest\setup_log.txt" -Append | Out-Null

Step "0. 준비 확인"
docker info *> $null
if ($LASTEXITCODE -ne 0) { Fail "Docker Desktop이 실행 중이 아닙니다. 켜고 고래 아이콘이 멈춘 뒤 다시 실행하세요." }
Ok "Docker 실행 중"
$fc = [math]::Round((Get-PSDrive C).Free / 1GB)
if ($fc -lt 30) { Fail "C 드라이브 여유 공간이 ${fc}GB입니다. 30GB 이상 필요합니다." }
Ok "C 드라이브 여유 ${fc}GB"

Step "1. Docker 이미지 받기 (약 12GB)"
foreach ($i in $need[0..2]) {
  docker pull $i
  if ($LASTEXITCODE -ne 0) { Fail "docker pull $i 실패. 다시 실행하면 받은 부분은 건너뜁니다. (toomanyrequests 가 보이면 잠시 뒤 다시)" }
}
$df = "FROM python:3.12-slim`nRUN pip install --no-cache-dir openai `"mlflow-skinny==3.19.0`"`nENV GIT_PYTHON_REFRESH=quiet PYTHONUNBUFFERED=1`nWORKDIR /w`n"
$df | docker build -q -t aidc-llm-client -
if ($LASTEXITCODE -ne 0) { Fail "aidc-llm-client 빌드 실패" }
Ok "이미지 4개"

Step "2. vLLM 모델 Qwen/Qwen3-1.7B (약 3.4GB)"
if ((DirGB "$Dest\huggingface") -ge 3) { Ok "이미 있음, 건너뜀" }
else {
  docker run --rm -v "$Dest\huggingface:/root/.cache/huggingface" --entrypoint python3 vllm/vllm-openai:v0.36.0 -c "from huggingface_hub import snapshot_download; snapshot_download('Qwen/Qwen3-1.7B')"
  if ($LASTEXITCODE -ne 0) { Fail "Qwen3-1.7B 받기 실패. 다시 실행하세요." }
  Ok "huggingface $(DirGB "$Dest\huggingface")GB"
}

Step "3. Ollama 모델 qwen3:8b (약 5.2GB)"
if ((DirGB "$Dest\ollama") -ge 4) { Ok "이미 있음, 건너뜀" }
else {
  docker rm -f ollama *> $null
  docker run -d --name ollama --gpus all -p 11434:11434 -v "$Dest\ollama:/root/.ollama" ollama/ollama | Out-Null
  Start-Sleep 5
  docker exec ollama ollama pull qwen3:8b
  $rc = $LASTEXITCODE
  docker rm -f ollama | Out-Null      # 실습 7-3에서 같은 이름으로 다시 만든다
  if ($rc -ne 0) { Fail "qwen3:8b 받기 실패. 다시 실행하세요." }
  Ok "ollama $(DirGB "$Dest\ollama")GB"
}

Step "4. 실습 코드"
if (Test-Path "$Dest\aidc-lab") { git -C "$Dest\aidc-lab" pull -q; Ok "갱신" }
elseif (Get-Command git -ErrorAction SilentlyContinue) { git clone -q https://github.com/unisung/aidc-lab.git "$Dest\aidc-lab"; Ok "받음" }
else { Write-Host "  git이 없어 건너뜀 (수업 중 강사 안내에 따름)" -ForegroundColor Yellow }

Step "5. 최종 확인"
$have = docker images --format "{{.Repository}}:{{.Tag}}"
$bad = 0
foreach ($i in $need) { if ($have -contains $i) { Ok $i } else { Write-Host "  없음 $i" -ForegroundColor Red; $bad++ } }
$min = @{ "huggingface" = 3; "ollama" = 4 }
foreach ($d in "huggingface", "ollama") {
  $g = DirGB "$Dest\$d"
  if ($g -ge $min[$d]) { Ok "$Dest\$d (${g}GB)" } else { Write-Host "  부족 $Dest\$d (${g}GB)" -ForegroundColor Red; $bad++ }
}
nvidia-smi --query-gpu=name,memory.used,memory.total --format=csv,noheader
Stop-Transcript | Out-Null
if ($bad -eq 0) { Write-Host "`n완료: 3일차 실습 준비가 끝났습니다." -ForegroundColor Green }
else { Write-Host "`n확인 필요: 빨간 줄이 $bad 개 있습니다. 강사에게 이 화면을 보여 주세요." -ForegroundColor Red }
Read-Host "Enter를 누르면 닫힙니다"
