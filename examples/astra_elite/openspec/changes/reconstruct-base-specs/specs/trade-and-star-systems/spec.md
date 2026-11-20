# trade-and-star-systems Specification

## Purpose
This domain covers trading and economic interactions, star system metadata and risk levels, and navigation between systems via the star map and hyperspace jumps. It also encompasses difficulty-dependent combat behavior and in-flight mechanics such as fuel usage, docking, and pause/resume during travel. The goal is to ensure coherent trade trips where cargo capacity, fuel safety, risk zones, and difficulty all contribute to a consistent system map and flight experience.

## ADDED Requirements

### Requirement: Menu-driven access to market and star map SHALL be available
The game SHALL expose both the trade market and the star map via controller-navigated station menus so the player can initiate trading or navigation actions from the same menu context.

#### Scenario: Entering TRADE MARKET from port
- **WHEN** the player highlights the TRADE MARKET entry in the main station menu and presses A to select it.
- **THEN** the game SHALL invoke the market interface where trading operations are performed.

#### Scenario: Initiating a star map jump
- **WHEN** the player highlights the STAR MAP entry in the main station menu and presses A to select it.
- **THEN** the game SHALL open the star map selection screen and, on confirmation, proceed to set up a hyperspace jump flow.

_Evidence: src/main.c: main menu handling with TRADE MARKET and STAR MAP, tools/kross-test-rom.js: Game.run + input presses around market and starmap_

### Requirement: Cargo capacity SHALL gate purchases without consuming credits
The trading system SHALL prevent purchases that exceed cargo capacity and, when rejecting such purchases, SHALL avoid deducting any credits from the player.

#### Scenario: Rejected purchase at full cargo
- **WHEN** the player attempts to buy an additional item in the TRADE MARKET after reaching the configured cargo capacity.
- **THEN** the cargo_used value SHALL remain at its capacity limit and the credits total SHALL remain unchanged.

#### Scenario: Allowed purchase below capacity
- **WHEN** the player buys goods while cargo_used is still below the capacity limit.
- **THEN** the cargo_used value SHALL increase to reflect the new item and the credits total SHALL decrease by the item cost.

_Evidence: tools/kross-test-rom.js: cargo capacity rejects an extra purchase without charging, src/main.c: NITEM and item_name, market() invoked from menu_

### Requirement: Star systems SHALL have named positions, economies and risk levels
Each star system SHALL be represented by a name, map coordinates, an economy type, and a risk level that maps to SAFE, LOW, RISKY, or LAWLESS for use in UI and encounter logic.

#### Scenario: Displaying system info on star map
- **WHEN** the player navigates the STAR MAP to focus on a particular system index.
- **THEN** the UI SHALL be able to show at least the system name, economy label and risk label for the currently selected system.

#### Scenario: Using risk for pirate presence checks
- **WHEN** tests or gameplay logic query pirate presence along a trade route that traverses systems with differing sys_risk values.
- **THEN** systems with higher risk values SHALL be eligible for pirate encounters or related checks, while SAFE systems may show reduced or no pirate activity as per risk-based logic.

_Evidence: src/main.c: sys_name, sys_x, sys_y, sys_econ, sys_risk, econ_name, risk_name, README.md: SAFE/LOW/RISKY/LAWLESS explanation, tools/kross-test-combat.js: references to risk zones and pirates_

### Requirement: Difficulty level SHALL control enemy combat parameters and be user-selectable
The game SHALL allow the player to select a difficulty level and SHALL use this difficulty to index combat parameter arrays that define enemy health, speed, damage, firing cadence, hit detection, and reinforcement behavior.

#### Scenario: Changing difficulty on title screen
- **WHEN** the player presses LEFT or RIGHT on the title screen where show_difficulty() is displayed.
- **THEN** the current difficulty label SHALL cycle through EASY, NORMAL, and HARD and the selected difficulty SHALL persist into gameplay for combat calculations.

#### Scenario: Hard difficulty increases enemy threat
- **WHEN** the game starts a combat encounter while difficulty is set to HARD.
- **THEN** enemy stats such as HP, speed, damage, firing rate and reinforcement timing SHALL be taken from the HARD indices of the configuration arrays.

_Evidence: src/main.c: difficulty_name, raider_hp/speed/damage, bruiser_hp/speed/damage, fire_wait, hit_mask, arrival_grace, reinforcement_gap, src/main.c: title() and show_difficulty(), difficulty cycling via pad input, tools/kross-test-combat.js: combat behaviors referencing difficulty-dependent enemies_

### Requirement: Star map navigation and flight SHALL enforce safe jumps, docking, and pause behavior
The navigation and flight system SHALL perform hyperspace jumps from the star map into flight, SHALL restore shields and minimum fuel on docking to avoid stranding, and SHALL support pausing that freezes ship movement until flight is resumed.

#### Scenario: Executing a hyperspace jump
- **WHEN** starmap() returns success after the player selects a valid destination system and confirms the jump.
- **THEN** the game SHALL show a hyperspace tunnel effect referencing the destination system name, update cur_sys to dest_sys, regenerate prices, and transition into flight mode.

#### Scenario: Docking guarantees survival resources
- **WHEN** the player completes a flight segment and the game triggers docking at the current system station.
- **THEN** shields SHALL be fully restored and fuel SHALL be set to at least a minimum threshold (e.g., six units) to prevent the player from being stranded.

#### Scenario: Pausing freezes ship motion
- **WHEN** the player presses START during flight to pause and then presses START again to resume, as driven by test harness input.
- **THEN** the on-screen PAUSED state SHALL correspond to a period where ship position remains unchanged until pause is lifted and flight resumes.

_Evidence: src/main.c: warp_fx() using dest_sys and sys_name, setting cur_sys, gen_prices(), flight(0), src/main.c: docking logic restoring shield and fuel minimum, tools/kross-test-rom.js: KESTREL to HELIX trade trip and Start pauses/resumes flight_
