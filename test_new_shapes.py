"""Test new shape variations"""

import numpy as np
from PIL import Image

from utils.shapes import (
    create_square,
    create_hexagon,
    create_triangle,
    create_cross,
    create_moon,
    create_flower,
)


def save_mask_as_image(mask: np.ndarray, filename: str):
    """Save mask as PNG image"""
    mask_uint8 = (mask * 255).astype(np.uint8)
    img = Image.fromarray(mask_uint8, mode='L')
    img.save(filename)
    print(f"Saved: {filename}")


def main():
    print("=" * 60)
    print("Testing New Shape Variations")
    print("=" * 60)

    size = 256

    # Test square
    square = create_square(size, scale=0.7, feather=3)
    save_mask_as_image(square, "test_square.png")

    # Test hexagon
    hexagon = create_hexagon(size, scale=0.7, feather=3)
    save_mask_as_image(hexagon, "test_hexagon.png")

    # Test triangle
    triangle = create_triangle(size, scale=0.7, feather=3)
    save_mask_as_image(triangle, "test_triangle.png")

    # Test cross
    cross = create_cross(size, scale=0.7, feather=3)
    save_mask_as_image(cross, "test_cross.png")

    # Test moon (crescent)
    moon = create_moon(size, scale=0.7, crescent=0.4, feather=3)
    save_mask_as_image(moon, "test_moon.png")

    # Test flower (5 petals)
    flower5 = create_flower(size, petals=5, scale=0.7, feather=3)
    save_mask_as_image(flower5, "test_flower5.png")

    # Test flower (8 petals)
    flower8 = create_flower(size, petals=8, scale=0.7, feather=3)
    save_mask_as_image(flower8, "test_flower8.png")

    print("\n" + "=" * 60)
    print("All new shapes tested successfully!")
    print("=" * 60)


if __name__ == "__main__":
    main()
