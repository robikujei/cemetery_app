param(
  [Parameter(Mandatory = $true)][string]$InputPath,
  [Parameter(Mandatory = $true)][string]$OutputPath
)

$word = New-Object -ComObject Word.Application
$word.Visible = $false
try {
  $document = $word.Documents.Open((Resolve-Path -LiteralPath $InputPath).Path)
  $document.ExportAsFixedFormat($OutputPath, 17)
  $document.Close()
} finally {
  $word.Quit()
}
