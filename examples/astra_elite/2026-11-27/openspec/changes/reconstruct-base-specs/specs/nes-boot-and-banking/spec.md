# nes-boot-and-banking Specification

## Purpose
Provide the NES ROM header, early reset/startup and MMC1 mapper programming needed to boot the game and to switch PRG banks for foreground code. It supplies low-level helpers (MMC1 programming, select_bank and FXCALL) used by runtime code to invoke routines that live in a switchable PRG bank.

## ADDED Requirements

### Requirement: iNES header
The build SHALL include an iNES header as defined in src/crt0.s that declares 4x16K PRG, CHR-RAM and mapper 1 with the battery bit set.

#### Scenario: ROM contains iNES header
- **WHEN** the assembled ROM image is produced from src/crt0.s THEN the file SHALL contain an iNES header segment that emits the bytes: "NES", $1A, .byte 4, .byte 0, .byte $12, $00 and reserved zeroes (the .segment "HEADER" block in src/crt0.s)
- **THEN** 

#### Scenario: Emulator recognizes mapper
- **WHEN** the ROM built from the source is loaded into an NES emulator (see tools/kross-test-rom.js) THEN the mapper type SHALL be reported as 1 (mapper 1), consistent with the header byte $12
- **THEN** 

_Evidence: src/crt0.s: .segment "HEADER" and following .byte sequence_

### Requirement: MMC1 reset and initial mapper registers
On reset the code SHALL reset the MMC1 shift register and program initial MMC1 registers by performing the documented writes to $8000, $A000 and $E000 using the MMC1 macro (see reset in src/crt0.s).

#### Scenario: Reset programs MMC1
- **WHEN** the CPU reset vector is taken (reset label in src/crt0.s) THEN the reset code SHALL execute SEI/CLD/TXS and perform a reset write to $8000 (lda #$80; sta $8000) followed by programming mapper control and banks using the MMC1 macro (writes to $8000, $A000, $E000)
- **THEN** 

#### Scenario: Jump to startup
- **WHEN** the MMC1 registers have been programmed in reset THEN the reset routine SHALL jmp to the start label to continue initialization
- **THEN** 

_Evidence: src/crt0.s: reset label and MMC1 macro usage (writes to $8000, $A000, $E000)_

### Requirement: Startup VBlank wait, RAM/OAM clear and data copy
The startup routine SHALL poll PPU_STATUS for VBlank, clear RAM and OAM, set the C runtime stack pointer and call copydata as shown in start in src/crt0.s.

#### Scenario: Wait for VBlank and clear memory
- **WHEN** start runs after reset THEN the startup code SHALL poll PPU_STATUS until VBlank (bit PPU_STATUS loops), clear multiple pages of RAM and OAM ($0000..$07FF and $0200 OAM area) via repeated STA instructions, and wait for the next VBlank before continuing
- **THEN** 

#### Scenario: Initialize stack and call data copy
- **WHEN** the memory is cleared and VBlank wait completes THEN the startup code SHALL initialize the C stack pointer (store to sp and sp+1) and call the copydata routine (jsr copydata) to relocate any data
- **THEN** 

_Evidence: src/crt0.s: start label, PPU_STATUS polling loops, memory/OAM clear loops, stack initialization and jsr copydata_

### Requirement: Runtime PRG bank switching and FXCALL trampoline
The code SHALL provide a select_bank routine that programs the mapper via five serial writes to $E000 and an FXCALL trampoline that switches to the alternate PRG, calls the implementation, and restores the bank mapping (see src/banks.s).

#### Scenario: Switch to alternate PRG for foreground routine
- **WHEN** a foreground routine that resides in a switchable PRG bank is invoked via an FXCALL (e.g. _fx_reset) THEN the trampoline SHALL set A=#1 and jsr select_bank to program the mapper (5 serial writes to $E000), jsr the implementation in the switched bank, then set A=#0 and jmp select_bank to restore the original bank mapping
- **THEN** 

#### Scenario: select_bank programs MMC1 serially
- **WHEN** select_bank executes THEN it SHALL perform five serial writes (sta $E000 with intervening lsr a instructions) to program the MMC1 register at $E000 as implemented in src/banks.s
- **THEN** 

_Evidence: src/banks.s: select_bank implementation and FXCALL macro and exports (select_bank, FXCALL uses A=1/0 and jsr select_bank around implementation)_
