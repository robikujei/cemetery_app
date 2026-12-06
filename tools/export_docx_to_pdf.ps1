param(
  [Parameter(Mandatory = $true)][string]$InputPath,
  [Parameter(Mandatory = $true)][string]$OutputPath
)

$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
  $source = (Resolve-Path -LiteralPath $InputPath).Path
  $document = $word.Documents.Open($source, $false, $true, $false)
  $document.ExportAsFixedFormat($OutputPath, 17, $false)
  $document.Close(0)
} finally {
  if ($word) { $word.Quit(0) }
}
