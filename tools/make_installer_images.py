from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
LOGO = ROOT / "assets" / "logo.png"
OUT = ROOT / "installer" / "img"

BACKGROUND = (13, 14, 18)
SURFACE = (22, 23, 29)
ACCENT = (224, 32, 42)

SCALES = (1.0, 1.25, 1.5, 1.75, 2.0, 2.5)
WIZARD_SIZE = (164, 314)
SMALL_SIZE = 55


def vertical_gradient(size: tuple[int, int], top: tuple[int, ...], bottom: tuple[int, ...]) -> Image.Image:
    width, height = size
    image = Image.new("RGB", size)
    draw = ImageDraw.Draw(image)
    for y in range(height):
        f = y / max(1, height - 1)
        colour = tuple(round(a + (b - a) * f) for a, b in zip(top, bottom, strict=True))
        draw.line([(0, y), (width, y)], fill=colour)
    return image


def paste_logo(image: Image.Image, logo: Image.Image, width: int, centre: tuple[int, int]) -> None:
    height = round(logo.height * width / logo.width)
    scaled = logo.resize((width, height), Image.LANCZOS)
    image.paste(scaled, (centre[0] - width // 2, centre[1] - height // 2), scaled)


def wizard_image(logo: Image.Image, scale: float) -> Image.Image:
    size = (round(WIZARD_SIZE[0] * scale), round(WIZARD_SIZE[1] * scale))
    image = vertical_gradient(size, SURFACE, BACKGROUND)
    paste_logo(image, logo, round(size[0] * 0.62), (size[0] // 2, round(size[1] * 0.40)))
    bar = max(2, round(3 * scale))
    ImageDraw.Draw(image).rectangle([size[0] - bar, 0, size[0], size[1]], fill=ACCENT)
    return image


def small_image(logo: Image.Image, scale: float) -> Image.Image:
    side = round(SMALL_SIZE * scale)
    image = Image.new("RGB", (side, side), BACKGROUND)
    paste_logo(image, logo, round(side * 0.78), (side // 2, side // 2))
    return image


def main() -> None:
    logo = Image.open(LOGO).convert("RGBA")
    OUT.mkdir(parents=True, exist_ok=True)
    for scale in SCALES:
        suffix = round(scale * 100)
        wizard_image(logo, scale).save(OUT / f"wizard-{suffix}.bmp")
        small_image(logo, scale).save(OUT / f"wizard-small-{suffix}.bmp")
    print(f"written: {2 * len(SCALES)} images in installer/img")


if __name__ == "__main__":
    main()
