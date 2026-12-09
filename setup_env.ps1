<#
.SYNOPSIS
  Python 가상환경 + FAIRINO 공식 Python SDK 준비.
.PARAMETER SdkTag
  컨트롤러(SimMachine/실기) 버전에 맞는 SDK 태그. 예)
    컨트롤러 4.0.1 → v2.3.1_robot_v4.0.1
    컨트롤러 3.9.3 → v2.2.3_robot3.9.3
  태그 목록: git ls-remote --tags https://github.com/FAIR-INNOVATION/fairino-python-sdk.git
.NOTES
  venv/SDK는 네트워크 드라이브가 아닌 %LOCALAPPDATA%\fairino_sim 에 생성.
#>
param([Parameter(Mandatory = $true)][string]$SdkTag)
$ErrorActionPreference = "Continue"
function Assert-Ok($what) { if ($LASTEXITCODE -ne 0) { Write-Error "$what 실패 (exit $LASTEXITCODE)"; exit 1 } }

$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$base = Join-Path $env:LOCALAPPDATA "fairino_sim"
$venv = Join-Path $base ".venv"
$sdk = Join-Path $base "sdk_src"
New-Item -ItemType Directory -Force $base | Out-Null

if (-not (Test-Path $venv)) { python -m venv $venv; Assert-Ok "venv 생성" }
$py = Join-Path $venv "Scripts\python.exe"
& $py -m pip install --upgrade pip; Assert-Ok "pip 업그레이드"
& $py -m pip install -r (Join-Path $here "requirements.txt"); Assert-Ok "패키지 설치(requirements.txt)"

if (-not (Test-Path $sdk)) {
    git clone https://github.com/FAIR-INNOVATION/fairino-python-sdk.git $sdk; Assert-Ok "SDK clone"
}
git -C $sdk fetch --depth 1 origin "refs/tags/${SdkTag}:refs/tags/${SdkTag}"; Assert-Ok "SDK 태그 $SdkTag fetch"
git -C $sdk checkout --force "tags/$SdkTag"; Assert-Ok "SDK 태그 checkout"

& $py -c "import sys; sys.path.insert(0, r'$sdk\windows'); from fairino import Robot; print('SDK import OK')"
Assert-Ok "SDK import (python-mbedtls 설치 확인)"
Write-Host "`n완료. 실행 예: & '$py' examples\01_connect_test.py"
