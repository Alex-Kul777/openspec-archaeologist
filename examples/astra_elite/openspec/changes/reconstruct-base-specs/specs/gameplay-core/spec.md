# gameplay-core Specification

## Purpose
This domain defines the core gameplay loop and high-level state machine for the Nova Drift NES ROM, including the title screen sequence, difficulty selection, station menus (TRADE MARKET, STAR MAP, SHIPYARD, LAUNCH), in-flight mode, and progression-related transitions managed through controller input. It ensures that the game can be booted, played and progressed entirely via pad controls, with observable text prompts and state changes that external tools can test through the emulated RAM and PPU state.

## ADDED Requirements

### Requirement: Title screen boot and difficulty selection
The game SHALL present a rotating 3D title screen on boot, allow cyclic difficulty selection with LEFT/RIGHT, and transition to gameplay when START or A is pressed on the title screen.

#### Scenario: Title screen appears after ROM boot
- **WHEN** the MMC1 ROM with CHR-RAM boots and the Game harness runs the initial 120 frames.
- **THEN** the screen text SHALL include "N O V A   D R I F T" and graphics memory SHALL contain a non-empty rotating title scene.

#### Scenario: Difficulty cycles with left and right on title
- **WHEN** the title() routine is active, reads pad input, and pad_new includes PAD_LEFT or PAD_RIGHT, or PAD_START/PAD_A.
- **THEN** the difficulty value SHALL change between 0,1,2 in a cyclic manner as left/right inputs are processed, and pressing START or A SHALL exit the title loop into gameplay.

_Evidence: src/main.c, tools/kross-test-rom.js_

### Requirement: Station menu navigation and actions
The station gameplay core SHALL render a menu with TRADE MARKET, STAR MAP, SHIPYARD, LAUNCH and difficulty, and SHALL invoke the corresponding routines (market, starmap with warp and flight, shipyard, flight) based on the selected menu index.

#### Scenario: TRADE MARKET selection enters trading
- **WHEN** the station menu is rendered with entries "TRADE MARKET", "STAR MAP", "SHIPYARD", "LAUNCH" and the player selects index 0 via D-Pad and A.
- **THEN** the market() routine SHALL be invoked to handle trading operations while remaining in station mode.

#### Scenario: STAR MAP selection triggers warp and flight
- **WHEN** the player selects the "STAR MAP" menu entry and confirms with A from the station menu.
- **THEN** starmap() SHALL be called, and if it returns true the game SHALL perform warp_fx(), update cur_sys to dest_sys, call gen_prices(), and enter flight(0).

_Evidence: src/main.c, tools/kross-test-rom.js_

### Requirement: Flight mode and pause behavior
The gameplay core SHALL enter flight mode from station via the LAUNCH option, support a PAUSED state controllable by the START button, and terminate to the outer loop when the dead flag is set.

#### Scenario: Launch from station enters flight mode
- **WHEN** the player selects the "LAUNCH" menu entry and confirms with A from the station menu.
- **THEN** the flight(1) routine SHALL be invoked, and if the global dead flag is set during flight the core loop SHALL terminate and return from main.

#### Scenario: Start button pauses and resumes flight
- **WHEN** the Game harness is in flight mode, issues a START press to pause, runs frames, and then issues another START press to resume.
- **THEN** the game text SHALL contain "PAUSED", object positions SHALL remain unchanged while paused, and after pressing START again positions SHALL change as the simulation resumes.

_Evidence: src/main.c, tools/kross-test-rom.js_

### Requirement: Trading respects cargo capacity and credits
The trading subsystem in gameplay-core SHALL enforce cargo capacity so that excess purchases are rejected without reducing credits, and SHALL support station docking trips performed exclusively via controller input.

#### Scenario: Excess purchase is rejected without charging
- **WHEN** , during a trade trip driven by controller input, the player attempts one extra purchase beyond the cargo capacity by pressing RIGHT again in the market menu.
- **THEN** cargo_used SHALL remain at its maximum (e.g., 10) and credits SHALL remain unchanged, indicating that the purchase did not go through.

#### Scenario: Docking trip uses controller-only input
- **WHEN** the KESTREL to HELIX trade trip scenario in the Game harness runs fly(trip, ...) using press() calls and checks for station text on docking.
- **THEN** pirates count SHALL remain zero and station docking SHALL be achieved solely through scripted controller presses without direct memory manipulation.

_Evidence: tools/kross-test-rom.js_

### Requirement: Difficulty adjustment from station menu
The station-core loop SHALL provide an interactive difficulty entry that cycles the difficulty value 0–2 and SHALL render the current difficulty via show_difficulty() on the station screen.

#### Scenario: Difficulty cycles from station difficulty entry
- **WHEN** the station main loop receives a selection that falls into the final else-case after LAUNCH, corresponding to difficulty adjustment.
- **THEN** the difficulty value SHALL increment and wrap from 2 back to 0 when the extra menu branch is taken by selecting the difficulty entry.

#### Scenario: Difficulty indicator shown on station screen
- **WHEN** the station menu screen_begin/view_setup sequence runs and calls show_difficulty(23) before screen_end().
- **THEN** show_difficulty() SHALL render the current difficulty level on the appropriate row of the station menu, making changes visible to the player.

_Evidence: src/main.c, tools/kross-test-rom.js_
