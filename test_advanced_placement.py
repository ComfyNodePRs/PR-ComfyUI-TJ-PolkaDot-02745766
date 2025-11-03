"""Test script for Advanced Shape Placement"""

import numpy as np
from PIL import Image
import json

from utils.shapes import create_shape
from utils.placement import place_shapes_in_region


def test_advanced_placement():
    """Test the advanced placement function"""
    
    # Create a region mask (e.g., a circular region)
    size = 512
    region_mask = create_shape("circle", size, scale=0.9, feather=20)
    
    # Create a shape mask (e.g., a heart)
    shape_size = 64
    shape_mask = create_shape("heart", shape_size, scale=0.8, feather=2)
    
    # Place shapes
    composite_mask, placements = place_shapes_in_region(
        shape_mask=shape_mask,
        region_mask=region_mask,
        count=30,
        scale_min=0.5,
        scale_max=1.5,
        rotation_min=-45.0,
        rotation_max=45.0,
        overlap_ratio=0.15,
        random_seed=42,
    )
    
    # Print results
    print(f"Successfully placed {len(placements)} shapes")
    print("\nFirst 3 placements:")
    for i, placement in enumerate(placements[:3]):
        print(f"  {i+1}: x={placement['x']}, y={placement['y']}, "
              f"scale={placement['scale']:.2f}, rotation={placement['rotation']:.1f}°")
    
    # Save composite mask
    composite_img = Image.fromarray((composite_mask * 255).astype(np.uint8))
    composite_img.save("test_advanced_composite.png")
    print(f"\nSaved composite mask to test_advanced_composite.png")
    
    # Save region mask for reference
    region_img = Image.fromarray((region_mask * 255).astype(np.uint8))
    region_img.save("test_advanced_region.png")
    print(f"Saved region mask to test_advanced_region.png")
    
    # Save JSON metadata
    with open("test_advanced_metadata.json", "w") as f:
        json.dump(placements, f, indent=2)
    print(f"Saved metadata to test_advanced_metadata.json")
    
    # Create overlay visualization
    overlay = np.stack([region_mask, composite_mask, np.zeros_like(region_mask)], axis=-1)
    overlay_img = Image.fromarray((overlay * 255).astype(np.uint8))
    overlay_img.save("test_advanced_overlay.png")
    print(f"Saved overlay to test_advanced_overlay.png")
    
    return composite_mask, placements


if __name__ == "__main__":
    print("Testing Advanced Shape Placement...\n")
    composite, placements = test_advanced_placement()
    print("\n✓ Test completed successfully!")
