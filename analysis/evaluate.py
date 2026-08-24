from pathlib import Path
import numpy as np

from PIL import Image
from skimage.metrics import structural_similarity
from skimage.metrics import peak_signal_noise_ratio
from skimage.color import rgb2lab, deltaE_ciede2000

REFERENCE = Path("../bsnes/captures/slack_0")
COMPARISON = Path("../bsnes/captures/slack_32")

ROI = (195, 395, 250, 440)

def crop_roi(image, roi):
    x1, y1, x2, y2 = roi
    return image[y1:y2, x1:x2]

def load_image(path):
    return np.asarray(Image.open(path).convert("RGB"))

reference_frames = sorted(REFERENCE.glob("*.bmp"))
comparison_frames = sorted(COMPARISON.glob("*.bmp"))
if len(reference_frames) != len(comparison_frames):
    raise ValueError(
        f"Different number of frames: "
        f"{len(reference_frames)} vs {len(comparison_frames)}"
    )

def calculate_metrics(reference, comparison):
    # SSIM
    ssim = structural_similarity(
        reference,
        comparison,
        channel_axis=2,
        data_range=255
    )

    # PSNR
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

scores_full = []
scores_roi = []

for ref_path, cmp_path in zip(reference_frames, comparison_frames):

    if ref_path.name != cmp_path.name:
        raise ValueError(
            f"Frame mismatch: {ref_path.name} vs {cmp_path.name}"
        )

    reference = load_image(ref_path)
    comparison = load_image(cmp_path)

    # Full-frame metrics
    full_metrics = calculate_metrics(
        reference,
        comparison
    )

    # ROI metrics
    reference_roi = crop_roi(reference, ROI)
    comparison_roi = crop_roi(comparison, ROI)

    roi_metrics = calculate_metrics(
        reference_roi,
        comparison_roi
    )

    scores_full.append(full_metrics)
    scores_roi.append(roi_metrics)

def summarize(results, label):
    ssim_values = np.array([r["ssim"] for r in results])
    psnr_values = np.array([r["psnr"] for r in results])
    delta_e_values = np.array([r["delta_e_00"] for r in results])

    print(f"\n{label}")
    print(f"SSIM   mean={np.mean(ssim_values):.6f} "
          f"min={np.min(ssim_values):.6f} "
          f"max={np.max(ssim_values):.6f}")

    finite_psnr = psnr_values[np.isfinite(psnr_values)]

    if len(finite_psnr) > 0:
        print(f"PSNR   mean={np.mean(finite_psnr):.2f} "
              f"min={np.min(finite_psnr):.2f} "
              f"max={np.max(finite_psnr):.2f}")
    else:
        print("PSNR   all frames identical (infinite PSNR)")

    print(f"ΔE00   mean={np.mean(delta_e_values):.4f} "
          f"min={np.min(delta_e_values):.4f} "
          f"max={np.max(delta_e_values):.4f}")


summarize(scores_full, "Full-frame results")
summarize(scores_roi, "ROI results")