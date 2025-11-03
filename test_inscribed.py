"""Test if shapes are properly inscribed in circles"""

import numpy as np
from PIL import Image, ImageDraw
from utils.shapes import create_circle, create_heart, create_star, create_diamond, create_square, create_hexagon, create_triangle

def save_mask_as_image(mask: np.ndarray, filename: str):
    """Save mask as PNG image"""
    mask_uint8 = (mask * 255).astype(np.uint8)
    img = Image.fromarray(mask_uint8, mode='L')
    img.save(filename)
    print(f"Saved: {filename}")


def overlay_with_circle(shape_mask: np.ndarray, filename: str):
    """Overlay shape with its circumscribed circle"""
    size = shape_mask.shape[0]

    # Create RGB image
    img = Image.new('RGB', (size, size), (0, 0, 0))

    # Convert shape to RGB (white)
    shape_rgb = (shape_mask * 255).astype(np.uint8)
    for i in range(size):
        for j in range(size):
            if shape_rgb[i, j] > 128:
                img.putpixel((j, i), (255, 255, 255))

    # Draw circle outline
    draw = ImageDraw.Draw(img)
    radius = size / 2
    center = size / 2
    left = center - radius
    top = center - radius
    right = center + radius
    bottom = center + radius

    # Draw red circle outline
    draw.ellipse([left, top, right, bottom], outline=(255, 0, 0), width=3)

    img.save(filename)
    print(f"Saved overlay: {filename}")


def main():
    print("=" * 60)
    print("Testing Shape Inscriptions")
    print("=" * 60)

    size = 512
    scale = 1.0  # Full scale to test maximum extent

    shapes = {
        "circle": create_circle(size, diameter_ratio=scale, feather=0),
        "heart": create_heart(size, scale=scale, feather=0),
        "star": create_star(size, scale=scale, feather=0),
        "diamond": create_diamond(size, scale=scale, feather=0),
        "square": create_square(size, scale=scale, feather=0),
        "hexagon": create_hexagon(size, scale=scale, feather=0),
        "triangle": create_triangle(size, scale=scale, feather=0),
    }

    for name, mask in shapes.items():
        # Save plain mask
        save_mask_as_image(mask, f"test_inscribed_{name}.png")

        # Save with circle overlay
        overlay_with_circle(mask, f"test_inscribed_{name}_overlay.png")

    print("\n" + "=" * 60)
    print("Test complete! Check overlay images.")
    print("Shapes should fit perfectly within the red circles.")
    print("=" * 60)


if __name__ == "__main__":
    main()
