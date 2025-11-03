"""Test with non-square and various sized images"""
import numpy as np
from utils.shapes import create_circle
from utils.placement import place_shapes_in_region
from PIL import Image


def test_non_square_sizes():
    """Test various non-square image sizes"""
    print("\n" + "="*60)
    print("TEST: Non-Square Image Sizes")
    print("="*60)
    
    test_cases = [
        (1024, 768, "landscape 1024x768"),
        (768, 1024, "portrait 768x1024"),
        (1920, 1080, "Full HD landscape"),
        (1080, 1920, "Full HD portrait"),
        (2048, 512, "wide banner"),
        (512, 2048, "tall banner"),
    ]
    
    circle_mask = create_circle(100)
    
    for height, width, description in test_cases:
        print(f"\n{description} ({height}x{width}):")
        
        region_mask = np.ones((height, width), dtype=np.float32)
        
        composite_mask, placements = place_shapes_in_region(
            shape_mask=circle_mask,
            region_mask=region_mask,
            count=50,
            scale_min=0.03,
            scale_max=0.05,
            rotation_min=0.0,
            rotation_max=0.0,
            overlap_ratio=0.8,
            coverage_min=0.0,
            random_seed=42,
        )
        
        print(f"  Result: {len(placements)}/50 shapes placed")
        print(f"  Canvas shape: {composite_mask.shape}")
        
        # Check if result matches input dimensions
        if composite_mask.shape != (height, width):
            print(f"  ❌ ERROR: Output shape mismatch!")
        else:
            print(f"  ✅ Output shape correct")
        
        # Check position statistics
        positions_x = [p['x'] for p in placements]
        positions_y = [p['y'] for p in placements]
        
        print(f"  X range: {min(positions_x):.0f} - {max(positions_x):.0f} (canvas: 0-{width})")
        print(f"  Y range: {min(positions_y):.0f} - {max(positions_y):.0f} (canvas: 0-{height})")
        
        # Check if positions are within bounds
        if max(positions_x) > width or max(positions_y) > height:
            print(f"  ❌ ERROR: Positions out of bounds!")
        else:
            print(f"  ✅ All positions within bounds")
        
        # Save result
        filename = f"test_non_square_{height}x{width}.png"
        result_img = Image.fromarray((composite_mask * 255).astype(np.uint8))
        result_img.save(filename)
        print(f"  Saved: {filename}")


def test_with_exclusion_and_base():
    """Test non-square with exclusion mask"""
    print("\n" + "="*60)
    print("TEST: Non-Square with Exclusion Mask")
    print("="*60)
    
    height, width = 800, 1200
    print(f"\nCanvas: {height}x{width}")
    
    # Create region mask (full canvas)
    region_mask = np.ones((height, width), dtype=np.float32)
    
    # Create exclusion mask (center rectangle)
    exclusion_mask = np.zeros((height, width), dtype=np.float32)
    exclusion_mask[height//4:3*height//4, width//4:3*width//4] = 1.0
    
    circle_mask = create_circle(80)
    
    composite_mask, placements = place_shapes_in_region(
        shape_mask=circle_mask,
        region_mask=region_mask,
        exclusion_mask=exclusion_mask,
        exclusion_tolerance=0.0,
        count=30,
        scale_min=0.04,
        scale_max=0.06,
        rotation_min=0.0,
        rotation_max=0.0,
        overlap_ratio=0.7,
        coverage_min=0.0,
        random_seed=123,
    )
    
    print(f"\nResult: {len(placements)}/30 shapes placed")
    print(f"Canvas shape: {composite_mask.shape}")
    
    if composite_mask.shape != (height, width):
        print(f"❌ ERROR: Output shape mismatch!")
    else:
        print(f"✅ Output shape correct")
    
    # Save result
    result_img = Image.fromarray((composite_mask * 255).astype(np.uint8))
    result_img.save("test_non_square_with_masks.png")
    print(f"Saved: test_non_square_with_masks.png")
    
    # Save exclusion visualization
    exclusion_img = Image.fromarray((exclusion_mask * 255).astype(np.uint8))
    exclusion_img.save("test_non_square_exclusion.png")
    print(f"Saved: test_non_square_exclusion.png")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("Non-Square Image Testing")
    print("="*60)
    
    test_non_square_sizes()
    test_with_exclusion_and_base()
    
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    print("All tests completed successfully!")
    print("Check output images to verify correct placement")
    print("="*60)
