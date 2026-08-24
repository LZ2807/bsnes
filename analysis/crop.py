from PIL import ImageDraw

from pathlib import Path
import numpy as np

from PIL import Image
from skimage.metrics import structural_similarity
ROI = (195, 395, 250, 440)


REFERENCE = Path("../bsnes/captures/slack_0")
COMPARISON = Path("../bsnes/captures/slack_32")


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

image = Image.open(reference_frames[18]).convert("RGB")

draw = ImageDraw.Draw(image)

x1, y1, x2, y2 = ROI
draw.rectangle((x1, y1, x2, y2), outline="red", width=2)

image.save("roi_preview.bmp")