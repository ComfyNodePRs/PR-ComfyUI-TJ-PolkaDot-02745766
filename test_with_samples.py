"""Test with ComfyUI sample images"""

import numpy as np
from PIL import Image
import json

from utils.shapes import create_shape
from utils.placement import place_shapes_in_region


def test_with_samples():
    """Test with the provided sample images"""
    
    print("=" * 60)
    print("Testing with sample images")
    print("=" * 60)
    
    # Load the mask image (ComfyUI_00048M_.png)
    try:
        mask_img = Image.open("ComfyUI_00048M_.png").convert('L')
        print(f"\n✓ Loaded region mask: {mask_img.size}")
    except Exception as e:
        print(f"\n✗ Failed to load mask: {e}")
        return
    
    # Convert to numpy array (0-1 range)
    region_mask = np.array(mask_img).astype(np.float32) / 255.0
    print(f"  Shape: {region_mask.shape}")
    print(f"  Value range: {region_mask.min():.3f} - {region_mask.max():.3f}")
    print(f"  Valid pixels (>0.5): {np.sum(region_mask > 0.5)}")
    
    # Create a simple circle shape for testing
    shape_size = 64
    shape_mask = create_shape("circle", shape_size, scale=0.8, feather=2)
    print(f"\n✓ Created shape mask: {shape_mask.shape}")
    
    # Test 1: Small count, should be fast
    print("\n" + "=" * 60)
    print("TEST 1: Small count (10 shapes)")
    print("=" * 60)
    
    composite1, placements1 = place_shapes_in_region(
        shape_mask=shape_mask,
        region_mask=region_mask,
        count=10,
        scale_min=0.05,
        scale_max=0.15,
        rotation_min=-45.0,
        rotation_max=45.0,
        overlap_ratio=0.15,
        coverage_min=0.5,
        random_seed=42,
        max_attempts=500,
    )
    
    # Save result
    composite_img1 = Image.fromarray((composite1 * 255).astype(np.uint8))
    composite_img1.save("test_sample_10.png")
    print(f"\n✓ Saved test_sample_10.png")
    
    # Test 2: Medium count
    print("\n" + "=" * 60)
    print("TEST 2: Medium count (30 shapes)")
    print("=" * 60)
    
    composite2, placements2 = place_shapes_in_region(
        shape_mask=shape_mask,
        region_mask=region_mask,
        count=30,
        scale_min=0.05,
        scale_max=0.15,
        rotation_min=-45.0,
        rotation_max=45.0,
        overlap_ratio=0.2,  # Increased from 0.15 to allow more overlap
        coverage_min=0.5,
        random_seed=42,
        max_attempts=5000,  # Increased
    )
    
    # Save result
    composite_img2 = Image.fromarray((composite2 * 255).astype(np.uint8))
    composite_img2.save("test_sample_30.png")
    print(f"\n✓ Saved test_sample_30.png")
    
    # Save metadata
    with open("test_sample_metadata.json", "w") as f:
        json.dump(placements2, f, indent=2)
    print(f"✓ Saved test_sample_metadata.json")
    
    # Test 3: Large count
    print("\n" + "=" * 60)
    print("TEST 3: Large count (100 shapes)")
    print("=" * 60)
    
    composite3, placements3 = place_shapes_in_region(
        shape_mask=shape_mask,
        region_mask=region_mask,
        count=100,
        scale_min=0.05,
        scale_max=0.15,
        rotation_min=-180.0,
        rotation_max=180.0,
        overlap_ratio=0.2,
        coverage_min=0.5,
        random_seed=123,
        max_attempts=10000,
    )
    
    # Save result
    composite_img3 = Image.fromarray((composite3 * 255).astype(np.uint8))
    composite_img3.save("test_sample_100.png")
    print(f"\n✓ Saved test_sample_100.png")
    
    # Create overlay with original image
    try:
        original_img = Image.open("ComfyUI_00048.jpg").convert('RGB')
        original_np = np.array(original_img).astype(np.float32) / 255.0
        
        # Resize composite to match original if needed
        if composite2.shape != region_mask.shape:
            composite_resized = composite2
        else:
            composite_resized = composite2
        
        # Ensure same size
        if original_np.shape[:2] != composite_resized.shape:
            from PIL import Image as PILImage
            comp_img = PILImage.fromarray((composite_resized * 255).astype(np.uint8))
            comp_img = comp_img.resize((original_np.shape[1], original_np.shape[0]), PILImage.BILINEAR)
            composite_resized = np.array(comp_img).astype(np.float32) / 255.0
        
        # Create overlay: show shapes in bright color
        overlay = original_np.copy()
        mask_expanded = np.expand_dims(composite_resized, axis=-1)
        overlay = overlay * (1 - mask_expanded * 0.5) + np.array([1.0, 0.5, 0.5]) * mask_expanded * 0.5
        
        overlay_img = Image.fromarray((overlay * 255).astype(np.uint8))
        overlay_img.save("test_sample_overlay.png")
        print(f"✓ Saved test_sample_overlay.png")
    except Exception as e:
        print(f"✗ Could not create overlay: {e}")
    
    print("\n" + "=" * 60)
    print("Testing complete!")
    print("=" * 60)


if __name__ == "__main__":
    test_with_samples()
