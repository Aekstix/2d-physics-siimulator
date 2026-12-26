import math


def launch_projectile(physics_object, initial_speed, angle_degrees):
    """Give an object an initial velocity at an angle above the horizontal."""
    angle_radians = math.radians(angle_degrees)

    physics_object.vx = initial_speed * math.cos(angle_radians)
    physics_object.vy = initial_speed * math.sin(angle_radians)

    # The projectile starts with no acceleration from anything except gravity.
    physics_object.ax = 0.0
    physics_object.ay = 0.0
