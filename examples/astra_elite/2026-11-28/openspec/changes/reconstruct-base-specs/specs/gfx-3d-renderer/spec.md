# gfx-3d-renderer Specification

## Purpose
Provide the low-level 3D wireframe drawing core and supporting sprite/starfield helpers used by the game: framebuffer representation and drawing primitives in assembly, exported symbols for C linkage, and sprite occlusion/clearing utilities.

## ADDED Requirements

### Requirement: Framebuffer layout and storage
The renderer SHALL store a 192x128 1-bit-per-pixel framebuffer in two buffers in cartridge PRG-RAM, with each buffer split into top and bottom halves stored as 8 planes per half at pages starting $60 + buf*16 + half*8 + (y&7) and byte index ((y>>3)&7)*24 + (x>>3), and with the 24 bytes at offset 192 of each page holding the "cell touched" flags.

#### Scenario: Draw into buffer
- **WHEN** the 3D core draws pixels (for example via a line draw), THEN the pixel bits SHALL be written to the PRG-RAM pages computed as page($60 + buf*16 + half*8 + (y&7)) : ((y>>3)&7)*24 + (x>>3) and the cell touched flags SHALL be stored in the 24-byte area at offset 192 of that page, as described in the framebuffer comment.
- **THEN** Pixels and touched flags are updated in cartridge PRG-RAM according to the page/byte mapping

#### Scenario: Top/bottom bitplanes
- **WHEN** the framebuffer is presented, THEN the top half SHALL be mapped through bitplane 0 and the bottom half SHALL be mapped through bitplane 1 of the same 192 tiles (minimising CHR-RAM usage) as documented in src/gfx3d.s comment.
- **THEN** Top and bottom halves are represented through separate bitplanes of the same tiles

_Evidence: src/gfx3d.s (framebuffer comment and page mapping), tools/kross-test-render.js (uses draw routines and PRG-RAM slice as framebuffer)_

### Requirement: Exported assembly API
The assembly module SHALL export its drawing and object API symbols (including at least _draw_line, _fb_begin, _fb_submit, _fb_reset and the object/table symbols listed via .export in src/gfx3d.s) so they can be referenced and called from C code and test harnesses.

#### Scenario: Call drawing entrypoint from emulator/test harness
- **WHEN** the upper-layer C code or test harness invokes an exported routine (for example _draw_line), THEN the symbol SHALL be available for linkage/call as declared by the .export directives in src/gfx3d.s (e.g. _draw_line, _fb_begin, _fb_submit, _fb_reset, _obj_center, _obj_wire, _obj_norm, _obj_dot, _obj_fwd, _obj_rot, _obj_setid, _rot_setk, _rot_all, _move_all_z, _rsin, _proj_ratio and the data symbols such as _objs and _sintab).
- **THEN** The exported symbol resolves and may be invoked from C/test harness

#### Scenario: C-level extern resolution
- **WHEN** main.c or effects.c declare externs like objs or sintab, THEN they SHALL correspond to the exported assembly symbols (as shown by the .export and extern declarations).
- **THEN** C files SHALL refer to the assembly symbols by extern names

_Evidence: src/gfx3d.s (.export lines listing many exported symbols), tools/kross-test-render.js (calls g.call('_draw_line')), src/main.c (extern declarations referencing exported symbols)_

### Requirement: Starfield occlusion and OAM clearing
The starfield module SHALL provide _fx_starfield_impl to compute circle occlusion for the eight sprite stars using the _oc_x/_oc_y/_oc_r arrays and SHALL provide _fx_clear_sprites which clears sprite entries by writing 240 into the OAM sprite slots.

#### Scenario: Clear OAM sprites
- **WHEN** _fx_clear_sprites is called, THEN it SHALL write 240 into the OAM entries iterating from index 22*4 to 44*4-1 as implemented in src/stars.s (clearing sprite Y bytes to 240).
- **THEN** OAM sprite slots are cleared by writing the sentinel value 240

#### Scenario: Compute star occlusion
- **WHEN** _fx_starfield_impl is executed, THEN it SHALL read occlusion radii and positions from _oc_r/_oc_x/_oc_y and perform bounding-box rejection and normalization (no 32-bit multiplies) as implemented in src/stars.s.
- **THEN** Occlusion checks read occlusion arrays and perform bounding and normalization steps

_Evidence: src/stars.s (.export _fx_starfield_impl, _fx_clear_sprites and implementation), src/stars.s (uses _oc_x, _oc_y, _oc_r arrays and zero-page temporaries)_

### Requirement: Exported data tables and object array
The 3D core SHALL expose data symbols such as _objs and _sintab for use by C code and the effects subsystem so that high-level code can read/write object state and lookup tables provided by the assembly module.

#### Scenario: C code reads object array
- **WHEN** the game logic in main.c or effects.c references objs, sintab or other tables, THEN those references SHALL resolve to the exported symbols from the assembly 3D core (as listed in .export directives).
- **THEN** C code SHALL be able to access the object array and tables provided by the 3D core

#### Scenario: Shared 3D routines used by effects
- **WHEN** effects.c calls obj_center or other routines, THEN those SHALL be provided by the assembly exports (obj_center exported in src/gfx3d.s and declared extern in effects.c).
- **THEN** Effects code SHALL call into the 3D core routines

_Evidence: src/gfx3d.s (.export _objs, _sintab and other table symbols), src/main.c (extern u8 objs[NOBJ * 32]; extern const u8 sintab[17];), src/effects.c (extern declarations and usage of obj_center and shared 3D routines)_
