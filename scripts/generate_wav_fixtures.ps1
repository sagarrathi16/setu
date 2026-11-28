# Generate 3 raw spoken RFQ WAV files using Windows SAPI5 before Python 16 kHz PCM + noise shaping.
Add-Type -AssemblyName System.Speech
$outDir = Join-Path $PSScriptRoot "..\backend\fixtures\raw"
New-Item -ItemType Directory -Force -Path $outDir | Out-Null

$clips = @{
    "rfq_ss304_bhiwandi.wav" = "S S 304 pipe chahiye 2 inch Schedule 40, 500 nahi 800 meter, Bhiwandi delivery, 18 percent G S T inclusive."
    "rfq_copper_stale_margin.wav" = "X L P E Copper Armoured 4 Core 25 square m m cable 250 meter Peenya delivery, G S T extra."
    "rfq_flanges_moq_margin.wav" = "S S 304 pipe 1 inch Schedule 40, 120 meter, plus 4 pieces S S 304 2 inch Flange Chakan, 15 percent discount de do."
}

$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer
$synth.Rate = 0
foreach ($k in $clips.Keys) {
    $dest = Join-Path $outDir $k
    $synth.SetOutputToWaveFile($dest)
    $synth.Speak($clips[$k])
    $synth.SetOutputToNull()
}
$synth.Dispose()
Write-Output "Generated raw SAPI5 WAV files in $outDir"
