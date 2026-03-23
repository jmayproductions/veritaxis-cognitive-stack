
# Module: IsometricRenderDetailEngine

class TextureGenerator:
    """
    Generates pixel patterns for various isometric textures.
    Brick, grass, dirt, and more.
    """

    def brick_pattern(self, width, height, brick_color, mortar_color):
        pattern = []
        for y in range(height):
            row = []
            for x in range(width):
                # Brick pattern logic (staggered rows)
                if y % 4 == 0:
                    row.append(mortar_color)
                elif x % 6 == (3 if (y // 4) % 2 else 0):
                    row.append(mortar_color)
                else:
                    row.append(brick_color)
            pattern.append(row)
        return pattern

    def cartoon_grass(self, width, height, base_color, highlight_color):
        """
        Simple grass pattern with decorative leaves.
        """
        pattern = [[base_color for _ in range(width)] for _ in range(height)]
        for y in range(0, height, 6):
            for x in range(0, width, 6):
                if (x + y) % 12 == 0:
                    pattern[y][x] = highlight_color  # leaf highlight
        return pattern

    def dirt_pattern(self, width, height, base_color, rock_color):
        """
        Dirt pattern with random 'rocks' for variation.
        """
        import random
        pattern = [[base_color for _ in range(width)] for _ in range(height)]
        for _ in range(width * height // 10):
            x = random.randint(0, width - 1)
            y = random.randint(0, height - 1)
            pattern[y][x] = rock_color
        return pattern


class OutlineEngine:
    """
    Handles edge outlining of shapes and objects.
    """

    def apply_black_outline(self, shape_points):
        # Tag outline pixels as black
        return [(x, y, (0, 0, 0)) for x, y in shape_points]

    def apply_colored_outline(self, shape_points, base_color):
        # Slightly darken the base color for outline
        def darken(c): return max(0, c - 50)
        outline_color = tuple(darken(c) for c in base_color)
        return [(x, y, outline_color) for x, y in shape_points]


class HighlightingEngine:
    """
    Adds highlights to edges based on light position.
    """

    def apply_edge_highlight(self, shape_edges, base_color, light_dir):
        """
        Highlights edges based on light angle (assume top-left).
        """
        def brighten(c): return min(255, c + 60)
        highlight_color = tuple(brighten(c) for c in base_color)

        highlighted = []
        for x, y in shape_edges:
            # Basic logic: highlight top or left facing edges
            if light_dir == 'top-left' and (x + y) % 5 == 0:
                highlighted.append((x, y, highlight_color))
        return highlighted


class DitheringEngine:
    """
    Handles dithering between two colors.
    """

    def dither_checker(self, color_a, color_b, width, height):
        """
        Simple 2-color checkerboard dithering.
        """
        pattern = []
        for y in range(height):
            row = []
            for x in range(width):
                if (x + y) % 2 == 0:
                    row.append(color_a)
                else:
                    row.append(color_b)
            pattern.append(row)
        return pattern

    def dither_multi(self, colors, width, height):
        """
        Multi-level dither blending.
        """
        pattern = []
        levels = len(colors)
        for y in range(height):
            row = []
            for x in range(width):
                idx = (x + y) % levels
                row.append(colors[idx])
            pattern.append(row)
        return pattern


class GlassEffectEngine:
    """
    Simulates window/glass transparency with highlight/reflection.
    """

    def simulate_glass(self, base_color, highlight_color, width, height):
        """
        Adds diagonal reflective strip to simulate glass.
        """
        pattern = [[base_color for _ in range(width)] for _ in range(height)]
        for y in range(height):
            for x in range(width):
                if (x - y) % 7 == 0:
                    pattern[y][x] = highlight_color
        return pattern
