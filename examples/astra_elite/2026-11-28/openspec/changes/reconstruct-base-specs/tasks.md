# Tasks

## core-game-logic
- [x] Implement the main menu loop rendering labels and dispatch logic that calls market(), starmap(), shipyard(), flight(), and cycles difficulty. _(evidence: src/main.c)_
- [x] Implement title() initialisation: clear object table, spawn starting bruiser via obj_set, initialise particle/dust and rotation state, and wait for START/A input. _(evidence: src/main.c)_
- [x] Implement enemy kill handling (kill_foe): award different bounties for T_BRUISER vs others, set message text, clear object slot, increment kills, set g_i, trigger fx_burst() and explosion SFX, and mark HUD credit field dirty. _(evidence: src/main.c, src/effects.c)_
- [x] Implement foe_ai() logic including the distant-ship check (nrm_sh >= 8) to remove faraway foes and prevent drive jamming; rely on normalized position/state produced by gfx3d.s routines. _(evidence: src/main.c, src/gfx3d.s)_
- [x] Encode star-system metadata tables (names, coordinates, economy, risk) in ROM and provide automated tests exercising combat edge cases and encounter capacity (see tools/kross-test-combat.js). _(evidence: src/main.c, tools/kross-test-combat.js)_

## gfx-3d-renderer
- [x] Implement the framebuffer layout, zero-page temporaries and the page/byte mapping comment in src/gfx3d.s so the renderer stores a 192x128 1bpp framebuffer split into two buffers and top/bottom halves as described. _(evidence: src/gfx3d.s)_
- [x] Define and export the assembly API symbols (drawing primitives, framebuffer control, object routines and data symbols) via .export directives so they are callable from C and test harnesses. _(evidence: src/gfx3d.s, src/gfx3d.s (.export lines))_
- [x] Implement starfield helper routines: _fx_starfield_impl for circle occlusion using _oc_x/_oc_y/_oc_r and _fx_clear_sprites to clear OAM entries (writing sentinel 240) as implemented in src/stars.s. _(evidence: src/stars.s)_
- [x] Add C-side extern declarations and callers (main.c and effects.c) for the assembly-provided symbols (objs, sintab, obj_center and other shared 3D routines) so the game logic and effects can invoke the renderer and helpers. _(evidence: src/main.c, src/effects.c)_
- [x] Provide a small test harness (tools/kross-test-render.js) that exercises draw-line/clip behaviour and inspects the PRG-RAM framebuffer slice to validate that drawing writes into the expected PRG-RAM region. _(evidence: tools/kross-test-render.js)_

## audio-music
- [x] Implement the 6502 assembly music driver exposing music_tick and _music_play and declaring zeropage state (mus_ptr, mus_p, mus_tick, mus_tempo, mus_duty, mus_on, _mus_req). _(evidence: src/music.s)_
- [x] Create a generator (tools/gen_music.py) that encodes notes into integer indices, assembles tracks as note:length pairs and appends 0xFF terminators for inclusion into the assembly build. _(evidence: tools/gen_music.py)_
- [x] Include the generated music.inc in the assembly build (via .include "../build/music.inc") so the driver can read tempo/duty and per-track data at runtime. _(evidence: src/music.s)_
- [x] Add a runtime test harness that exercises audio generation and asserts non-silent audio for several tracks (the test invokes the music request and runs frames while collecting audio samples). _(evidence: tools/kross-test-rom.js)_
- [x] Document and implement the channel ownership convention in the engine (comments and code show effects use pulse1/noise while music owns pulse2/triangle). _(evidence: src/main.c)_

## nes-runtime
- [x] Emit iNES header declaring 4 PRG banks, CHR-RAM and mapper 1 with battery bit (implemented in the HEADER segment of src/crt0.s). _(evidence: src/crt0.s)_
- [x] Implement reset sequence that resets and configures MMC1: write 0x80 to $8000 then issue MMC1 control writes (implemented by the MMC1 macro and reset label in src/crt0.s). _(evidence: src/crt0.s)_
- [x] Implement select_bank routine and FXCALL macro to perform PRG bank switches and provide banked-call wrappers for FX and game subsystems (implemented in src/banks.s). _(evidence: src/banks.s)_
- [x] Embed CHR assets into the ROM via .incbin into symbols _chr_bg and _chr_spr (see .incbin directives in src/crt0.s). _(evidence: src/crt0.s)_
- [ ] Provide deterministic JSNES-based runtime checks that validate mapper type, basic PPU output and that the ROM boots (the repository includes test harness scripts to exercise the built novadrift.nes and assert mapper and screen contents). _(evidence: tools/kross-test-rom.js, tools/kross-test-player.js)_

## web-player-and-tests
- [x] Generate the offline web player pages (index.html and play.html) by embedding JSNES and the ROM into a single HTML template and write both files identically (tools/make_player.py produced play.html and index.html). _(evidence: tools/make_player.py, play.html, index.html)_
- [x] Implement a Node-based player test harness that extracts inline <script> blocks from the generated page, executes the last script inside a vm.Context, and supplies deterministic browser stubs (canvas, AudioContext, performance/requestAnimationFrame, localStorage, navigator.getGamepads). _(evidence: tools/kross-test-player.js)_
- [x] Add deterministic rendering verification: stub canvas.getContext/putImageData to count draws and assert a minimum number of draws after a fixed simulated run to confirm the player renders frames. _(evidence: tools/kross-test-player.js)_
- [x] Implement a ROM exercise tool that parses build/novadrift.dbg and build/novadrift.lbl to build a symbol map, instantiates jsnes.NES with an onFrame callback, and exposes helpers to run frames, read memory by symbol/address, and call ROM routines. _(evidence: tools/kross-test-rom.js, build/novadrift.dbg, build/novadrift.lbl)_
- [x] Add runtime checks in the ROM test tool main block to validate mapper type, on-screen title text, PPU VRAM expected bytes and that the screen buffer contains non-zero pixels; fail the run if any assertion does not hold. _(evidence: tools/kross-test-rom.js)_
