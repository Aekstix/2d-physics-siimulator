class PhysicsObject:
    """A simple object whose position and velocity are measured in meters and m/s."""

    def __init__(self, x, y, mass, radius):
        if mass <= 0:
            raise ValueError("Mass must be greater than zero.")

        self.x = float(x)
        self.y = float(y)
        self.mass = float(mass)
        self.radius = float(radius)

        self.vx = 0.0
        self.vy = 0.0
        self.ax = 0.0
        self.ay = 0.0

    def apply_force(self, force_x, force_y):
        """Set acceleration from the net force using Newton's second law."""
        self.ax = force_x / self.mass
        self.ay = force_y / self.mass

    def apply_gravity(self, gravity):
        """Apply downward gravity in the simulator's world coordinates.

        World y is positive upward, so gravity points in the negative y direction.
        """
        self.ax = 0.0
        self.ay = -abs(gravity)

    def update(self, dt):
        """Advance the object using the Euler-Cromer integration method."""
        if dt < 0:
            raise ValueError("dt cannot be negative.")

        # Update velocity first.
        self.vx += self.ax * dt
        self.vy += self.ay * dt

        # Then update position using the new velocity.
        self.x += self.vx * dt
        self.y += self.vy * dt
