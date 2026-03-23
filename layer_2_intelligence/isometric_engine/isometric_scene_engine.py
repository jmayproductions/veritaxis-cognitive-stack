
# Module: IsometricSceneBuilderEngine

class TableBuilder:
    """
    Constructs a procedural isometric table from block carving method.
    """

    def __init__(self, base_x, base_y, width, depth, height):
        self.base_x = base_x
        self.base_y = base_y
        self.width = width
        self.depth = depth
        self.height = height

    def construct_table(self):
        """
        Uses cube logic to build tabletop and legs.
        """
        table = {
            'top': ('cuboid', self.base_x, self.base_y - self.height, self.width, self.depth, 2),
            'legs': []
        }
        leg_offset = [(0, 0), (self.width, 0), (0, self.depth), (self.width, self.depth)]
        for dx, dy in leg_offset:
            leg_x = self.base_x + dx
            leg_y = self.base_y + dy
            leg = ('cuboid', leg_x, leg_y, 1, 1, self.height)
            table['legs'].append(leg)
        return table


class KitchenSceneAssembler:
    """
    Builds kitchen layout using references + procedural object placement.
    """

    def __init__(self):
        self.objects = []

    def add_cabinet(self, x, y, w, d, h):
        self.objects.append(('cabinet', x, y, w, d, h))

    def add_appliance(self, kind, x, y):
        self.objects.append((kind, x, y))

    def add_utensils(self, utensils):
        for u in utensils:
            self.objects.append(u)

    def build_scene(self):
        return self.objects


class SceneLightManager:
    """
    Manages light source direction and applies shading logic.
    """

    def __init__(self, direction='top-left'):
        self.direction = direction

    def apply_lighting(self, surfaces):
        result = {}
        for name, face in surfaces.items():
            if name == 'top':
                shade = self.adjust_brightness(face, 30)
            elif name == 'left':
                shade = self.adjust_brightness(face, 10)
            else:
                shade = self.adjust_brightness(face, -20)
            result[name] = shade
        return result

    def adjust_brightness(self, color, delta):
        r, g, b = color
        return (
            max(0, min(255, r + delta)),
            max(0, min(255, g + delta)),
            max(0, min(255, b + delta)),
        )


class IsometricProjectExporter:
    """
    Handles final export logic: formatting, palette fix, and saving.
    """

    def export_to_image(self, pixel_grid, palette, filename):
        """
        Exports pixel data to an image format using a valid library (PIL suggested).
        """
        from PIL import Image
        height = len(pixel_grid)
        width = len(pixel_grid[0])
        image = Image.new('RGB', (width, height))
        for y in range(height):
            for x in range(width):
                color = pixel_grid[y][x] or (255, 255, 255)
                image.putpixel((x, y), color)
        image.save(filename + '.png')
        return filename + '.png'
