# core-game-logic Specification

## Purpose
Implement the top-level game flow and rules: title/menu flow, star-system metadata, object initialization and enemy lifecycle, rewards and HUD updates, and the AI rule that clears distant foes so the player drive is not jammed.

## ADDED Requirements

### Requirement: Main menu dispatch
The program SHALL present a main menu containing the labelled entries and SHALL dispatch to market(), starmap()/warp flow, shipyard(), or flight() according to the selected menu index.

#### Scenario: Selecting TRADE MARKET
- **WHEN** the player selects the first menu entry (sel == 0) from the main menu
- **THEN** market() is invoked and control returns to the menu loop when market() finishes.

#### Scenario: Selecting STAR MAP and warping
- **WHEN** the player selects the STAR MAP entry (sel == 1) and starmap() indicates a successful destination selection
- **THEN** if starmap() returns true the game SHALL call warp_fx(), set cur_sys to dest_sys, call gen_prices(), and enter flight(0).

_Evidence: src/main.c: menu rendering prints ("TRADE MARKET","STAR MAP","SHIPYARD","LAUNCH") and calls menu(), src/main.c: branch handling sel==0 -> market(), sel==1 -> starmap()/warp_fx()/gen_prices()/flight(0), sel==2 -> shipyard(), sel==3 -> flight(1)_

### Requirement: Title initialization
On startup the title routine SHALL clear all object slots and SHALL spawn an initial T_BRUISER object and wait for player START/A input before proceeding.

#### Scenario: Title clears objects and spawns bruiser
- **WHEN** title() is executed during initial startup
- **THEN** all object slot types SHALL be set to 0 and a bruiser object SHALL be created via obj_set(0, T_BRUISER, ...).

#### Scenario: Title waits for start
- **WHEN** the title screen loop is running
- **THEN** the title loop SHALL wait until the player presses START or A before returning to play flow.

_Evidence: src/main.c: static void title(void) { for (i = 0; i < NOBJ; ++i) OB(i)[O_TYPE] = 0; obj_set(0, T_BRUISER, 0, 0, 520, 190); dust_init(); rot_setk(); ... loop reading pad and waiting for START/A }_

### Requirement: Kill and reward semantics
When an enemy is killed the game SHALL award credits and set HUD/message/SFX state according to the enemy type, clear the object slot, and record the kill via g_i and kills counter.

#### Scenario: Killing a bruiser
- **WHEN** kill_foe() is invoked for an object whose O_TYPE == T_BRUISER
- **THEN** the game SHALL increment kills (unless saturated), add 90 credits, set the congratulatory message, clear the object slot by setting its type to 0, set g_i to the killed object index, trigger fx_burst(), mark HUD credits dirty (HD_CR), and play explosion SFX.

#### Scenario: Killing a raider/other foe
- **WHEN** kill_foe() is invoked for an object whose O_TYPE != T_BRUISER
- **THEN** the game SHALL increment kills (unless saturated), add 35 credits, set an appropriate message, clear the object slot, set g_i, trigger fx_burst(), mark HUD credits dirty, and play explosion SFX.

_Evidence: src/main.c: static void kill_foe(u8 i) { u8 *o = OB(I_FOE + i); if (kills < 255) ++kills; if (o[O_TYPE] == T_BRUISER) { add_credits(90); set_msg("BRUISER DOWN! BOUNTY +90"); } else { add_credits(35); set_msg("RAIDER DOWN! BOUNTY +35"); } o[O_TYPE] = 0; g_i = I_FOE + i; fx_burst(); hud_dirty |= HD_CR; sfx_boom(); }_

### Requirement: Distant foe clearing
The enemy AI SHALL remove a distant ship (set its type to 0 and return) when the normalized distance nrm_sh is greater than or equal to 8 so it does not block player progress.

#### Scenario: Distant ship removal
- **WHEN** foe_ai() is called and the normalized ship distance nrm_sh >= 8
- **THEN** the enemy object SHALL be removed by setting its O_TYPE to 0 and foe_ai() SHALL return immediately.

_Evidence: src/main.c: static void foe_ai(u8 n) { ... /* A distant ship has left the encounter and must not jam the drive forever. */ if (nrm_sh >= 8) { o[O_TYPE] = 0; return; } ... }_

### Requirement: Star system metadata
The program SHALL expose compile-time arrays describing NSYS (12) star systems including names, x/y coordinates, economy and risk values in ROM.

#### Scenario: System table presence
- **WHEN** the code or UI references system metadata (for example during starmap display or price generation)
- **THEN** the build SHALL include arrays of NSYS entries for names, x/y coordinates, economy and risk that callers can index.

_Evidence: src/main.c: #define NSYS 12 ... static const char *const sys_name[NSYS] = { "ECHO", "KESTREL", "VANTA", "OMBRA", "JUNO", "HELIX", "ZENITH", "PYRE", "CALDER", "MIRA", "NIMBUS", "TALOS" }; static const u8 sys_x[NSYS] = {5,6,9,11,13,15,17,19,20,24,26,26}; static const u8 sys_y[NSYS] = {15,9,13,8,16,11,18,8,14,11,15,7}; static const u8 sys_econ[NSYS] = {2,0,2,1,0,3,3,2,1,0,1,3}; static const u8 sys_risk[NSYS] = {3,0,1,1,2,0,3,2,1,1,3};_
