# This Script performs the analysis of the each configuration compared to the reference configuration (slack 0)
# The metrics CIEDE2000, PSNR and SSIM are applied for each frame
# Descriptive statistics are calculated for each configuration and written into a csv for each configuration
# Finally a summary csv is created containing the data of every configuration

from pathlib import Path
import numpy as np
import csv

from PIL import Image
from skimage.metrics import structural_similarity
from skimage.metrics import peak_signal_noise_ratio
from skimage.color import rgb2lab, deltaE_ciede2000

# Config

CAPTURE_DIR = Path("../captures")
REFERENCE = CAPTURE_DIR / "slack_0"

COMPARISONS = {
    4: CAPTURE_DIR / "slack_4",
    8: CAPTURE_DIR / "slack_8",
    16: CAPTURE_DIR / "slack_16",
    32: CAPTURE_DIR / "slack_32",
    64: CAPTURE_DIR / "slack_64",
    128: CAPTURE_DIR / "slack_128",
}

RESULTS_DIR = Path("results")
RESULTS_DIR.mkdir(exist_ok=True)

ROI = (195, 395, 250, 440)

# Helper functions for the images

def crop_roi(image, roi):
    x1, y1, x2, y2 = roi
    return image[y1:y2, x1:x2]

def load_image(path):
    return np.asarray(Image.open(path).convert("RGB"))


# Metric calculation

def calculate_metrics(reference, comparison):
    # SSIM
    ssim = structural_similarity(
        reference,
        comparison,
        channel_axis=2,
        data_range=255
    )

    # PSNR
    # Identical images have a infinite PSNR score
    psnr = peak_signal_noise_ratio(
        reference,
        comparison,
        data_range=255
    )

    # CIEDE2000 / Delta E 00
    reference_lab = rgb2lab(reference)
    comparison_lab = rgb2lab(comparison)

    delta_e_map = deltaE_ciede2000(
        reference_lab,
        comparison_lab
    )

    mean_delta_e = np.mean(delta_e_map)

    return {
        "ssim": ssim,
        "psnr": psnr,
        "delta_e_00": mean_delta_e
    }

# Compare single synchronization configuration

def compare_configuration(slack, comparison_dir):

    reference_frames = sorted(REFERENCE.glob("*.bmp"))
    comparison_frames = sorted(comparison_dir.glob("*.bmp"))

    if len(reference_frames) == 0:
        raise ValueError(
            f"No reference frames found in {REFERENCE}"
        )

    if len(reference_frames) != len(comparison_frames):
        raise ValueError(
            f"Different number of frames for slack {slack}: "
            f"{len(reference_frames)} reference vs "
            f"{len(comparison_frames)} comparison"
        )

    results = []

    for ref_path, cmp_path in zip(
        reference_frames,
        comparison_frames
    ):

        if ref_path.name != cmp_path.name:
            raise ValueError(
                f"Frame mismatch for slack {slack}: "
                f"{ref_path.name} vs {cmp_path.name}"
            )

        reference = load_image(ref_path)
        comparison = load_image(cmp_path)

        if reference.shape != comparison.shape:
            raise ValueError(
                f"Image shape mismatch for {ref_path.name}: "
                f"{reference.shape} vs {comparison.shape}"
            )

        # Full-frame metrics
        full = calculate_metrics(
            reference,
            comparison
        )

        # ROI
        reference_roi = crop_roi(
            reference,
            ROI
        )

        comparison_roi = crop_roi(
            comparison,
            ROI
        )

        roi = calculate_metrics(
            reference_roi,
            comparison_roi
        )

        results.append({
            "slack": slack,
            "frame": ref_path.stem,

            "ssim_full": full["ssim"],
            "psnr_full": full["psnr"],
            "delta_e_00_full": full["delta_e_00"],

            "ssim_roi": roi["ssim"],
            "psnr_roi": roi["psnr"],
            "delta_e_00_roi": roi["delta_e_00"],
        })

    return results

# Summary helper functions

def calculate_summary(results, slack):

    summary = {
        "slack": slack,
        "frames": len(results)
    }

    for region in ["full", "roi"]:

        ssim_values = np.array([
            r[f"ssim_{region}"]
            for r in results
        ])

        psnr_values = np.array([
            r[f"psnr_{region}"]
            for r in results
        ])

        delta_e_values = np.array([
            r[f"delta_e_00_{region}"]
            for r in results
        ])

        finite_psnr = psnr_values[
            np.isfinite(psnr_values)
        ]

        identical_frames = np.sum(
            np.isinf(psnr_values)
        )

        summary[f"ssim_{region}_mean"] = np.mean(
            ssim_values
        )
        summary[f"ssim_{region}_min"] = np.min(
            ssim_values
        )
        summary[f"ssim_{region}_max"] = np.max(
            ssim_values
        )

        if len(finite_psnr) > 0:
            summary[
                f"psnr_{region}_finite_mean"
            ] = np.mean(finite_psnr)

            summary[
                f"psnr_{region}_finite_min"
            ] = np.min(finite_psnr)

            summary[
                f"psnr_{region}_finite_max"
            ] = np.max(finite_psnr)
        else:
            summary[
                f"psnr_{region}_finite_mean"
            ] = np.nan

            summary[
                f"psnr_{region}_finite_min"
            ] = np.nan

            summary[
                f"psnr_{region}_finite_max"
            ] = np.nan

        summary[
            f"psnr_{region}_infinite_frames"
        ] = int(identical_frames)

        summary[
            f"delta_e_00_{region}_mean"
        ] = np.mean(delta_e_values)

        summary[
            f"delta_e_00_{region}_min"
        ] = np.min(delta_e_values)

        summary[
            f"delta_e_00_{region}_max"
        ] = np.max(delta_e_values)

    return summary

# CSV Output

def save_csv(path, rows):

    if not rows:
        return

    with open(
        path,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=rows[0].keys()
        )

        writer.writeheader()
        writer.writerows(rows)

# Print Summary

def print_summary(summary):

    slack = summary["slack"]

    print(f"\n{'=' * 50}")
    print(f"Synchronization slack: {slack}")
    print(f"{'=' * 50}")

    for region in ["full", "roi"]:

        label = (
            "Full-frame"
            if region == "full"
            else "ROI"
        )

        print(f"\n{label}")

        print(
            f"SSIM   "
            f"mean={summary[f'ssim_{region}_mean']:.6f} "
            f"min={summary[f'ssim_{region}_min']:.6f} "
            f"max={summary[f'ssim_{region}_max']:.6f}"
        )

        infinite = summary[
            f"psnr_{region}_infinite_frames"
        ]

        finite_mean = summary[
            f"psnr_{region}_finite_mean"
        ]

        if np.isnan(finite_mean):
            print(
                "PSNR   all frames identical "
                "(infinite PSNR)"
            )
        else:
            print(
                f"PSNR   finite mean={finite_mean:.2f} "
                f"min={summary[f'psnr_{region}_finite_min']:.2f} "
                f"max={summary[f'psnr_{region}_finite_max']:.2f} "
                f"| infinite frames={infinite}"
            )

        print(
            f"ΔE00   "
            f"mean={summary[f'delta_e_00_{region}_mean']:.4f} "
            f"min={summary[f'delta_e_00_{region}_min']:.4f} "
            f"max={summary[f'delta_e_00_{region}_max']:.4f}"
        )


# Run complete experiment analysis

all_results = []
all_summaries = []

for slack, comparison_dir in COMPARISONS.items():

    print(
        f"\nProcessing slack {slack}: "
        f"{comparison_dir}"
    )

    results = compare_configuration(
        slack,
        comparison_dir
    )

    summary = calculate_summary(
        results,
        slack
    )

    all_results.extend(results)
    all_summaries.append(summary)

    save_csv(
        RESULTS_DIR / f"slack_{slack}.csv",
        results
    )

    print_summary(summary)


# One file containing every individual frame
save_csv(
    RESULTS_DIR / "all_frames.csv",
    all_results
)

# One row per synchronization configuration
save_csv(
    RESULTS_DIR / "summary.csv",
    all_summaries
)

print(
    f"\nResults written to "
    f"{RESULTS_DIR.resolve()}"
)