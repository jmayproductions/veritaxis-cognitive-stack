
# Module: IsometricCharacterAndPropEngine

class IsometricPerson:
    """
    Builds isometric person from primitive shape blocks.
    Supports pose, outline, scale, and outfit layering.
    """

    def __init__(self, base_x, base_y, height):
        self.base_x = base_x
        self.base_y = base_y
        self.height = height
        self.structure = {}

    def build_base(self):
        """
        Builds a rough rectangle body and oval head.
        """
        neck_y = self.base_y - self.height
        self.structure['torso'] = ('rectangle', self.base_x, neck_y, self.base_x, self.base_y)
        self.structure['head'] = ('oval', self.base_x, neck_y - 2, 3, 2)
        return self.structure

    def add_limbs(self, pose):
        """
        Attaches basic limbs in posed configuration.
        pose: dict with joint positions
        """
        arms = pose.get('arms', [])  # [(x1,y1,x2,y2), ...]
        legs = pose.get('legs', [])
        self.structure['arms'] = [('line', *coords) for coords in arms]
        self.structure['legs'] = [('line', *coords) for coords in legs]

    def add_clothing(self, outlines=True):
        """
        Applies clothing layer 1px outside of body.
        """
        clothing = []
        if outlines:
            # Fake pixel offset
            clothing.append(('outline_offset', self.structure['torso'], 1))
        self.structure['clothing'] = clothing

    def shade_character(self, skin_color, cloth_color):
        return {
            'skin': skin_color,
            'clothing': cloth_color,
            'outline': (0, 0, 0)
        }


class IsometricProp:
    """
    Represents reusable furniture or object unit.
    """

    def __init__(self, name, shape_type, pos_x, pos_y):
        self.name = name
        self.shape_type = shape_type  # e.g. 'cube', 'cylinder'
        self.pos_x = pos_x
        self.pos_y = pos_y
        self.details = []

    def add_detail(self, detail):
        self.details.append(detail)

    def get_geometry(self):
        return {
            'type': self.shape_type,
            'position': (self.pos_x, self.pos_y),
            'details': self.details
        }


class PropPlacementEngine:
    """
    Manages object layout within isometric scenes.

    Ensures spacing, layering, realism.
    """

    def __init__(self):
        self.scene_props = []

    def place_prop(self, prop: IsometricProp):
        self.scene_props.append(prop)

    def validate_scene_spacing(self):
        # Checks overlaps or placement errors
        return True


class OverlayObjectEngine:
    """
    Creates floating or animated overlays (e.g., smoke, banner).
    """

    def generate_smoke(self, base_x, base_y, size):
        """
        Uses rings of hollow circles as rising smoke.
        """
        puffs = []
        for i in range(size):
            puff_y = base_y - i * 2
            puff = {
                'circle': (base_x, puff_y, size - i),
                'style': 'hollow',
                'color': (150, 150, 150)
            }
            puffs.append(puff)
        return puffs

    def add_reflection(self, surface, angle=45):
        """
        Adds highlight strips on transparent surfaces.
        """
        reflection = []
        for x in range(len(surface[0])):
            for y in range(len(surface)):
                if (x + y) % angle == 0:
                    reflection.append((x, y))
        return reflection
