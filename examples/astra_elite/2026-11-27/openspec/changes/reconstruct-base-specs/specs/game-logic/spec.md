# game-logic Specification

## Purpose
Core gameplay state and per-frame effects: object position/record layout, sprite/effect rendering and OAM output, homing missile/effect state, and flight initialization (launch vs arrival). These routines tie game state into PPU/OAM updates and provide the per-frame behaviour observed by tests and README (flight, missiles, radar, projection).

## ADDED Requirements

### Requirement: Object position storage format
Object position records SHALL be stored as signed little-endian 24-bit coordinates in each per-object memory record at the OB(i) base (0x400 + i*32) and interpreted by the position()/obj_center routines.

#### Scenario: WHEN an object record stores negative Z
- **WHEN** an object record stores negative Z
- **THEN** calling the object-centering routine SHALL detect it as not visible (c_vis==0)

#### Scenario: WHEN an object record stores positive Z
- **WHEN** an object record stores positive Z
- **THEN** calling the object-centering routine SHALL mark it visible (c_vis==1) and compute projected c_sx/c_sy

_Evidence: src/effects.c: comment and position() helper, src/effects.c: OB(i) macro definition_

### Requirement: Sprite OAM bounds and hiding
Sprite output SHALL be written into OAM only when the sprite's x is between 32 and 216 and y between 32 and 152; otherwise the implementation SHALL hide the sprite by writing 240 to the OAM slot's Y byte.

#### Scenario: WHEN a sprite lies inside the on-screen bounds
- **WHEN** a sprite lies inside the on-screen bounds (x in [32..216], y in [32..152])
- **THEN** the SPRITE macro SHALL write the sprite's Y/tile/attr/X into the OAM slot for that sprite

#### Scenario: WHEN a sprite lies outside the on-screen bounds
- **WHEN** a sprite lies outside the on-screen bounds (x < 32 or x > 216 or y < 32 or y > 152)
- **THEN** the SPRITE macro SHALL hide the sprite by writing 240 to the OAM Y byte

_Evidence: src/effects.c: SPRITE() macro_

### Requirement: Missile ammo persistence and new-game default
The m_ammo variable SHALL survive fb_reset, docking and hyperspace (stored in the BSS area that persists) and the codebase SHALL treat new games as supplying five missiles (as documented in the m_ammo comment).

#### Scenario: WHEN a frame-buffer reset, docking or hyperspace occurs
- **WHEN** a frame-buffer reset, docking or hyperspace occurs
- **THEN** the m_ammo variable SHALL retain its value (not be cleared by fb_reset in this bank)

#### Scenario: WHEN a new game is started
- **WHEN** a new game is started
- **THEN** m_ammo SHALL be supplied as five according to the source comment

_Evidence: src/effects.c: bss comment for m_ammo and declaration, src/effects.c: pragma bss-name("BSS") and variable m_ammo_

### Requirement: CHR upload routine
The fx_chr_impl routine SHALL stream the chr_spr table by writing its 1024 bytes to PPU_DATA (0x2007).

#### Scenario: WHEN fx_chr_impl is invoked
- **WHEN** fx_chr_impl is invoked
- **THEN** it SHALL write all 1024 bytes of chr_spr sequentially to the PPU_DATA port (0x2007)

_Evidence: src/effects.c: fx_chr_impl implementation_

### Requirement: Flight initialization and mode semantics
The flight(mode) routine SHALL treat mode 0 as arriving from a jump and mode 1 as launched from the station; it SHALL set environment parameters (risk = sys_risk[cur_sys], planet_r = 9000 + cur_sys * 600, sun_r = 26000) and clear object TYPE bytes (OB(i)[O_TYPE]=0) before starting flight.

#### Scenario: WHEN flight is called with mode==1
- **WHEN** flight is called with mode==1 (launched from the station)
- **THEN** it SHALL set starting ship coordinates sx=0, sy=-150, sz=-700 and mark the launch-from-station state

#### Scenario: WHEN flight is called with mode==0
- **WHEN** flight is called with mode==0 (arriving from a jump)
- **THEN** it SHALL treat the call as arriving from a jump (far from the station) and initialize environment parameters accordingly

_Evidence: src/main.c: flight() function fragment and header comment_
