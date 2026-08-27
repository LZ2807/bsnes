# This script was used to created an image which highlights the ROI in different frames
# This was used to find the suitable coordinates for the ROI in the thesis

from PIL import ImageDraw

from pathlib import Path
import numpy as np

from PIL import Image
ROI = (195, 395, 250, 440)


REFERENCE = Path("../captures/slack_0")
COMPARISON = Path("../captures/slack_16")


def load_image(path):
    return np.asarray(Image.open(path).convert("RGB"))

reference_frames = sorted(REFERENCE.glob("*.bmp"))
comparison_frames = sorted(COMPARISON.glob("*.bmp"))
if len(reference_frames) != len(comparison_frames):
    raise ValueError(
        f"Different number of frames: "
        f"{len(reference_frames)} vs {len(comparison_frames)}"
    )
scores = []

image = Image.open(comparison_frames[100]).convert("RGB")

draw = ImageDraw.Draw(image)

x1, y1, x2, y2 = ROI
draw.rectangle((x1, y1, x2, y2), outline="red", width=2)

image.save("roi_preview_test.bmp")