<#
Windows-only OCR for scanned book pages, using the OCR engine built into Windows 10/11 (no installs).
Input: a folder of page TIFFs from pdf_ccitt_extract.py. Output: one UTF-8 text file with markers
  [[scan 0030 L]]   (scan index, L/R half when -Split 2)
Printed book page numbers usually appear as the first/last line of each half; cite those.
OCR can misread digits and symbols: always confirm numbers/formulas against the page image (-KeepPng).

  powershell -File ocr_spreads.ps1 -Dir <tifdir> -Out <file.txt> [-Rotate 270] [-Split 2] [-KeepPng] [-Only 30,31]
#>
param([string]$Dir, [string]$Out, [int]$Rotate = 0, [int]$Split = 1, [switch]$KeepPng, [int[]]$Only)
Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime]
$null = [Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType = WindowsRuntime]
$null = [Windows.Graphics.Imaging.BitmapDecoder, Windows.Graphics, ContentType = WindowsRuntime]
$asTask = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
function Await($op, [Type]$t) { $task = $asTask.MakeGenericMethod($t).Invoke($null, @($op)); $task.Wait() | Out-Null; $task.Result }
$engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()
$flip = @{0='RotateNoneFlipNone'; 90='Rotate90FlipNone'; 180='Rotate180FlipNone'; 270='Rotate270FlipNone'}[$Rotate]
$sb = New-Object System.Text.StringBuilder
Get-ChildItem -Path $Dir -Filter 'p*.tif' | Sort-Object Name | ForEach-Object {
  $idx = [int]($_.BaseName.Substring(1))
  if ($Only -and ($Only -notcontains $idx)) { return }
  $img = [System.Drawing.Image]::FromFile($_.FullName)
  $img.RotateFlip([System.Drawing.RotateFlipType]::$flip)
  $w = [int]($img.Width / $Split)
  for ($i = 0; $i -lt $Split; $i++) {
    $side = if ($Split -eq 2) { @('L','R')[$i] } else { '' }
    $bmp = New-Object System.Drawing.Bitmap $w, $img.Height
    $g = [System.Drawing.Graphics]::FromImage($bmp); $g.Clear([System.Drawing.Color]::White)
    $g.DrawImage($img, (New-Object System.Drawing.Rectangle 0,0,$w,$img.Height), (New-Object System.Drawing.Rectangle ($i*$w),0,$w,$img.Height), [System.Drawing.GraphicsUnit]::Pixel)
    $png = Join-Path $Dir ("{0}{1}.png" -f $_.BaseName, $side)
    $bmp.Save($png, [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose()
    $file = Await ([Windows.Storage.StorageFile]::GetFileFromPathAsync($png)) ([Windows.Storage.StorageFile])
    $stream = Await ($file.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
    $dec = Await ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
    $soft = Await ($dec.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
    $res = Await ($engine.RecognizeAsync($soft)) ([Windows.Media.Ocr.OcrResult])
    $stream.Dispose()
    [void]$sb.AppendLine(("[[scan {0:D4} {1}]]" -f $idx, $side))
    foreach ($line in $res.Lines) { [void]$sb.AppendLine($line.Text) }
    if (-not $KeepPng) { Remove-Item -LiteralPath $png }
  }
  $img.Dispose()
}
[System.IO.File]::WriteAllText($Out, $sb.ToString(), (New-Object System.Text.UTF8Encoding $false))
