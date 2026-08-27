# Bachelor Thesis Experiment

This branch contains the modified bsnes version used for the bachelor thesis:

**The Relation between Emulation Precision and Emulation Overhead**

## Experimental modification
The experiment modifies CPU-PPU synchronization by introducing a configurable parameter called `synchronizationSlack`

The relevant changes are located in:

- `experiment.hpp`
- `platform.cpp`
- `cpu.cpp`
- `ppu.cpp`
- `utility.cpp`
- `states.cpp`

## Frame capture

Experimental frames are captured automatically from the emulator's video-output path using a custom frame-capture function.

## Experimental procedure

The experiment uses:

- Air Strike Patrol
- synchronization slack values: 0, 4, 8, 16, 32, 64, 128
- 1000 warm-up frames
- 101 captured frames per configuration

## Analysis

The main analysis script is located in analysis/evaluate.py

The script uses SSIM, PSNR and CIEDE2000 to compare all frames captured by the modified bsnes version.

The script also calculates descriptive statistics such as mean, min and max for all configurations.

## Reproducibility
The version used for the thesis is identified by the tag `thesis-final`.