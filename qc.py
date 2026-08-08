import argparse
import json
import math
import wave
from pathlib import Path


def pcm_samples(raw_data, sample_width):
    """Convert PCM byte data to normalised floating-point samples."""
    if sample_width == 1:
        return [(b - 128) / 128.0 for b in raw_data]

    if sample_width == 2:
        samples = []
        for i in range(0, len(raw_data), 2):
            value = int.from_bytes(raw_data[i:i + 2], "little", signed=True)
            samples.append(value / 32768.0)
        return samples

    if sample_width == 3:
        samples = []
        for i in range(0, len(raw_data), 3):
            chunk = raw_data[i:i + 3]
            value = int.from_bytes(
                chunk + (b"\xff" if chunk[2] & 0x80 else b"\x00"),
                "little",
                signed=True,
            )
            samples.append(value / 8388608.0)
        return samples

    if sample_width == 4:
        samples = []
        for i in range(0, len(raw_data), 4):
            value = int.from_bytes(raw_data[i:i + 4], "little", signed=True)
            samples.append(value / 2147483648.0)
        return samples

    raise ValueError(f"Unsupported PCM sample width: {sample_width} bytes")


def calculate_rms(samples):
    if not samples:
        return 0.0

    mean_square = sum(sample * sample for sample in samples) / len(samples)
    return math.sqrt(mean_square)


def dbfs(value):
    if value <= 0:
        return float("-inf")
    return 20 * math.log10(value)


def analyse_wav(file_path):
    """Analyse a WAV file and return useful audio QC measurements."""

    with wave.open(str(file_path), "rb") as audio:
        channels = audio.getnchannels()
        sample_rate = audio.getframerate()
        sample_width = audio.getsampwidth()
        frame_count = audio.getnframes()
        raw_data = audio.readframes(frame_count)

    samples = pcm_samples(raw_data, sample_width)

    peak = max((abs(sample) for sample in samples), default=0.0)
    rms = calculate_rms(samples)

    clipping_threshold = 0.999
    clipping_samples = sum(
        1 for sample in samples if abs(sample) >= clipping_threshold
    )

    silence_threshold = 0.001
    silent_samples = sum(
        1 for sample in samples if abs(sample) <= silence_threshold
    )

    duration = frame_count / sample_rate if sample_rate else 0

    return {
        "file": file_path.name,
        "format": "WAV / PCM",
        "duration_seconds": round(duration, 3),
        "sample_rate_hz": sample_rate,
        "channels": channels,
        "bit_depth": sample_width * 8,
        "peak_dbfs": round(dbfs(peak), 2),
        "rms_dbfs": round(dbfs(rms), 2),
        "clipping_samples": clipping_samples,
        "silent_samples": silent_samples,
        "clipping_detected": clipping_samples > 0,
    }


def main():
    parser = argparse.ArgumentParser(
        description="Audio QC toolkit for dialogue and voice recordings."
    )

    parser.add_argument(
        "input",
        help="Path to a WAV file or folder containing WAV files."
    )

    parser.add_argument(
        "--json",
        action="store_true",
        help="Output results as JSON."
    )

    args = parser.parse_args()
    input_path = Path(args.input)

    if input_path.is_file():
        files = [input_path]
    elif input_path.is_dir():
        files = sorted(input_path.glob("*.wav"))
    else:
        raise FileNotFoundError(f"Input not found: {input_path}")

    if not files:
        print("No WAV files found.")
        return

    results = []

    for file_path in files:
        try:
            results.append(analyse_wav(file_path))
        except Exception as error:
            results.append({
                "file": file_path.name,
                "error": str(error),
            })

    if args.json:
        print(json.dumps(results, indent=2))
        return

    print("\nAUDIO QC REPORT")
    print("=" * 60)

    for result in results:
        print(f"\nFile: {result['file']}")

        if "error" in result:
            print(f"ERROR: {result['error']}")
            continue

        print(f"Duration:       {result['duration_seconds']} sec")
        print(f"Sample rate:    {result['sample_rate_hz']} Hz")
        print(f"Channels:       {result['channels']}")
        print(f"Bit depth:      {result['bit_depth']}-bit")
        print(f"Peak:           {result['peak_dbfs']} dBFS")
        print(f"RMS:            {result['rms_dbfs']} dBFS")
        print(f"Clipping:       {'YES' if result['clipping_detected'] else 'No'}")
        print(f"Silent samples: {result['silent_samples']}")


if __name__ == "__main__":
    main()
