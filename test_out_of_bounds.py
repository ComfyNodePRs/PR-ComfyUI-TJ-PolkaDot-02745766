"""Test out-of-bounds tolerance for edge placement"""
import numpy as np
from utils.shapes import create_heart, create_circle
from utils.placement import place_shapes_in_region
from PIL import Image


def test_out_of_bounds():
    """Test placement with various out-of-bounds tolerances"""
    print("\n" + "="*60)
    print("TEST: Out-of-Bounds Tolerance")
    print("="*60)
    
    width, height = 614, 1000
    region_mask = np.ones((height, width), dtype=np.float32)
    heart_mask = create_heart(200)
    
    test_cases = [
        (0.0, "no out-of-bounds (default)"),
        (0.3, "30% can be outside"),
        (0.5, "50% can be outside"),
        (0.7, "70% can be outside"),
    ]
    
    for tolerance, description in test_cases:
        print(f"\n{description} (tolerance={tolerance}):")
        
        composite_mask, placements = place_shapes_in_region(
            shape_mask=heart_mask,
            region_mask=region_mask,
            count=80,
            scale_min=0.06,
            scale_max=0.15,
            rotation_min=-30.0,
            rotation_max=30.0,
            overlap_ratio=0.5,
            coverage_min=0.0,
            out_of_bounds_tolerance=tolerance,
            random_seed=42,
        )
        
        print(f"  Result: {len(placements)}/80 shapes placed")
        
        # Count shapes near edges
        positions_x = [p['x'] for p in placements]
        positions_y = [p['y'] for p in placements]
        
        edge_margin = 50
        left_edge = sum(1 for x in positions_x if x < edge_margin)
        right_edge = sum(1 for x in positions_x if x > width - edge_margin)
        top_edge = sum(1 for y in positions_y if y < edge_margin)
        bottom_edge = sum(1 for y in positions_y if y > height - edge_margin)
        
        print(f"  Near edges: left={left_edge}, right={right_edge}, top={top_edge}, bottom={bottom_edge}")
        
        # Save result
        filename = f"test_out_of_bounds_{int(tolerance*10)}.png"
        result_img = Image.fromarray((composite_mask * 255).astype(np.uint8))
        result_img.save(filename)
        print(f"  Saved: {filename}")


def test_edge_coverage():
    """Visualize edge coverage improvement"""
    print("\n" + "="*60)
    print("TEST: Edge Coverage Comparison")
    print("="*60)
    
    width, height = 512, 512
    region_mask = np.ones((height, width), dtype=np.float32)
    circle_mask = create_circle(80)
    
    # Create side-by-side comparison
    print("\nBefore (no out-of-bounds):")
    mask_before, placements_before = place_shapes_in_region(
        shape_mask=circle_mask,
        region_mask=region_mask,
        count=100,
        scale_min=0.08,
        scale_max=0.12,
        rotation_min=0.0,
        rotation_max=0.0,
        overlap_ratio=0.5,
        coverage_min=0.0,
        out_of_bounds_tolerance=0.0,
        random_seed=123,
    )
    print(f"  Placed: {len(placements_before)}/100")
    
    print("\nAfter (50% out-of-bounds allowed):")
    mask_after, placements_after = place_shapes_in_region(
        shape_mask=circle_mask,
        region_mask=region_mask,
        count=100,
        scale_min=0.08,
        scale_max=0.12,
        rotation_min=0.0,
        rotation_max=0.0,
        overlap_ratio=0.5,
        coverage_min=0.0,
        out_of_bounds_tolerance=0.5,
        random_seed=123,
    )
    print(f"  Placed: {len(placements_after)}/100")
    
    # Create side-by-side image
    combined = np.hstack([mask_before, mask_after])
    result_img = Image.fromarray((combined * 255).astype(np.uint8))
    result_img.save("test_edge_coverage_comparison.png")
    print(f"\nSaved: test_edge_coverage_comparison.png (left=before, right=after)")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("Out-of-Bounds Tolerance Testing")
    print("="*60)
    
    test_out_of_bounds()
    test_edge_coverage()
    
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    print("Check output images to verify edge placement improvement")
    print("Higher tolerance should allow shapes near canvas edges")
    print("="*60)
