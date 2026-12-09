<#
.SYNOPSIS
  ports.txt 를 확정하기 위한 조사: 이미지 EXPOSE 포트, 컨테이너 IP, 컨테이너 내부 LISTEN 포트 출력.
#>
param(
    [string]$Image = "fairino_simmachine:latest",
    [string]$Name = "fairino-container"
)
Write-Host "=== 이미지 EXPOSE 포트 / Entrypoint / Cmd ==="
docker image inspect $Image --format '{{json .Config.ExposedPorts}}  entry={{json .Config.Entrypoint}} cmd={{json .Config.Cmd}}'

Write-Host "`n=== 컨테이너 IP (fairino-net) ==="
docker inspect $Name --format '{{range $k,$v := .NetworkSettings.Networks}}{{$k}}: {{$v.IPAddress}}{{"\n"}}{{end}}'

Write-Host "`n=== 컨테이너 내부 LISTEN 포트 ==="
docker exec $Name sh -c "ss -tulnp 2>/dev/null || netstat -tulnp 2>/dev/null"

Write-Host "`n=== 현재 포트 매핑 ==="
docker port $Name
