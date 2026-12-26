# 2D Physics Simulator — Stage 1

A small projectile-motion simulator written in Python and Pygame. The physics calculations are implemented directly; Pygame is only used for drawing, input, and timing.

## Run it

1. Install Python 3.
2. Open a terminal in this folder.
3. Install the dependency:

   ```bash
   python -m pip install -r requirements.txt
   ```

4. Start the simulator:

   ```bash
   python main.py
   ```

On Windows, if `python` is not recognized, try `py` instead.

## Controls

- `SPACE`: launch; after launch, pause/resume
- `R`: reset
- `UP` / `DOWN`: change launch angle (before launching)
- `LEFT` / `RIGHT`: change launch speed (before launching)
- `G` / `H`: decrease/increase gravity
- `ESC`: quit

## Physics model

- No air resistance
- Constant gravitational acceleration
- Flat ground at the launch height
- Euler-Cromer time integration
- World coordinates use positive y upward; screen coordinates use positive y downward

## Files

- `main.py`: Pygame window, event loop, rendering, and simulation control
- `physics_object.py`: object state, forces, gravity, and time integration
- `projectile.py`: converts launch speed and angle into velocity components

## Known simplifications

This is an educational first version, not a general-purpose physics engine. The projectile is stopped at ground contact, and the displayed predicted path uses the ideal projectile equations. The numerical simulation uses small time steps, so its path may differ slightly from the prediction.
