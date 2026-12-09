<#
.SYNOPSIS
  FAIRINO SimMachine Docker 컨테이너 기동 (Windows Docker Desktop).
  - fairino-net 브리지 네트워크(192.168.58.0/24) 생성
  - 컨테이너가 없으면 공식 옵션(--privileged -u root) + 고정 IP 192.168.58.2 + ports.txt 포트 매핑으로 생성
  - 있으면 docker start
  - XML-RPC(20003) 응답 대기
#>
param(
    [string]$Image = "fairino_simmachine:latest",
    [string]$Name = "fairino-container",
    [int]$TimeoutSec = 180
)
# 네이티브 명령(docker)의 stderr 경고가 PS 5.1에서 종료 오류가 되지 않도록 Continue + $LASTEXITCODE 로 판정
$ErrorActionPreference = "Continue"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    Write-Error "docker 명령이 없습니다. Docker Desktop for Windows 를 설치하세요."; exit 1
}
$null = docker version --format '{{.Server.Version}}' 2>$null
if ($LASTEXITCODE -ne 0) { Write-Error "Docker Desktop이 실행 중이 아닙니다. Docker Desktop을 먼저 실행하세요."; exit 1 }

if (-not (docker images -q $Image)) {
    Write-Error "이미지 '$Image' 가 없습니다. 먼저: docker load -i <경로>\FAIRINOSimMachine.tar"; exit 1
}

if (-not (docker network ls --filter "name=^fairino-net$" -q)) {
    Write-Host "네트워크 fairino-net 생성"
    docker network create --driver bridge --subnet 192.168.58.0/24 --gateway 192.168.58.1 fairino-net | Out-Null
    if ($LASTEXITCODE -ne 0) { Write-Error "fairino-net 네트워크 생성 실패"; exit 1 }
}

$exists = docker ps -a --filter "name=^$Name$" -q
if (-not $exists) {
    $portArgs = @()
    Get-Content (Join-Path $here "ports.txt") | ForEach-Object {
        $line = ($_ -split "#")[0].Trim()
        if ($line) { $portArgs += @("-p", $line) }
    }
    Write-Host "컨테이너 생성: $Name ($Image), 포트: $($portArgs -join ' ')"
    docker run -d --name $Name --privileged -u root `
        --net fairino-net --ip 192.168.58.2 `
        @portArgs $Image | Out-Null
} else {
    Write-Host "기존 컨테이너 시작: $Name"
    docker start $Name | Out-Null
}
if ($LASTEXITCODE -ne 0) {
    Write-Error ("컨테이너 기동 실패. 'docker logs $Name' 확인. " +
        "호스트 포트 충돌이면 ports.txt 의 호스트 포트를 바꾸고 reset_sim.ps1 실행"); exit 1
}

# 준비 확인: Docker Desktop 포트 프록시는 컨테이너 서비스가 안 떠도 TCP 연결을 받아주므로,
# 실제 XML-RPC 호출(GetControllerIP)에 methodResponse 가 돌아올 때까지 대기한다.
$body = '<?xml version="1.0"?><methodCall><methodName>GetControllerIP</methodName><params></params></methodCall>'
Write-Host "XML-RPC(127.0.0.1:20003) 응답 대기 중..."
$deadline = (Get-Date).AddSeconds($TimeoutSec)
while ((Get-Date) -lt $deadline) {
    try {
        $r = Invoke-WebRequest -Uri "http://127.0.0.1:20003/RPC2" -Method Post -Body $body `
            -ContentType "text/xml" -UseBasicParsing -TimeoutSec 3
        if ($r.Content -match "methodResponse") {
            Write-Host "✅ SimMachine 준비 완료 (XML-RPC 응답 확인)."
            Write-Host "   WebApp: http://localhost:8088 (admin/123, 포트는 ports.txt 참고)"
            exit 0
        }
    } catch {}
    Start-Sleep -Seconds 2
}
Write-Warning "제한 시간 내 XML-RPC 응답 없음. 'docker logs $Name' 와 inspect_ports.ps1 로 확인하세요."
exit 1
