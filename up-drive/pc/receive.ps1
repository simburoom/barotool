# 고객 자료를 심부름 드라이브에서 집 PC로 옮기고, 거래가 끝난 고객의 원본을 지운다. 작업 스케줄러가 5분마다 부른다.
param([string]$Root, [string]$Api, [string]$DriveApi = 'https://www.googleapis.com/drive/v3')
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$utf8 = New-Object Text.UTF8Encoding($false)
$mutex = New-Object Threading.Mutex($false, 'BaroUploadReceive')
try { if (-not $mutex.WaitOne(0)) { exit } } catch [Threading.AbandonedMutexException] { }

$doneDir = Join-Path $Root '거래완료'
$status = Join-Path $Root '상태.txt'
$log = Join-Path $Root '기록.csv'
$partMax = 380MB   # 클로드가 한 번에 가져갈 수 있는 크기보다 조금 작게

function Log($no, $what) { [IO.File]::AppendAllText($log, ('{0:yyyy-MM-dd HH:mm:ss},{1},"{2}"' -f (Get-Date), $no, ($what -replace '"', "'")) + "`r`n", $utf8) }
function Md5($p) { (Get-FileHash -LiteralPath $p -Algorithm MD5).Hash.ToLower() }

try {
  New-Item -ItemType Directory -Force -Path $Root, $doneDir | Out-Null
  $key = [IO.File]::ReadAllText((Join-Path $PSScriptRoot 'key.txt')).Trim()

  # 거래완료 폴더에 '012.txt' 같은 파일이 생기면 그 번호의 고객 원본을 지운다
  $done = @(Get-ChildItem -LiteralPath $doneDir -File | Where-Object { $_.Name -match '^\d{3}\.txt$' } | ForEach-Object { $_.BaseName })
  $body = @{ op = 'admin'; key = $key; sync = $true; done = @($done | ForEach-Object { [int]$_ }) } | ConvertTo-Json -Compress
  $r = Invoke-RestMethod -Uri $Api -Method Post -Body $body -ContentType 'text/plain' -TimeoutSec 120
  if ($r.err -or -not $r.token) { throw "server: $($r.err)" }

  foreach ($no in $done) {
    $dir = Join-Path $Root $no
    if (Test-Path -LiteralPath $dir) { Remove-Item -LiteralPath $dir -Recurse -Force }
    Remove-Item -LiteralPath (Join-Path $doneDir "$no.txt") -Force
    Log $no '거래 완료, 고객 원본 삭제'
  }

  $h = @{ Authorization = "Bearer $($r.token)" }
  $fail = 0
  foreach ($d in @($r.dirs | Where-Object { $_ })) {
    $no = '{0:d3}' -f [int]$d.no
    $dir = Join-Path $Root $no
    $page = ''
    $files = @()
    do {
      $q = [Uri]::EscapeDataString("'$($d.dir)' in parents and trashed=false")
      $l = Invoke-RestMethod -Uri "$DriveApi/files?q=$q&pageSize=200&orderBy=createdTime&fields=nextPageToken,files(id,name,size,md5Checksum)&pageToken=$page" -Headers $h -TimeoutSec 120
      $files += @($l.files)
      $page = $l.nextPageToken
    } while ($page)
    foreach ($f in @($files | Where-Object { $_ })) {
      try {
        if (-not $f.md5Checksum) { continue }
        $free = (New-Object IO.DriveInfo ([IO.Path]::GetPathRoot([IO.Path]::GetFullPath($Root)))).AvailableFreeSpace
        if ($free - [long]$f.size -lt 5GB) { throw 'PC 공간 부족' }
        New-Item -ItemType Directory -Force -Path $dir | Out-Null
        $name = ($f.name -replace '[\\/:*?"<>|\x00-\x1f]', '_').TrimEnd('. ')
        $ext = [IO.Path]::GetExtension($name); $base = [IO.Path]::GetFileNameWithoutExtension($name)
        if ($base.Length -gt 100) { $base = $base.Substring(0, 100) }
        if (-not $base) { $base = '파일' }
        $to = Join-Path $dir "$base$ext"; $i = 2; $have = $false
        while (Test-Path -LiteralPath $to) {
          if ((Get-Item -LiteralPath $to).Length -eq [long]$f.size -and (Md5 $to) -eq $f.md5Checksum) { $have = $true; break }
          $to = Join-Path $dir "$base ($i)$ext"; $i++
        }
        if (-not $have) {
          $tmp = Join-Path $dir "받는중_$($f.id)"
          $w = New-Object Net.WebClient
          $w.Headers.Add('Authorization', $h.Authorization)
          try { $w.DownloadFile("$DriveApi/files/$($f.id)?alt=media", $tmp) } finally { $w.Dispose() }
          if ((Md5 $tmp) -ne $f.md5Checksum) { Remove-Item -LiteralPath $tmp -Force; throw '내용이 원본과 다름' }
          Move-Item -LiteralPath $tmp -Destination $to
          if ([long]$f.size -gt $partMax) {
            $pd = Join-Path $dir '조각'; New-Item -ItemType Directory -Force -Path $pd | Out-Null
            $in = [IO.File]::OpenRead($to); $buf = New-Object byte[] 4MB; $n = 0
            try {
              while ($in.Position -lt $in.Length) {
                $o = [IO.File]::Create((Join-Path $pd ('{0}.{1:d2}' -f [IO.Path]::GetFileName($to), $n)))
                try { while ($o.Length -lt $partMax -and ($c = $in.Read($buf, 0, $buf.Length)) -gt 0) { $o.Write($buf, 0, $c) } } finally { $o.Dispose() }
                $n++
              }
            } finally { $in.Dispose() }
          }
        }
        # PC에 똑같이 있는 것을 확인한 뒤에만 드라이브에서 지운다(휴지통 없이)
        Invoke-RestMethod -Uri "$DriveApi/files/$($f.id)" -Method Delete -Headers $h -TimeoutSec 60 | Out-Null
        Log $no "받음: $([IO.Path]::GetFileName($to)) ($($f.size) 바이트)"
      } catch { $fail++; Log $no "실패: $($f.name) - $($_.Exception.Message)" }
    }
  }
  $warn = if ($fail) { "못 옮긴 파일 $fail 개, 기록.csv 확인" } elseif ($r.freeGB -lt 5) { '드라이브 공간 부족' } else { '정상' }
  [IO.File]::WriteAllText($status, ("{0:yyyy-MM-dd HH:mm:ss} {1}`r`n시작할 때 드라이브 남은 공간 {2:n1}GB`r`n" -f (Get-Date), $warn, $r.freeGB), $utf8)
} catch {
  try { [IO.File]::WriteAllText($status, ("{0:yyyy-MM-dd HH:mm:ss} 오류: {1}`r`n" -f (Get-Date), $_.Exception.Message), $utf8) } catch { }
  exit 1
} finally { try { $mutex.ReleaseMutex() } catch { } }
