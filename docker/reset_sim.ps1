<#
.SYNOPSIS
  SimMachine 컨테이너를 삭제 후 새로 생성 (설정·프로그램 초기화). 이미지는 유지.
#>
param([string]$Name = "fairino-container")
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
docker rm -f $Name 2>$null | Out-Null
& (Join-Path $here "start_sim.ps1") -Name $Name
