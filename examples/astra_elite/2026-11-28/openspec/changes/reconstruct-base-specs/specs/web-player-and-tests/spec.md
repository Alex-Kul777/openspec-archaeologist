# web-player-and-tests Specification

## Purpose
Provide an offline browser player and Node-based test harnesses to run the generated NOVA DRIFT NES player in a deterministic environment, and to exercise the linked ROM (symbol resolution, frame capture and routine invocation) from host tooling.

## ADDED Requirements

### Requirement: Pages identity and packaging
The generated play/index HTML pages SHALL be identical files and SHALL include a downloadable novadrift.nes anchor.

#### Scenario: Verify pages are identical
- **WHEN** the Node harness reads both files and compares them
- **THEN** the test harness will assert that index.html equals play.html and fail if they differ

#### Scenario: Offline player contains ROM download link
- **WHEN** the harness inspects the generated HTML for href="novadrift.nes" download="novadrift.nes"
- **THEN** the test harness will find a novadrift.nes download anchor and pass the regex check

_Evidence: tools/kross-test-player.js, tools/make_player.py, play.html, index.html_

### Requirement: Deterministic browser API for player scripts
The Node test harness SHALL provide a minimal deterministic browser-like environment (document.getElementById -> screen with getContext/putImageData, AudioContext stub, performance.now/requestAnimationFrame, navigator.getGamepads, and localStorage backed by a Map) so embedded player scripts can render frames and receive input deterministically.

#### Scenario: Rendering produces frame draw calls
- **WHEN** the harness runs the embedded player script for a fixed number of virtual frames using run(180)
- **THEN** the harness asserts that the fake canvas putImageData was called enough times (draws>100) to indicate rendering occurred

#### Scenario: Input events are delivered
- **WHEN** the harness invokes key('keydown', ...) / key('keyup', ...) or click(id) to trigger registered listeners
- **THEN** the embedded player observes key events / clicks via the harness' events table and element .events handlers

_Evidence: tools/kross-test-player.js_

### Requirement: ROM symbol resolution and address access
The ROM test tool SHALL parse build/novadrift.dbg and build/novadrift.lbl to populate a symbol table and SHALL allow callers to resolve symbols to addresses and read memory at those addresses via Game.address and Game.get.

#### Scenario: Symbols parsed from debug files
- **WHEN** tools/kross-test-rom.js parses the .dbg and .lbl files and builds the symbols map
- **THEN** the Game.address(name) call returns a numeric address for named symbols parsed from build/novadrift.dbg or build/novadrift.lbl

#### Scenario: Memory reads by symbol or address
- **WHEN** a test uses Game.get with a symbol name or numeric address
- **THEN** Game.get(s|addr, bytes) will read memory at the resolved address

_Evidence: tools/kross-test-rom.js, build/novadrift.dbg, build/novadrift.lbl, novadrift.nes_

### Requirement: Isolated ROM routine invocation
The Game helper in tools/kross-test-rom.js SHALL provide an isolated call(s,a,x) mechanism that sets CPU registers, installs an RTS sentinel, runs the emulator, and returns a composed result after the routine returns.

#### Scenario: Invoke a ROM routine until return
- **WHEN** Game.call is used to invoke an in-ROM routine: it sets registers, pushes an RTS sentinel, sets REG_PC to the routine address and emulates until PC==0x5fff
- **THEN** the Game.call(s,a,x) helper will run NES CPU emulation until the synthetic RTS sentinel at 0x5fff is reached and return the accumulator/X composite

_Evidence: tools/kross-test-rom.js_
