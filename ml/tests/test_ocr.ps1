$imagePath = $args[0]
if (-not (Test-Path $imagePath)) {
    Write-Error "File not found: $imagePath"
    exit 1
}

$fullPath = (Resolve-Path $imagePath).Path

[Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime] | Out-Null
[Windows.Media.Ocr.OcrEngine, Windows.Media.Ocr, ContentType = WindowsRuntime] | Out-Null
[Windows.Graphics.Imaging.BitmapDecoder, Windows.Graphics.Imaging, ContentType = WindowsRuntime] | Out-Null

# Helper to await async WinRT tasks
Add-Type -TypeDefinition @"
using System;
using System.Threading.Tasks;
using Windows.Foundation;

public static class AsyncHelper {
    public static T Await<T>(IAsyncOperation<T> op) {
        return op.AsTask().GetAwaiter().GetResult();
    }
}
"@ -ReferencedAssemblies @(
    "System.Runtime.WindowsRuntime",
    [Windows.Storage.StorageFile].Assembly.Location
)

try {
    $fileTask = [Windows.Storage.StorageFile]::GetFileFromPathAsync($fullPath)
    $file = [AsyncHelper]::Await($fileTask)

    $streamTask = $file.OpenAsync([Windows.Storage.FileAccessMode]::Read)
    $stream = [AsyncHelper]::Await($streamTask)

    $decoderTask = [Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)
    $decoder = [AsyncHelper]::Await($decoderTask)

    $bitmapTask = $decoder.GetSoftwareBitmapAsync()
    $bitmap = [AsyncHelper]::Await($bitmapTask)

    $engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()
    if (-not $engine) {
        $engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage([Windows.Globalization.Language]::new("en-US"))
    }

    $ocrTask = $engine.RecognizeAsync($bitmap)
    $result = [AsyncHelper]::Await($ocrTask)

    Write-Output $result.Text
} catch {
    Write-Error "OCR Error: $_"
    exit 1
}
