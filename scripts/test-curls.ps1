param(
    [string]$BaseUrl = "http://127.0.0.1:8000"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function Write-Section {
    param([string]$Title)
    Write-Host ""
    Write-Host ("=" * 80) -ForegroundColor DarkGray
    Write-Host ("[{0}] {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $Title) -ForegroundColor Cyan
    Write-Host ("=" * 80) -ForegroundColor DarkGray
}

function Invoke-CurlScenario {
    param(
        [string]$Name,
        [string]$Method,
        [string]$Path,
        [string]$JsonBody,
        [int]$ExpectedStatus
    )

    Write-Section $Name
    Write-Host ("{0} {1}{2}" -f $Method.ToUpperInvariant(), $BaseUrl, $Path) -ForegroundColor Yellow
    Write-Host "Payload:" -ForegroundColor DarkYellow
    Write-Host $JsonBody

    $bodyFile = [System.IO.Path]::GetTempFileName()
    $payloadFile = [System.IO.Path]::GetTempFileName()
    try {
        $utf8NoBom = [System.Text.UTF8Encoding]::new($false)
        [System.IO.File]::WriteAllText($payloadFile, $JsonBody, $utf8NoBom)

        $statusText = curl.exe -sS `
            -X $Method `
            "$BaseUrl$Path" `
            -H "Content-Type: application/json" `
            --data-binary "@$payloadFile" `
            -o $bodyFile `
            -w "%{http_code}"

        if ($LASTEXITCODE -ne 0) {
            throw "curl.exe falhou com codigo de saida $LASTEXITCODE."
        }

        $body = (Get-Content -Raw -Path $bodyFile).Trim()
        $statusCode = [int]($statusText.Trim())
    } finally {
        if (Test-Path -Path $bodyFile) {
            Remove-Item -Path $bodyFile -Force
        }
        if (Test-Path -Path $payloadFile) {
            Remove-Item -Path $payloadFile -Force
        }
    }

    Write-Host ("Status recebido: {0}" -f $statusCode) -ForegroundColor White
    Write-Host "Resposta:" -ForegroundColor DarkYellow
    if ([string]::IsNullOrWhiteSpace($body)) {
        Write-Host "<vazio>"
    } else {
        try {
            $parsed = $body | ConvertFrom-Json
            $parsed | ConvertTo-Json -Depth 10
        } catch {
            Write-Host $body
        }
    }

    if ($statusCode -eq $ExpectedStatus) {
        Write-Host ("OK: esperado {0}, recebido {1}" -f $ExpectedStatus, $statusCode) -ForegroundColor Green
    } else {
        Write-Host ("FALHA: esperado {0}, recebido {1}" -f $ExpectedStatus, $statusCode) -ForegroundColor Red
        throw "Cenario '$Name' falhou."
    }
}

Write-Host "Iniciando testes de endpoint via curl.exe" -ForegroundColor Magenta
Write-Host ("Base URL: {0}" -f $BaseUrl) -ForegroundColor Magenta

$clienteEmail = "joao.silva+script@example.com"
$eventId = "evt_script_001"
$timestamp = (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")

$createClienteJson = @"
{"cliente_nome":"Joao Silva","cliente_email":"$clienteEmail","tipo_solicitacao":"Atualizacao cadastral","valor_patrimonio":250000}
"@

$webhookJson = @"
{"event_id":"$eventId","card_id":"card_456","cliente_email":"$clienteEmail","timestamp":"$timestamp"}
"@

$webhookClienteInexistenteJson = @"
{"event_id":"evt_script_404","card_id":"card_999","cliente_email":"nao.existe@example.com","timestamp":"$timestamp"}
"@

$payloadInvalidoJson = @"
{"cliente_nome":"","cliente_email":"email-invalido","tipo_solicitacao":"","valor_patrimonio":0}
"@

Invoke-CurlScenario `
    -Name "1) Criar cliente (201)" `
    -Method "POST" `
    -Path "/clientes" `
    -JsonBody $createClienteJson `
    -ExpectedStatus 201

Invoke-CurlScenario `
    -Name "2) Duplicar cliente (409)" `
    -Method "POST" `
    -Path "/clientes" `
    -JsonBody $createClienteJson `
    -ExpectedStatus 409

Invoke-CurlScenario `
    -Name "3) Webhook valido (200)" `
    -Method "POST" `
    -Path "/webhooks/pipefy/card-updated" `
    -JsonBody $webhookJson `
    -ExpectedStatus 200

Invoke-CurlScenario `
    -Name "4) Repetir event_id (409)" `
    -Method "POST" `
    -Path "/webhooks/pipefy/card-updated" `
    -JsonBody $webhookJson `
    -ExpectedStatus 409

Invoke-CurlScenario `
    -Name "5) Cliente inexistente no webhook (404)" `
    -Method "POST" `
    -Path "/webhooks/pipefy/card-updated" `
    -JsonBody $webhookClienteInexistenteJson `
    -ExpectedStatus 404

Invoke-CurlScenario `
    -Name "6) Payload invalido (422)" `
    -Method "POST" `
    -Path "/clientes" `
    -JsonBody $payloadInvalidoJson `
    -ExpectedStatus 422

Write-Host ""
Write-Host "Todos os cenarios passaram." -ForegroundColor Green
