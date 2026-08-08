# audio-qc-toolkit

A Python-based audio quality control toolkit for dialogue, voice recordings, AI voice workflows, and professional post-production.

## Purpose

The toolkit provides automated technical checks for audio assets before they enter a professional post-production or AI voice pipeline.

It is designed around practical problems encountered in dialogue editing, voice production, dubbing, and audio post-production.

## Current Features

- WAV file inspection
- Sample rate detection
- Bit-depth detection
- Channel count detection
- Duration measurement
- Peak level analysis
- RMS level analysis
- Clipping detection
- Silence detection
- Batch analysis of WAV files
- JSON output for pipeline integration
- Command-line interface

## Example Use

Analyse a single WAV file:

```bash
python qc.py recording.wav
