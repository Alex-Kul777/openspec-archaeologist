# platform-bootstrap Specification

## Purpose
Define and implement the NES program entry, interrupt vectors and MMC1 bank configuration for the Nova Drift ROM, providing a stable memory layout and hardware initialization on which the rest of the game code can rely.
Ensure the MMC1/SNROM cartridge is described correctly to emulators via the iNES header and that PRG/CHR‑RAM and PRG‑RAM are brought into a known state before calling C `main`.
Expose low‑level bootstrap helpers and data segments so that higher‑level subsystems can safely assume the platform has been initialized.

## ADDED Requirements

### Requirement: Correct iNES header and mapper configuration
The platform-bootstrap SHALL define an iNES header in the `HEADER` segment that configures mapper 1 with four 16K PRG banks, CHR-RAM and the battery bit set so that PRG-RAM is mapped by emulators.

#### Scenario: Emulator identifies mapper 1 and memory sizes
- **WHEN** `novadrift.nes` is loaded into a compliant NES or emulator that honors the iNES header bytes.
- **THEN** the emulator’s ROM loader SHALL report mapper type 1 with 4×16K PRG banks and CHR‑RAM, and map PRG‑RAM according to the battery bit.

#### Scenario: Header bytes remain consistent
- **WHEN** the ROM is rebuilt without modifying the `HEADER` segment in `src/crt0.s`.
- **THEN** any future rebuild of `novadrift.nes` with unchanged `HEADER` segment SHALL preserve the same mapper and PRG/CHR layout as defined in `crt0.s`.

_Evidence: src/crt0.s_

### Requirement: MMC1 reset and initial bank setup
The platform-bootstrap SHALL reset the MMC1 shift register and program its control, CHR, and PRG registers during the `reset` routine so that PRG bank 0 with PRG-RAM enabled and CHR bank 0 are active with vertical mirroring.

#### Scenario: Reset sequence programs MMC1
- **WHEN** the NES CPU executes the `reset` label in `src/crt0.s` after power-on or reset.
- **THEN** the MMC1 control, CHR bank and PRG bank registers SHALL be initialized to vertical mirroring, PRG mode 3, CHR bank 0 and PRG bank 0 with PRG-RAM enabled.

#### Scenario: Subsequent code runs in expected PRG bank
- **WHEN** game logic or C `main` begins execution following the `jmp start` in the `reset` routine.
- **THEN** code in the startup and main subsystems SHALL execute from PRG bank 0 mapped at `$8000` as established by the MMC1 writes.

_Evidence: src/crt0.s_

### Requirement: RAM and OAM clearing before main
The platform-bootstrap SHALL clear NES internal RAM and initialize OAM with offscreen sprite data in the `start` routine before enabling interrupts or calling higher-level code.

#### Scenario: Internal RAM cleared
- **WHEN** the `start__clr` loop in `src/crt0.s` runs during the `start` routine.
- **THEN** all addresses in the ranges `$0000`–`$07FF` except the stack pointer SHALL be written with zero by the startup loop.

#### Scenario: OAM initialized offscreen
- **WHEN** the `start__oam` loop executes after RAM clearing in the `start` routine.
- **THEN** the OAM region at `$0200` SHALL be filled with `$F0` Y coordinates to position sprites offscreen.

_Evidence: src/crt0.s_

### Requirement: Stack and C runtime initialization
The platform-bootstrap SHALL set the C software stack pointer to the top of RAM at `$0800` and invoke the `copydata` routine to prepare C runtime data before transferring control to higher-level logic.

#### Scenario: C stack pointer set
- **WHEN** the `start` routine executes the `lda`/`sta` sequence configuring `sp` immediately before calling `copydata`.
- **THEN** the C software stack pointer at zero page symbol `sp` SHALL be initialized to point to `$0800` as the top of RAM.

#### Scenario: Initialized data copied into RAM
- **WHEN** `jsr copydata` is invoked during the `start` routine.
- **THEN** the C runtime’s initialized data segments SHALL be copied from ROM into RAM according to `copydata`.

_Evidence: src/crt0.s_

### Requirement: Interrupt vectors and NMI configuration
The platform-bootstrap SHALL define the NES interrupt vectors to point to the `nmi`, `reset`, and `irq` routines and configure PPU control to enable NMI-driven rendering after startup.

#### Scenario: Vectors table points to handlers
- **WHEN** the CPU reads the last six bytes of the ROM for interrupt vectors on reset or interrupt entry.
- **THEN** the NES CPU’s NMI, RESET and IRQ vectors SHALL reference the `nmi`, `reset` and `irq` labels in the `VECTORS` segment.

#### Scenario: NMI enabled for rendering
- **WHEN** the `start` routine completes RAM/OAM clearing and data copying and executes the `lda #$88` store to `PPU_CTRL` prior to gameplay.
- **THEN** the PPU control register SHALL have NMI enabled and sprites using pattern table 1 after startup, as set by the `lda #$88` write.

_Evidence: src/crt0.s, tools/kross-test-rom.js_
