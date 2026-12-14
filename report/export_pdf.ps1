# Export the Word report to PDF with Microsoft Word (Windows). Usage:
#   powershell -ExecutionPolicy Bypass -File report\export_pdf.ps1
# The document is copied to a local temporary folder first, because Word automation can stall on
# files inside cloud-synced folders.
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$name = "Santa_Barbara_Food_Access_Report"
$tmp  = Join-Path $env:TEMP ("report_export_" + [guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Path $tmp | Out-Null
Copy-Item (Join-Path $here "$name.docx") (Join-Path $tmp "$name.docx")
$word = New-Object -ComObject Word.Application
$word.Visible = $true   # hidden instances can stall on startup prompts
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open((Join-Path $tmp "$name.docx"), $false, $true, $false)
    $doc.ExportAsFixedFormat((Join-Path $tmp "$name.pdf"), 17)   # 17 = PDF
    $doc.Close($false)
    Copy-Item (Join-Path $tmp "$name.pdf") (Join-Path $here "$name.pdf") -Force
    Write-Output "wrote $(Join-Path $here "$name.pdf")"
} finally {
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
    Remove-Item -Recurse -Force $tmp -ErrorAction SilentlyContinue
}
