"""Simple test script for shape generation (no torch required)"""

import numpy as np
from PIL import Image
import os

# Import our utilities
from utils.shapes import create_circle, create_heart, create_star, create_diamond
from utils.masking import rotate_mask
from utils.placement import create_multi_shape_mask


def save_mask_as_image(mask: np.ndarray, filename: str):
    """Save mask as PNG image"""
    mask_uint8 = (mask * 255).astype(np.uint8)
    img = Image.fromarray(mask_uint8, mode='L')
    img.save(filename)
    print(f"Saved: {filename}")


def test_basic_shapes():
    """Test basic shape generation"""
    print("Testing basic shapes...")

    size = 256

    # Test circle
    circle = create_circle(size, diameter_ratio=0.8, feather=5)
    save_mask_as_image(circle, "test_circle.png")

    # Test heart
    heart = create_heart(size, scale=0.7, feather=5)
    save_mask_as_image(heart, "test_heart.png")

    # Test star
    star = create_star(size, points=5, scale=0.7, feather=5)
    save_mask_as_image(star, "test_star.png")

    # Test diamond
    diamond = create_diamond(size, scale=0.7, feather=5)
    save_mask_as_image(diamond, "test_diamond.png")


def test_rotation():
    """Test shape rotation"""
    print("\nTesting rotation...")

    size = 256
    heart = create_heart(size, scale=0.7, feather=0)

    # Rotate 45 degrees
    rotated, offset = rotate_mask(heart, 45, expand=False)
    save_mask_as_image(rotated, "test_heart_rotated45.png")

    # Rotate 90 degrees
    rotated, offset = rotate_mask(heart, 90, expand=False)
    save_mask_as_image(rotated, "test_heart_rotated90.png")


def test_multi_shape_placement():
    """Test multi-shape placement"""
    print("\nTesting multi-shape placement...")

    # Random pattern
    mask, count = create_multi_shape_mask(
        width=512,
        height=512,
        shape_type="circle",
        count=30,
        size_min=30,
        size_max=80,
        rotation_min=-45,
        rotation_max=45,
        overlap_tolerance=0.15,
        pattern="random",
        spacing=10,
        feather=2,
        random_seed=42,
        scale=0.8,
    )
    save_mask_as_image(mask, "test_multi_random.png")
    print(f"  Placed {count} shapes (random pattern)")

    # Grid pattern
    mask, count = create_multi_shape_mask(
        width=512,
        height=512,
        shape_type="heart",
        count=25,
        size_min=40,
        size_max=60,
        rotation_min=-30,
        rotation_max=30,
        overlap_tolerance=0.1,
        pattern="grid",
        spacing=10,
        feather=3,
        random_seed=123,
        scale=0.75,
    )
    save_mask_as_image(mask, "test_multi_grid.png")
    print(f"  Placed {count} shapes (grid pattern)")

    # Scattered pattern
    mask, count = create_multi_shape_mask(
        width=512,
        height=512,
        shape_type="star",
        count=20,
        size_min=35,
        size_max=70,
        rotation_min=-180,
        rotation_max=180,
        overlap_tolerance=0.05,
        pattern="scattered",
        spacing=40,
        feather=1,
        random_seed=999,
        scale=0.8,
    )
    save_mask_as_image(mask, "test_multi_scattered.png")
    print(f"  Placed {count} shapes (scattered pattern)")


def main():
    print("=" * 60)
    print("PolkaDot Shape Generation Tests")
    print("=" * 60)

    test_basic_shapes()
    test_rotation()
    test_multi_shape_placement()

    print("\n" + "=" * 60)
    print("All tests completed!")
    print("Check the generated PNG files in the current directory.")
    print("=" * 60)


if __name__ == "__main__":
    main()
