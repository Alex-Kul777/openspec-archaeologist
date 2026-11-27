# Tasks

## nes-boot-and-banking
- [x] Add crt0.s containing the iNES header (.segment "HEADER" with the bytes declaring 4x16K PRG, CHR-RAM and mapper/battery flags), the MMC1 macro and the reset/start labels that implement MMC1 initialization and startup VBlank/memory clear logic. _(evidence: src/crt0.s)_
- [x] Implement the MMC1 bit-serial programming macro (MMC1) and use it in reset to write the required control and bank values to $8000, $A000 and $E000. _(evidence: src/crt0.s)_
- [x] Implement runtime PRG bank switching: add select_bank routine that emits five serial writes to $E000 and provide the FXCALL macro pattern to switch banks, call implementation code and restore the bank mapping. _(evidence: src/banks.s)_
- [x] Implement the start routine that sets up PPU registers, polls PPU_STATUS for VBlank, clears zero page/ram/OAM, initializes the C stack pointer and calls copydata to relocate data. _(evidence: src/crt0.s)_
- [x] Export the runtime symbols used by higher-level code and tests (_fx_* exports, _chr_bg/_chr_spr, _vbuf, etc.) so that test harnesses and other modules can locate and invoke the boot and bank-switching routines. _(evidence: src/crt0.s, src/banks.s, tools/kross-test-rom.js)_

## 3d-render-engine
- [x] Implement the assembly wireframe core in src/gfx3d.s: define zero-page temporaries, the framebuffer layout comment, exports and the object/projection routines (setop, project, _obj_center, etc.). _(evidence: src/gfx3d.s)_
- [x] Implement the 24-bit fixed/fractional projection routine (project) with NEAR-plane test and power-of-two scaling loop (pshift) to produce 16-bit screen coordinates. _(evidence: src/gfx3d.s)_
- [x] Provide object access helper (setop) that computes the pointer into the objs array from g_i and expose obj_center entry that reads object coordinates, calls project and stores visibility/screen-position results for higher-level logic in main.c. _(evidence: src/gfx3d.s, src/main.c)_
- [x] Document and codify the framebuffer tile/plane layout (192x128, two buffers, top/bottom halves, 8 planes per half and per-row touched flags) so the NMI/frame uploader can map the pixel buffer into CHR-RAM tiles. _(evidence: src/gfx3d.s)_

## game-logic
- [x] Implement fixed per-object records and a position() helper that reads signed 24-bit little-endian coordinates from OB(i) (memory at 0x400 + i*32). _(evidence: src/effects.c: OB(i) macro and position(), src/effects.c: comment 'Position records store three signed little-endian 24-bit coordinates.')_
- [x] Implement sprite output routine with bounds-checking that writes directly into OAM and hides off-screen sprites by setting the Y byte to 240. _(evidence: src/effects.c: SPRITE() macro, src/effects.c: OAM defined as ((u8*)0x200))_
- [x] Implement CHR upload routine fx_chr_impl that streams chr_spr into PPU_DATA (0x2007) to update sprite tiles. _(evidence: src/effects.c: fx_chr_impl, src/effects.c: extern const u8 chr_spr[1024])_
- [x] Implement effects reset (fx_reset_impl) that clears effect state (oc_r[], m_request, m_hit, m_status, burst_age, launch_side, lock_id) in the FX BSS region. _(evidence: src/effects.c: fx_reset_impl, src/effects.c: variables oc_r[], m_request, m_hit, m_status)_
- [x] Implement the flight() routine that initializes system parameters (sys_risk[cur_sys], planet_r, sun_r), clears object TYPE fields and sets starting ship coordinates differently when launched from station vs arriving from jump. _(evidence: src/main.c: flight() fragment, src/main.c: comment describing mode 0 and mode 1)_
- [x] Expose frequently-used state variables in zero page (using pragma zpsym) to optimize per-frame access from assembly and C. _(evidence: src/effects.c: pragma zpsym declarations, src/main.c: pragma zpsym declarations)_

## audio-music-engine
- [ ] Implement the music NMI tick routine and zero-page state to step two channels (pulse2 and triangle), load song pointers from a song table and handle tempo, duty and loop tokens as shown in src/music.s. _(evidence: src/music.s)_
- [ ] Provide a build step (tools/gen_music.py) that emits ../build/music.inc containing songtab and per-track byte sequences matching the assembler include expected by src/music.s. _(evidence: src/music.s, ../build/music.inc)_
- [ ] Define and document the runtime API: expose _music_play fastcall for C code to request songs and ensure music_tick is invoked from the NMI entry point so music runs during VBlank. _(evidence: src/music.s, src/main.c)_
- [ ] Ensure zero-page symbols (_mus_req, mus_on, mus_tempo, mus_ptr, etc.) are reserved and not clobbered by other assembler modules; add comments or linker checks to keep layout consistent. _(evidence: src/music.s)_
- [ ] Document in README that three musical themes are present and that music generation tooling (tools/gen_music.py) must be run during build to regenerate ../build/music.inc used by the ROM. _(evidence: README.md, tools/gen_music.py)_

## tooling-and-asset-generation
- [ ] Implement the Game wrapper around jsnes.NES: construct jsnes.NES with emulateSound option and onFrame callback, load the novadrift.nes file, and expose run(frameCount), address(symbol), get(addr, bytes), call(symbol, a, x) and other helper methods used by the checks. _(evidence: tools/kross-test-rom.js)_
- [ ] Implement symbol extraction: parse build/novadrift.dbg for lines starting with 'sym\t' to populate symbols map and parse build/novadrift.lbl for 'al <hex> .<name>' lines to fill missing runtime/export symbols. _(evidence: tools/kross-test-rom.js)_
- [ ] Create a deterministic, headless browser environment in Node for the offline player: fake document nodes with getElementById, stubbed Canvas context that counts draws, AudioContext stubs, deterministic performance.now and navigator.getGamepads, and assert index.html === play.html and presence of the novadrift.nes download anchor. _(evidence: tools/kross-test-player.js)_
- [ ] Provide the CHR/font generation script: include a FONT mapping, produce binary CHR data and emit a header (src/gfx.h) describing glyph layout and any lookup tables required by the game build. _(evidence: tools/gen_chr.py)_
- [ ] Add test harness orchestration: collect named checks, run them, print PASS messages, and write a JSON result file into build/kross-checks/results.json summarizing passed checks. _(evidence: tools/kross-test-rom.js, tools/kross-test-player.js)_

## web-player-and-rom-distribution
- [x] Add a Python generator (tools/make_player.py) that reads novadrift.nes, base64-encodes it, reads tools/vendor/jsnes.min.js, injects both into an HTML PAGE template, computes a SHA-256 based ROM id (first 16 hex chars), and writes index.html and play.html. _(evidence: tools/make_player.py)_
- [x] Commit the generated HTML player pages (index.html and play.html) containing the canvas (#screen), UI elements, and inlined resources so the site can run offline. _(evidence: play.html, index.html)_
- [x] Add the novadrift.nes ROM binary to the repository root so it can be embedded into generated pages and offered as a downloadable asset. _(evidence: novadrift.nes)_
- [x] Add a Node-based smoke test (tools/kross-test-player.js) that loads the generated HTML, asserts index.html equals play.html, and checks the presence of the novadrift.nes download link. _(evidence: tools/kross-test-player.js)_
- [x] Add a JSNES runtime test (tools/kross-test-rom.js) that loads build artifacts and the novadrift.nes binary to exercise the ROM with the JSNES emulator in an automated environment. _(evidence: tools/kross-test-rom.js)_
- [x] Include the JSNES engine (tools/vendor/jsnes.min.js) used by the generator and by the test harness to provide an in-browser NES runtime. _(evidence: tools/vendor/jsnes.min.js)_
