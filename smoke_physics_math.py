"""smoke_physics_math.py — Physics Math Intelligence module smoke tests."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import pytest
import math


@pytest.fixture(scope="module")
def engine():
    from layer_2_intelligence.physics_math_intelligence import PhysicsMathEngine
    return PhysicsMathEngine()


@pytest.fixture(scope="module")
def kinematics():
    from layer_2_intelligence.physics_math_intelligence import KinematicsEngine
    return KinematicsEngine()


# ── Instantiation ─────────────────────────────────────────────────────

class TestInstantiation:
    def test_engine_loads(self, engine):
        assert engine is not None

    def test_kinematics_loads(self, kinematics):
        assert kinematics is not None

    def test_engine_gravity(self, engine):
        assert hasattr(engine, "gravity")
        assert abs(engine.gravity - 9.8) < 0.01

    def test_custom_gravity(self):
        from layer_2_intelligence.physics_math_intelligence import PhysicsMathEngine
        e = PhysicsMathEngine(gravity=1.62)
        assert abs(e.gravity - 1.62) < 0.01


# ── Vector2D ─────────────────────────────────────────────────────────

class TestVector2D:
    def test_create(self):
        from layer_2_intelligence.physics_math_intelligence import Vector2D
        v = Vector2D(3.0, 4.0)
        assert v.x == 3.0 and v.y == 4.0

    def test_magnitude(self):
        from layer_2_intelligence.physics_math_intelligence import Vector2D
        v = Vector2D(3.0, 4.0)
        assert abs(v.magnitude() - 5.0) < 0.001

    def test_add(self):
        from layer_2_intelligence.physics_math_intelligence import Vector2D
        a = Vector2D(1, 2)
        b = Vector2D(3, 4)
        c = a + b
        assert c.x == 4 and c.y == 6

    def test_sub(self):
        from layer_2_intelligence.physics_math_intelligence import Vector2D
        a = Vector2D(5, 7)
        b = Vector2D(2, 3)
        c = a - b
        assert c.x == 3 and c.y == 4

    def test_mul_scalar(self):
        from layer_2_intelligence.physics_math_intelligence import Vector2D
        v = Vector2D(2, 3)
        r = v * 2
        assert r.x == 4 and r.y == 6

    def test_dot(self):
        from layer_2_intelligence.physics_math_intelligence import Vector2D
        a = Vector2D(1, 0)
        b = Vector2D(0, 1)
        assert a.dot(b) == 0

    def test_normalize(self):
        from layer_2_intelligence.physics_math_intelligence import Vector2D
        v = Vector2D(3, 4)
        n = v.normalize()
        assert abs(n.magnitude() - 1.0) < 0.001


# ── Vector3D ─────────────────────────────────────────────────────────

class TestVector3D:
    def test_create(self):
        from layer_2_intelligence.physics_math_intelligence import Vector3D
        v = Vector3D(1, 2, 3)
        assert v.x == 1 and v.y == 2 and v.z == 3

    def test_magnitude(self):
        from layer_2_intelligence.physics_math_intelligence import Vector3D
        v = Vector3D(1, 2, 2)
        assert abs(v.magnitude() - 3.0) < 0.001

    def test_cross(self):
        from layer_2_intelligence.physics_math_intelligence import Vector3D
        i = Vector3D(1, 0, 0)
        j = Vector3D(0, 1, 0)
        k = i.cross(j)
        assert k.z == 1


# ── KinematicsEngine ────────────────────────────────────────────────

class TestKinematics:
    def test_has_methods(self, kinematics):
        meths = [m for m in dir(kinematics) if not m.startswith("_") and callable(getattr(kinematics, m))]
        assert len(meths) >= 1


# ── Module Exports ───────────────────────────────────────────────────

class TestExports:
    def test_pme_importable(self):
        from layer_2_intelligence.physics_math_intelligence import PhysicsMathEngine
        assert PhysicsMathEngine is not None

    def test_v2d_importable(self):
        from layer_2_intelligence.physics_math_intelligence import Vector2D
        assert Vector2D is not None

    def test_v3d_importable(self):
        from layer_2_intelligence.physics_math_intelligence import Vector3D
        assert Vector3D is not None

    def test_kinematics_importable(self):
        from layer_2_intelligence.physics_math_intelligence import KinematicsEngine
        assert KinematicsEngine is not None

    def test_total_exports(self):
        import layer_2_intelligence.physics_math_intelligence as m
        exports = [n for n in dir(m) if not n.startswith("_")]
        assert len(exports) >= 10


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
