$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$port = 8080
$listener = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Loopback, $port)
$listener.Start()

Write-Host "Dashboard server running at http://localhost:$port/dashboard/" -ForegroundColor Green

$mimeTypes = @{
    '.html' = 'text/html; charset=utf-8'
    '.css'  = 'text/css; charset=utf-8'
    '.js'   = 'application/javascript; charset=utf-8'
    '.csv'  = 'text/csv; charset=utf-8'
    '.json' = 'application/json; charset=utf-8'
    '.png'  = 'image/png'
    '.jpg'  = 'image/jpeg'
    '.jpeg' = 'image/jpeg'
    '.svg'  = 'image/svg+xml'
    '.pdf'  = 'application/pdf'
    '.txt'  = 'text/plain; charset=utf-8'
}

function Send-Response {
    param(
        [Parameter(Mandatory = $true)] $Client,
        [int] $StatusCode,
        [string] $StatusText,
        [byte[]] $Body,
        [string] $ContentType
    )

    $stream = $Client.GetStream()
    $writer = New-Object System.IO.StreamWriter($stream, [System.Text.Encoding]::ASCII, 1024, $true)
    $writer.NewLine = "`r`n"
    $writer.WriteLine("HTTP/1.1 $StatusCode $StatusText")
    $writer.WriteLine("Content-Type: $ContentType")
    $writer.WriteLine("Content-Length: $($Body.Length)")
    $writer.WriteLine("Connection: close")
    $writer.WriteLine()
    $writer.Flush()

    $stream.Write($Body, 0, $Body.Length)
    $stream.Flush()
    $writer.Dispose()
    $stream.Dispose()
    $Client.Close()
}

try {
    while ($true) {
        $client = $listener.AcceptTcpClient()
        try {
            $stream = $client.GetStream()
            $reader = New-Object System.IO.StreamReader($stream, [System.Text.Encoding]::ASCII, $false, 1024, $true)
            $requestLine = $reader.ReadLine()

            if ([string]::IsNullOrWhiteSpace($requestLine)) {
                $body = [System.Text.Encoding]::UTF8.GetBytes('400 - Bad Request')
                Send-Response -Client $client -StatusCode 400 -StatusText 'Bad Request' -Body $body -ContentType 'text/plain; charset=utf-8'
                continue
            }

            while (($line = $reader.ReadLine()) -ne '') {
                if ($null -eq $line) { break }
            }

            $parts = $requestLine.Split(' ')
            $method = $parts[0]
            $rawPath = if ($parts.Length -gt 1) { $parts[1] } else { '/' }

            if ($method -ne 'GET') {
                $body = [System.Text.Encoding]::UTF8.GetBytes('405 - Method Not Allowed')
                Send-Response -Client $client -StatusCode 405 -StatusText 'Method Not Allowed' -Body $body -ContentType 'text/plain; charset=utf-8'
                continue
            }

            $requestPath = $rawPath.Split('?')[0].TrimStart('/')
            $requestPath = [System.Uri]::UnescapeDataString($requestPath)
            if ([string]::IsNullOrWhiteSpace($requestPath)) {
                $requestPath = 'dashboard/index.html'
            }
            if ($requestPath.EndsWith('/')) {
                $requestPath += 'index.html'
            }

            $safePath = $requestPath -replace '/', '\'
            $fullPath = Join-Path $root $safePath

            if ((Test-Path $fullPath) -and -not (Get-Item $fullPath).PSIsContainer) {
                $ext = [System.IO.Path]::GetExtension($fullPath).ToLowerInvariant()
                $contentType = if ($mimeTypes.ContainsKey($ext)) { $mimeTypes[$ext] } else { 'application/octet-stream' }
                $bytes = [System.IO.File]::ReadAllBytes($fullPath)
                Send-Response -Client $client -StatusCode 200 -StatusText 'OK' -Body $bytes -ContentType $contentType
            } else {
                $body = [System.Text.Encoding]::UTF8.GetBytes('404 - File not found')
                Send-Response -Client $client -StatusCode 404 -StatusText 'Not Found' -Body $body -ContentType 'text/plain; charset=utf-8'
            }
        }
        catch {
            try {
                $body = [System.Text.Encoding]::UTF8.GetBytes("500 - $($_.Exception.Message)")
                Send-Response -Client $client -StatusCode 500 -StatusText 'Internal Server Error' -Body $body -ContentType 'text/plain; charset=utf-8'
            }
            catch {
                if ($client) { $client.Close() }
            }
        }
    }
}
finally {
    $listener.Stop()
}
