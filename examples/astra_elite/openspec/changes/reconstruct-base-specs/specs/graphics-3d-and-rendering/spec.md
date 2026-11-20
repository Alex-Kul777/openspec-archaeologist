# graphics-3d-and-rendering Specification

## Purpose
This domain provides the wireframe 3D rendering engine and associated tooling for an NES title, including fixed-point math, projection and rotation of ships, stations, planets and the sun, and management of camera orientation, radar markers and HUD overlays.
It is intended to render 3D scenes into a 192x128 1-bit framebuffer using precomputed tables and efficient line drawing, and to support validation and benchmarking of the 3D core via external tools.
The functionality is focused on camera-relative visibility, screen-space projection, and correct clipping of wireframe primitives within the NES constraints.

## ADDED Requirements

### Requirement: Framebuffer layout and line rasterization
The framebuffer system SHALL store and render 1-bit pixels within a 192x128 layout using _fb_begin/_fb_reset/_fb_submit and _draw_line so that all line octants and clipped segments remain within the defined bounds.

#### Scenario: Lines to all corners stay within framebuffer
- **WHEN** _fb_reset is called, then _lx0/_ly0 and _lx1/_ly1 are set to coordinates inside the 192x128 range and _draw_line is invoked for each tested octant.
- **THEN** pixels at the line endpoints inside the framebuffer SHALL be set while no out-of-bounds writes are observable in the test harness.

#### Scenario: Horizontal clipping of a wide line
- **WHEN** _cl_x0/_cl_y0 and _cl_x1/_cl_y1 are set to a horizontal segment extending beyond the screen and _clip_line is invoked, followed by a line drawing check via the pixel() helper.
- **THEN** pixels at the clipped endpoints (0,64) and (191,64) SHALL be set in the framebuffer and no pixels outside the [0,191] range on that scanline are required by the renderer.

_Evidence: src/gfx3d.s, tools/kross-test-rom.js_

### Requirement: Camera-relative projection and visibility
The camera-relative centering routine _obj_center SHALL compute a visibility flag and screen-space coordinates such that objects in front of the camera are projected using an NES-friendly perspective and objects behind the camera are culled.

#### Scenario: Projection of objects in front of the camera
- **WHEN** obj_center is called with positive zz values and specific xx,yy coordinates for several objects including near and far cases.
- **THEN** c_vis SHALL be set to 1 and c_sx/c_sy SHALL approximate the perspective projection (96+xx*128/zz, 64-yy*128/zz) within a small error margin.

#### Scenario: Culling of objects behind the camera
- **WHEN** obj_center is called with zz<0 for objects located behind the camera.
- **THEN** c_vis SHALL be set to 0 and no screen-space coordinates are required to be computed for those objects in the tested harness.

_Evidence: src/gfx3d.s, tools/kross-test-rom.js_

### Requirement: Object orientation and forward motion
The object transformation routines SHALL support rotation of orientation axes and forward motion so that ships can steer towards or away from the player and move at difficulty-dependent speeds.

#### Scenario: AI steering nose towards the player
- **WHEN** the game loop in main.c detects vertical (du) and horizontal (ds) offsets beyond ±200 and sets g_a/g_b to combinations of O_UP, O_NOSE and O_SIDE before calling obj_rot.
- **THEN** obj_rot SHALL adjust the object's orientation vectors (e.g., O_NOSE, O_UP, O_SIDE) so the ship nose rotates towards the player position based on du and ds thresholds.

#### Scenario: Forward movement at speed
- **WHEN** the game loop selects g_a from the appropriate speed table based on ship type and difficulty, assigns it to g_a and invokes obj_fwd.
- **THEN** obj_fwd SHALL advance the object position along its nose or forward vector proportionally to the speed selected from bruiser_speed or raider_speed multiplied by dt.

_Evidence: src/gfx3d.s, src/main.c_

### Requirement: HUD bearing scope marker placement
The HUD bearing scope update routine _scope_update (or its equivalent) SHALL map signed 3D positions into marker coordinates that remain inside the defined bearing scope panel region for the tested cases.

#### Scenario: Markers remain inside bearing scope panel
- **WHEN** scope_update is called with a specific 3D position and sign flag (0x41b set to 1) representing an object and the test reads the marker positions.
- **THEN** the computed marker coordinates in memory (e.g., at 0x203 and 0x200) SHALL fall within the expected HUD panel ranges (209–233 horizontally and 168–192 vertically) for the tested input.

_Evidence: tools/kross-test-rom.js_

### Requirement: Performance benchmarking hooks for 3D core
The performance harness SHALL expose and invoke key 3D core procedures by symbol name to benchmark rendering under predefined scenes, including moving and static world fixtures.

#### Scenario: Benchmarking moving world fixtures
- **WHEN** kross-benchmark.js parses build/main.s for .proc labels, augments the list with core function names, and runs scenes with moving=true.
- **THEN** the benchmark harness SHALL be able to call core procedures such as _draw_line, _fb_begin, _fb_reset and _fb_submit by name to measure performance under moving world fixtures.

#### Scenario: Static vs moving scene performance
- **WHEN** kross-benchmark.js is invoked with and without the 'static' flag and runs the defined scenes (far, approach, crowded, close or squadron).
- **THEN** the benchmark output SHALL reflect the performance difference when the moving parameter is toggled, using identical world and NMI fixtures.

_Evidence: tools/kross-benchmark.js, src/gfx3d.s_
