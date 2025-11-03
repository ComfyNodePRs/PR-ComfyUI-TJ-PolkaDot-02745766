"""Test random distribution of shape placement"""
import numpy as np
from utils.shapes import create_circle
from utils.placement import place_shapes_in_region
from PIL import Image


def test_random_distribution():
    """Test if shapes are uniformly distributed"""
    print("\n" + "="*60)
    print("TEST: Random Distribution Analysis")
    print("="*60)
    
    width, height = 512, 512
    region_mask = np.ones((height, width), dtype=np.float32)
    circle_mask = create_circle(100)
    
    # Place many shapes to see distribution
    composite_mask, placements = place_shapes_in_region(
        shape_mask=circle_mask,
        region_mask=region_mask,
        count=500,  # Increase to 500 for better statistical analysis
        scale_min=0.02,  # Smaller shapes
        scale_max=0.03,
        rotation_min=0.0,
        rotation_max=0.0,
        overlap_ratio=0.95,  # Allow even more overlap
        coverage_min=0.0,
        random_seed=42,
    )
    
    print(f"Placed: {len(placements)} shapes")
    
    # Extract center positions
    positions_x = [p['x'] for p in placements]
    positions_y = [p['y'] for p in placements]
    
    # Save visual result
    result_img = Image.fromarray((composite_mask * 255).astype(np.uint8))
    result_img.save("test_random_distribution.png")
    print("Saved: test_random_distribution.png")
    
    # Statistics
    print(f"\nX Position Statistics:")
    print(f"  Min: {min(positions_x)}, Max: {max(positions_x)}")
    print(f"  Mean: {np.mean(positions_x):.1f}, Std: {np.std(positions_x):.1f}")
    print(f"  Expected Mean: {width/2} (center)")
    
    print(f"\nY Position Statistics:")
    print(f"  Min: {min(positions_y)}, Max: {max(positions_y)}")
    print(f"  Mean: {np.mean(positions_y):.1f}, Std: {np.std(positions_y):.1f}")
    print(f"  Expected Mean: {height/2} (center)")
    
    # Distribution analysis
    print(f"\nPosition Distribution (20 bins):")
    x_hist, x_bins = np.histogram(positions_x, bins=20, range=(0, width))
    y_hist, y_bins = np.histogram(positions_y, bins=20, range=(0, height))
    
    print(f"\nX Distribution:")
    max_bar = 30
    for i in range(len(x_hist)):
        bar_len = int(x_hist[i] / max(x_hist) * max_bar)
        bar = '█' * bar_len
        print(f"  {x_bins[i]:6.1f}-{x_bins[i+1]:6.1f}: {x_hist[i]:3d} {bar}")
    
    print(f"\nY Distribution:")
    for i in range(len(y_hist)):
        bar_len = int(y_hist[i] / max(y_hist) * max_bar)
        bar = '█' * bar_len
        print(f"  {y_bins[i]:6.1f}-{y_bins[i+1]:6.1f}: {y_hist[i]:3d} {bar}")
    
    return positions_x, positions_y


def test_randint_issue():
    """Test numpy randint behavior"""
    print("\n" + "="*60)
    print("TEST: NumPy randint behavior")
    print("="*60)
    
    rng = np.random.RandomState(42)
    
    # Test with small range
    valid_positions_count = 10
    samples = [rng.randint(0, valid_positions_count) for _ in range(1000)]
    
    print(f"\nTesting rng.randint(0, {valid_positions_count}) - 1000 samples:")
    print(f"  Min: {min(samples)}, Max: {max(samples)}")
    print(f"  Expected: 0 to {valid_positions_count - 1}")
    
    unique_values = sorted(set(samples))
    print(f"  Unique values: {unique_values}")
    print(f"  Coverage: {len(unique_values)}/{valid_positions_count}")
    
    # Count occurrences
    from collections import Counter
    counts = Counter(samples)
    print(f"\n  Distribution:")
    for i in range(valid_positions_count):
        count = counts.get(i, 0)
        bar = '█' * (count // 10)
        print(f"    {i}: {count:3d} {bar}")
    
    if max(samples) == valid_positions_count:
        print("\n  ⚠️ WARNING: max value equals array length (out of bounds!)")
    elif max(samples) == valid_positions_count - 1:
        print("\n  ✅ OK: max value is within bounds")


def test_comparison_methods():
    """Compare different random selection methods"""
    print("\n" + "="*60)
    print("TEST: Comparison of Random Selection Methods")
    print("="*60)
    
    rng = np.random.RandomState(42)
    
    # Create valid positions
    height, width = 512, 512
    region_mask = np.ones((height, width), dtype=np.float32)
    valid_positions = np.argwhere(region_mask > 0.5)
    
    print(f"Total valid positions: {len(valid_positions)}")
    
    # Method 1: Current method (randint)
    print("\nMethod 1: rng.randint(0, len(valid_positions))")
    samples_1 = []
    for _ in range(100):
        pos_idx = rng.randint(0, len(valid_positions))
        samples_1.append(pos_idx)
    print(f"  Index range: {min(samples_1)} - {max(samples_1)}")
    print(f"  Max valid index: {len(valid_positions) - 1}")
    if max(samples_1) >= len(valid_positions):
        print(f"  ⚠️ ERROR: Index out of bounds!")
    
    # Method 2: Using choice (correct)
    rng = np.random.RandomState(42)
    print("\nMethod 2: rng.choice(len(valid_positions))")
    samples_2 = []
    for _ in range(100):
        pos_idx = rng.choice(len(valid_positions))
        samples_2.append(pos_idx)
    print(f"  Index range: {min(samples_2)} - {max(samples_2)}")
    print(f"  Max valid index: {len(valid_positions) - 1}")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("Random Distribution Testing")
    print("="*60)
    
    # Test 1: Check randint behavior
    test_randint_issue()
    
    # Test 2: Compare methods
    test_comparison_methods()
    
    # Test 3: Visual distribution
    positions_x, positions_y = test_random_distribution()
    
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    print("Check histogram images to verify uniform distribution")
    print("If distribution is uneven, the random selection needs fixing")
    print("="*60)
