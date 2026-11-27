# tooling-and-asset-generation Specification

## Purpose
Provide developer tooling to generate ROM assets (CHR) and run deterministic, automated checks of the built NES ROM and the offline player pages during development.

## ADDED Requirements

### Requirement: CHR and header asset generator
tools/gen_chr.py SHALL generate the ROM CHR asset and header artifacts (build/chr.bin and src/gfx.h) as stated in its module docstring.

#### Scenario: Generate outputs
- **WHEN** the generator is invoked as a script
- **THEN** running tools/gen_chr.py SHALL produce the CHR and header outputs declared in its module docstring (build/chr.bin and src/gfx.h).

#### Scenario: Use FONT table
- **WHEN** the script processes character glyphs
- **THEN** the generator SHALL use the FONT mapping defined in the script to derive glyph/CHR data.

_Evidence: tools/gen_chr.py_

### Requirement: Offline player page parity and novadrift download link
kross-test-player.js SHALL assert that play.html and index.html are identical and that the offline player HTML contains a novadrift.nes download link.

#### Scenario: Pages match
- **WHEN** the player test script runs
- **THEN** the test SHALL assert equality of play.html and index.html and fail if they differ.

#### Scenario: NES download link present
- **WHEN** the HTML is parsed by the player test harness
- **THEN** the test SHALL assert that the HTML contains an anchor with href="novadrift.nes" and download="novadrift.nes".

_Evidence: tools/kross-test-player.js_

### Requirement: Parse build debug symbols
kross-test-rom.js SHALL parse build/novadrift.dbg for 'sym\t' symbol entries and SHALL also read build/novadrift.lbl to add any labels not already defined.

#### Scenario: Symbols from .dbg
- **WHEN** build/novadrift.dbg is present and contains 'sym\t' lines
- **THEN** the ROM test harness SHALL populate the symbols map by extracting name and hex value from lines starting with 'sym\t' in build/novadrift.dbg.

#### Scenario: Fallback from .lbl
- **WHEN** build/novadrift.lbl contains label lines and the symbol is undefined
- **THEN** the harness SHALL read build/novadrift.lbl and add labels parsed from lines matching /^al ([0-9a-f]+) \.(\S+)$/i for symbols that were not set by the .dbg file.

_Evidence: tools/kross-test-rom.js_

### Requirement: Headless JSNES Game harness and runtime checks
kross-test-rom.js SHALL provide a Game wrapper that loads novadrift.nes and SHALL provide a call() helper that isolates and runs a ROM routine to completion using a pushed synthetic RTS.

#### Scenario: Load ROM and run frames
- **WHEN** new Game(...) is constructed
- **THEN** the Game constructor SHALL create a jsnes.NES instance and load build/novadrift.nes so frames can be advanced with run(n).

#### Scenario: Isolated routine call
- **WHEN** Game.call(symbol, a, x) is invoked
- **THEN** Game.call SHALL set up the NES CPU state (stack pointer, ACC, X), push a synthetic RTS (bytes 0x5f,0xfe), set REG_PC to the routine address and emulate until the synthetic RTS is hit (asserting the routine returned within 1,000,000 cycles), returning ACC+X*256.

_Evidence: tools/kross-test-rom.js_
