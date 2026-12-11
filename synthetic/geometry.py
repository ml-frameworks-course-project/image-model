from dataclasses import dataclass
import math

from PIL import Image


@dataclass(frozen=True)
class TransformedObject:
    image: Image.Image
    mask: Image.Image
    position: tuple[int, int]
    bbox: tuple[int, int, int, int]


def transform_object(
    image: Image.Image,
    mask: Image.Image,
    *,
    angle: float = 0,
    scale: float = 1,
    position: tuple[int, int] = (0, 0),
    canvas_size: tuple[int, int] | None = None,
    mask_threshold: int = 128,
) -> TransformedObject:
    if image.size != mask.size:
        raise ValueError("image and mask must have the same size")
    if not math.isfinite(angle) or not math.isfinite(scale) or scale <= 0:
        raise ValueError("angle must be finite and scale must be finite and positive")
    if not isinstance(mask_threshold, int) or not 1 <= mask_threshold <= 255:
        raise ValueError("mask_threshold must be an integer between 1 and 255")
    if len(position) != 2 or any(type(v) is not int for v in position):
        raise ValueError("position must contain two integer coordinates")
    if canvas_size is not None and (len(canvas_size) != 2 or any(type(v) is not int or v <= 0 for v in canvas_size)):
        raise ValueError("canvas_size must contain two positive integers")

    binary = mask.convert("L").point(lambda value: 255 if value >= mask_threshold else 0)
    if binary.getbbox() is None:
        raise ValueError("mask contains no foreground pixels")
    rgba = image.convert("RGBA")
    alpha = Image.composite(rgba.getchannel("A"), Image.new("L", rgba.size), binary)
    rgba.putalpha(alpha)
    size = tuple(max(1, round(dimension * scale)) for dimension in image.size)
    rgba = rgba.resize(size, Image.Resampling.BICUBIC)
    binary = binary.resize(size, Image.Resampling.NEAREST)
    rgba = rgba.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
    binary = binary.rotate(angle, resample=Image.Resampling.NEAREST, expand=True)
    bounds = binary.getbbox()
    if bounds is None:
        raise ValueError("object disappeared during transformation")
    left, top, right, bottom = bounds
    x, y = position
    bbox = (x + left, y + top, right - left, bottom - top)
    if canvas_size and (bbox[0] < 0 or bbox[1] < 0 or bbox[0] + bbox[2] > canvas_size[0] or bbox[1] + bbox[3] > canvas_size[1]):
        raise ValueError("transformed object does not fit inside destination canvas")
    return TransformedObject(rgba, binary, position, bbox)
