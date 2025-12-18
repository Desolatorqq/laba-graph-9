import math
import sys
import subprocess

try:
    import matplotlib.pyplot as plt
except ImportError:
    print("Matplotlib not found. Attempting automatic installation...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "matplotlib"])
        import matplotlib.pyplot as plt
        print("Installation successful. Continuing script execution.")
    except Exception as e:
        print(f"Installation failed: {e}")
        print("Please run 'pip install matplotlib' manually in your terminal and try again.")
        sys.exit(1)

def compute_outcode(x, y, x_min, x_max, y_min, y_max):
    code = 0
    if x < x_min:
        code |= 1
    elif x > x_max:
        code |= 2
    if y < y_min:
        code |= 4
    elif y > y_max:
        code |= 8
    return code

def cohen_sutherland_clip(x1, y1, x2, y2, x_min, x_max, y_min, y_max):
    code1 = compute_outcode(x1, y1, x_min, x_max, y_min, y_max)
    code2 = compute_outcode(x2, y2, x_min, x_max, y_min, y_max)
    accept = False

    while True:
        if code1 == 0 and code2 == 0:
            accept = True
            break
        elif (code1 & code2) != 0:
            break
        else:

            code_out = code1 if code1 != 0 else code2

            if code_out & 8: 
                x = x1 + (x2 - x1) * (y_max - y1) / (y2 - y1) if (y2 - y1) != 0 else x1
                y = y_max
            elif code_out & 4:
                x = x1 + (x2 - x1) * (y_min - y1) / (y2 - y1) if (y2 - y1) != 0 else x1
                y = y_min
            elif code_out & 2:
                y = y1 + (y2 - y1) * (x_max - x1) / (x2 - x1) if (x2 - x1) != 0 else y1
                x = x_max
            elif code_out & 1:
                y = y1 + (y2 - y1) * (x_min - x1) / (x2 - x1) if (x2 - x1) != 0 else y1
                x = x_min

            if code_out == code1:
                x1, y1 = x, y
                code1 = compute_outcode(x1, y1, x_min, x_max, y_min, y_max)
            else:
                x2, y2 = x, y
                code2 = compute_outcode(x2, y2, x_min, x_max, y_min, y_max)

    if accept:
        return [(round(x1, 8), round(y1, 8)), (round(x2, 8), round(y2, 8))]
    else:
        return None

def midpoint_clip(x1, y1, x2, y2, x_min, x_max, y_min, y_max, epsilon=1e-6):
    
    def is_inside(x, y):
        return (x_min - epsilon <= x <= x_max + epsilon) and \
               (y_min - epsilon <= y <= y_max + epsilon)

    code1 = compute_outcode(x1, y1, x_min, x_max, y_min, y_max)
    code2 = compute_outcode(x2, y2, x_min, x_max, y_min, y_max)

    if code1 == 0 and code2 == 0:
        return [(x1, y1), (x2, y2)]

    if (code1 & code2) != 0:
        return None

    max_iterations = 50

    clipped_points = []
    
    def find_intersection(p_in, p_out, current_epsilon):
        low = p_in
        high = p_out
        
        for _ in range(max_iterations):
            mid = ((low[0] + high[0]) / 2, (low[1] + high[1]) / 2)

            if math.dist(low, high) < current_epsilon:
                break
            
            if is_inside(mid[0], mid[1]):
                low = mid
            else:
                high = mid
                
        return low

    p1 = (x1, y1)
    p2 = (x2, y2)
    p1_in = code1 == 0
    p2_in = code2 == 0
    
    if p1_in and not p2_in:
        intersection = find_intersection(p1, p2, epsilon)
        clipped_points = [p1, intersection]
    elif p2_in and not p1_in:
        intersection = find_intersection(p2, p1, epsilon)
        clipped_points = [p2, intersection]
    
    elif not p1_in and not p2_in and (code1 & code2) == 0:
        
        p_a, p_b = p1, p2
        for _ in range(max_iterations):
            mid = ((p_a[0] + p_b[0]) / 2, (p_a[1] + p_b[1]) / 2)
            
            if is_inside(mid[0], mid[1]):
                intersection1 = find_intersection(mid, p_a, epsilon)
                intersection2 = find_intersection(mid, p_b, epsilon)
                clipped_points = [intersection1, intersection2]
                break
            
            code_mid = compute_outcode(mid[0], mid[1], x_min, x_max, y_min, y_max)
            if (code1 & code_mid) == 0:
                p_a = mid
            else:
                p_b = mid

    if clipped_points:
        return [(round(clipped_points[0][0], 8), round(clipped_points[0][1], 8)),
                (round(clipped_points[1][0], 8), round(clipped_points[1][1], 8))]
    else:
        return None


def visualize_results(segments, window, clipped_segments_cohen, clipped_segments_midpoint):
    x_min, x_max, y_min, y_max = window

    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(18, 6))

    colors = ['blue', 'green', 'orange', 'purple', 'brown', 'pink', 'gray', 'olive', 'cyan']

    ax1.set_title('Original Segments and Clipping Window')
    ax1.set_xlabel('X')
    ax1.set_ylabel('Y')

    ax1.plot([x_min, x_max, x_max, x_min, x_min],
             [y_min, y_min, y_max, y_max, y_min], 'red', linewidth=3, label='Window')

    for i, (x1, y1, x2, y2) in enumerate(segments):
        color = colors[i % len(colors)]
        ax1.plot([x1, x2], [y1, y2], 'o-', color=color, linewidth=2,
                 markersize=6, label=f'Segment {i + 1}')

    ax1.legend()
    ax1.grid(True, alpha=0.3)
    ax1.axis('equal')

    ax2.set_title('Cohen-Sutherland Algorithm')
    ax2.set_xlabel('X')
    ax2.set_ylabel('Y')

    ax2.plot([x_min, x_max, x_max, x_min, x_min],
             [y_min, y_min, y_max, y_max, y_min], 'red', linewidth=3, label='Window')

    for i, (segment, clipped) in enumerate(zip(segments, clipped_segments_cohen)):
        color = colors[i % len(colors)]
        x1_orig, y1_orig, x2_orig, y2_orig = segment

        if clipped:
            x1, y1 = clipped[0]
            x2, y2 = clipped[1]
            ax2.plot([x1, x2], [y1, y2], 's-', color=color, linewidth=4,
                     markersize=8, label=f'Segment {i + 1} (Visible)')
            ax2.plot([x1_orig, x2_orig], [y1_orig, y2_orig], '--', color='lightgray', linewidth=1, alpha=0.5)
        else:
            ax2.plot([x1_orig, x2_orig], [y1_orig, y2_orig], 'o--', color='lightgray', linewidth=1,
                     markersize=4, alpha=0.5, label=f'Segment {i + 1} (Invisible)')

    ax2.legend()
    ax2.grid(True, alpha=0.3)
    ax2.axis('equal')
    
    ax3.set_title('Midpoint Subdivision Algorithm')
    ax3.set_xlabel('X')
    ax3.set_ylabel('Y')

    ax3.plot([x_min, x_max, x_max, x_min, x_min],
             [y_min, y_min, y_max, y_max, y_min], 'red', linewidth=3, label='Window')

    for i, (segment, clipped) in enumerate(zip(segments, clipped_segments_midpoint)):
        color = colors[i % len(colors)]
        x1_orig, y1_orig, x2_orig, y2_orig = segment

        if clipped:
            x1, y1 = clipped[0]
            x2, y2 = clipped[1]
            ax3.plot([x1, x2], [y1, y2], '^-', color=color, linewidth=4,
                     markersize=8, label=f'Segment {i + 1} (Visible)')
            ax3.plot([x1_orig, x2_orig], [y1_orig, y2_orig], '--', color='lightgray', linewidth=1, alpha=0.5)
        else:
            ax3.plot([x1_orig, x2_orig], [y1_orig, y2_orig], 'o--', color='lightgray', linewidth=1,
                     markersize=4, alpha=0.5, label=f'Segment {i + 1} (Invisible)')

    ax3.legend()
    ax3.grid(True, alpha=0.3)
    ax3.axis('equal')

    plt.tight_layout()
    plt.show()

def main():
    print("LINE CLIPPING ALGORITHMS")
    print("=" * 50)

    test_data_input = input("Use predefined test data? (y/n): ").lower().strip()

    if test_data_input == 'y':
        x_min, x_max, y_min, y_max = -1, 1, -1, 1
        segments = [(-1.5, 1/6, 0.5, 3/2)] 
        print("\nUsing predefined test data:")
        print(f"Window: x=[{x_min}, {x_max}], y=[{y_min}, {y_max}]")
        print(f"Segment 1: ({segments[0][0]},{segments[0][1]}) - ({segments[0][2]},{segments[0][3]})")
    elif test_data_input == 'n':
        print("Enter clipping window coordinates:")
        x_min = float(input("x_min (Left edge): "))
        x_max = float(input("x_max (Right edge): "))
        y_min = float(input("y_min (Bottom edge): "))
        y_max = float(input("y_max (Top edge): "))

        segments = []
        n = int(input("\nEnter number of segments: "))

        for i in range(n):
            print(f"\nSegment {i + 1}:")
            x1 = float(input("  x1: "))
            y1 = float(input("  y1: "))
            x2 = float(input("  x2: "))
            y2 = float(input("  y2: "))
            segments.append((x1, y1, x2, y2))
    else:
        print("Invalid input. Using default test data.")
        x_min, x_max, y_min, y_max = -1, 1, -1, 1
        segments = [(-1.5, 1/6, 0.5, 3/2)]

    window = (x_min, x_max, y_min, y_max)

    print("\n" + "=" * 50)
    print("CLIPPING RESULTS")
    print("=" * 50)

    clipped_segments_cohen = []
    clipped_segments_midpoint = []

    print("\nCOHEN-SUTHERLAND ALGORITHM:")
    print("-" * 30)
    for i, (x1, y1, x2, y2) in enumerate(segments):
        result = cohen_sutherland_clip(x1, y1, x2, y2, x_min, x_max, y_min, y_max)
        clipped_segments_cohen.append(result)

        print(f"Segment {i + 1}: ({x1},{y1})-({x2},{y2})")
        if result:
            p1 = (round(result[0][0], 10), round(result[0][1], 10))
            p2 = (round(result[1][0], 10), round(result[1][1], 10))
            print(f"  Result: VISIBLE")
            print(f"  Coordinates: {p1} - {p2}")
        else:
            print(f"  Result: INVISIBLE")

    print("\nMIDPOINT SUBDIVISION ALGORITHM:")
    print("-" * 30)
    for i, (x1, y1, x2, y2) in enumerate(segments):
        result = midpoint_clip(x1, y1, x2, y2, x_min, x_max, y_min, y_max)
        clipped_segments_midpoint.append(result)

        print(f"Segment {i + 1}: ({x1},{y1})-({x2},{y2})")
        if result:
            p1 = (round(result[0][0], 10), round(result[0][1], 10))
            p2 = (round(result[1][0], 10), round(result[1][1], 10))
            print(f"  Result: VISIBLE")
            print(f"  Coordinates: {p1} - {p2}")
        else:
            print(f"  Result: INVISIBLE")

    print("\nStarting visualization...")
    visualize_results(segments, window, clipped_segments_cohen, clipped_segments_midpoint)

if __name__ == "__main__":
    main()