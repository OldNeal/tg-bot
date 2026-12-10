Add-Type -AssemblyName System.Drawing
$source = [System.Drawing.Image]::FromFile((Resolve-Path 'assets/chess/chess-emoji-square-sheet.png').Path)
$destination = Join-Path (Get-Location) 'assets/chess/emoji'
New-Item -ItemType Directory -Force -Path $destination | Out-Null
$pieces = @('king', 'queen', 'rook', 'bishop', 'knight', 'pawn')
$xs = @(54, 234, 414, 594, 774, 954)
function Save-Crop([string]$name, [int]$x, [int]$y, [int]$w, [int]$h) {
    $bitmap = [System.Drawing.Bitmap]::new(100, 100, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
    $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
    $graphics.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    $graphics.Clear([System.Drawing.Color]::Transparent)
    $graphics.DrawImage($source, [System.Drawing.Rectangle]::new(0, 0, 100, 100), [System.Drawing.Rectangle]::new($x, $y, $w, $h), [System.Drawing.GraphicsUnit]::Pixel)
    $graphics.Dispose()
    $bitmap.Save((Join-Path $destination ($name + '.png')), [System.Drawing.Imaging.ImageFormat]::Png)
    $bitmap.Dispose()
}
for ($i = 0; $i -lt 6; $i++) {
    Save-Crop "white_$($pieces[$i])_transparent" $xs[$i] 0 165 255
    Save-Crop "black_$($pieces[$i])_transparent" $xs[$i] 255 165 235
    Save-Crop "white_$($pieces[$i])_light" $xs[$i] 502 165 165
    Save-Crop "black_$($pieces[$i])_light" $xs[$i] 681 165 165
    Save-Crop "white_$($pieces[$i])_dark" $xs[$i] 858 165 165
    Save-Crop "black_$($pieces[$i])_dark" $xs[$i] 1030 165 155
}
Save-Crop 'empty_light' 1129 502 155 165
Save-Crop 'empty_dark' 1129 681 155 165
$source.Dispose()
