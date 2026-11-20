# space-combat Specification

## Purpose
This domain defines and implements the core space combat loop, including enemy spawning and AI, difficulty-dependent enemy behavior and damage, cruise drive and mass-lock interactions near stations, and HUD/UI feedback for radar and scope markers.
It ensures that camera and object motion, enemy attacks, and visual indicators operate consistently across difficulties and object pages, providing a predictable and testable combat experience.

## ADDED Requirements

### Requirement: Cruise drive and mass-lock behavior
The cruise drive SHALL only engage when PAD_B is pressed and there are no active hostile objects and no mass lock, otherwise it SHALL leave boost off and emit an appropriate HUD message indicating either hostiles jamming the drive or station mass lock.

#### Scenario: Hostiles jam cruise drive
- **WHEN** the player holds PAD_B while at least one hostile object record has a non-zero O_TYPE.
- **THEN** the boost/cruise state SHALL remain off and the message "DRIVE JAMMED BY HOSTILES" SHALL be shown instead of enabling cruise.

#### Scenario: Station mass lock disables cruise
- **WHEN** the player holds PAD_B while no hostiles are present but the mass lock flag `locked` is set.
- **THEN** the boost/cruise state SHALL remain off and the message "MASS LOCK: CRUISE OFF" SHALL be shown instead of enabling cruise.

_Evidence: src/main.c, tools/kross-test-combat.js_

### Requirement: Difficulty-based pirate spawning and reinforcement timing
Pirate reinforcement spawning SHALL be limited by difficulty- and risk-dependent caps on the number of active foes and SHALL be spaced by real-time delays using the `spawn_t` countdown and a `reinforcement_gap` table indexed by difficulty.

#### Scenario: Pirate reinforcements respect difficulty and risk
- **WHEN** `pirates` is non-zero, station distance `stn_d` exceeds 6000, existing hostiles `nfoe` are less than the difficulty-dependent cap, and the spawn timer `spawn_t` has reached zero.
- **THEN** exactly one foe SHALL be spawned via `spawn_foe(risk)` and the remaining pirate counter SHALL decrement by one, with the next spawn delayed according to the `reinforcement_gap[difficulty]` value.

#### Scenario: Spawn timer counts down in real elapsed time
- **WHEN** pirates are present, `spawn_t` is non-zero, and the main loop processes a frame with a positive `elapsed` time value.
- **THEN** the spawn timer SHALL decrease by `elapsed` until it reaches zero, preventing new spawns during the countdown.

_Evidence: src/main.c, tools/kross-test-combat.js, README.md_

### Requirement: Difficulty-dependent enemy evasion and attack patterns
Enemy AI behavior SHALL depend on difficulty such that on EASY and NORMAL foes do not respond to player pad input with laser-dodging maneuvers, while on HARD foes SHALL perform alternating lateral evasion based on pad and timing input.

#### Scenario: EASY and NORMAL foes do not dodge lasers with pad input
- **WHEN** `_difficulty` is set to EASY or NORMAL, the foe starts at `[0,0,1800]`, and `_foe_ai` is called with pad either 0 or 0x80.
- **THEN** the foe position after `_foe_ai` SHALL be identical regardless of PAD input, matching the straight trajectory `[0,0,1779]` used in tests.

#### Scenario: HARD foes alternate lateral evasion in response to pad and tick
- **WHEN** `_difficulty` is set to HARD, pad includes 0x80, `_tick` advances (e.g. from 0 to 16), and `_foe_ai` is invoked for the same starting foe position.
- **THEN** the foe X position SHALL switch sign between successive calls, yielding positions whose X components have opposite signs, indicating alternating left/right dodges.

_Evidence: tools/kross-test-combat.js, src/main.c, README.md_

### Requirement: Difficulty-scaled enemy firing cadence and damage
Enemy firing logic SHALL use real elapsed time for its cooldown management and SHALL scale both cooldown length and applied damage with difficulty so that EASY has notably longer cooldowns and much lower damage per shot than higher difficulties.

#### Scenario: Easy difficulty uses extended cooldowns tied to real elapsed time
- **WHEN** `_difficulty` is EASY, `_dt` is 6, `_elapsed` is 20, `_pad` is 0, and `_f_cool` is initialized to 50 before consecutive calls to `_foe_ai`.
- **THEN** successive calls to `_foe_ai` SHALL reduce `_f_cool` over real elapsed time from 50 to 30, then 10, then 0 according to `_elapsed` and `_dt` settings, demonstrating longer cooldowns before enemies can fire again.

#### Scenario: Easy difficulty applies much lower damage per enemy shot
- **WHEN** `_difficulty` is EASY, some foe types (3 or 4) repeatedly fire with `_f_cool` reset to 0 over 100 iterations of `_foe_ai` and the test counts resulting hits.
- **THEN** repeated enemy shots at a shield/hull configuration (e.g. `_shield`=32, `_hull`=64) SHALL result in significantly fewer hull/shield reductions compared to higher difficulties for the same number of simulated shots.

_Evidence: tools/kross-test-combat.js, README.md_

### Requirement: Object projection, camera rotation, and radar/scope markers
The combat rendering and HUD systems SHALL maintain independent 3D projection and camera rotation for all object records across pages and SHALL constrain radar and bearing-scope markers within their panel bounds while avoiding overlap with reticles and effect sprites.

#### Scenario: Object positions and projections remain independent across records and pages
- **WHEN** ten objects are initialized at distinct positions, `g_w` is set to a non-zero value, `move_all_z` is called, and `_obj_center` is invoked for each object index across pages.
- **THEN** each object record SHALL maintain its own projected position on screen, with `_obj_center` setting `_c_vis` to 1 for objects in front of the camera and computing `_c_sx` consistent with perspective division within a small tolerance, regardless of being in the first or subsequent object pages.

#### Scenario: Hostile radar and bearing scope markers stay inside their panels and avoid UI overlaps
- **WHEN** `_scope_update` is called for hostile objects positioned around the reticle and for bearing-scope input with signed coordinates, with a central reticle configured at a specific OAM slot.
- **THEN** scope update routines SHALL place marker coordinates within bounded ranges (e.g. X between 168 and 192 and Y between 209 and 233) and SHALL avoid using OAM slots that conflict with the central reticle or effect sprites, ensuring non-overlapping radar markers.

_Evidence: tools/kross-test-combat.js, tools/kross-test-rom.js, src/main.c_

### Requirement: Difficulty-based enemy spawning type and cooldown assignment
Enemy spawning routines SHALL configure foe subtype/count and initial firing cooldown based on the current difficulty level, using distinct value tables and a linear cooldown reduction formula across difficulties.

#### Scenario: Enemy type selection varies by difficulty
- **WHEN** `_spawn_foe` is invoked with a risk parameter of 3 and `_difficulty` is set to each level in turn, and the test reads back type and configuration values.
- **THEN** the value at address 0x47e (interpreted as foe subtype or count) SHALL equal `[2,3,4][level]` when the spawned type at 0x47b is 3, and `[4,6,8][level]` when the type is not 3, confirming difficulty-dependent configuration.

#### Scenario: Firing cooldown initial value depends on difficulty
- **WHEN** `_spawn_foe` is called per difficulty level and `_f_cool` is inspected immediately after spawn.
- **THEN** the foe firing cooldown `_f_cool` SHALL be initialized to `240 - level * 32`, creating shorter cooldowns at higher difficulty levels.

_Evidence: tools/kross-test-combat.js_
