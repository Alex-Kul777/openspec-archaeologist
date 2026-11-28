# nes-runtime Specification

## Purpose
Provide the low-level startup, MMC1 mapper initialization and PRG-bank switching glue so the game runs on MMC1/mapper-1 ROM images with 64K PRG and CHR-RAM. Export runtime symbols and embed CHR blobs used by the PPU and game code.

## ADDED Requirements

### Requirement: ROM header and mapper identification
The ROM SHALL contain an iNES header that declares 4 x 16K PRG banks, zero CHR-ROM (CHR-RAM), and mapper 1 with the battery bit set as emitted in src/crt0.s.

#### Scenario: ROM image loaded by emulator
- **WHEN** the ROM is read by an NES emulator, the NES header bytes emitted in crt0.s are used to describe the cartridge layout
- **THEN** 

#### Scenario: Mapper and PRG-RAM presence validated
- **WHEN** test harness or emulator inspects the loaded ROM, the header flags SHALL cause the mapper type to be reported as mapper 1 and PRG-RAM (battery) to be enabled
- **THEN** 

_Evidence: src/crt0.s, README.md, tools/kross-test-rom.js_

### Requirement: MMC1 reset and control initialization on reset
On reset the startup code SHALL reset the MMC1 shift register by writing 0x80 to $8000 and SHALL program the MMC1 control by writing the value 0x0E to $8000 via the MMC1 macro sequence shown in src/crt0.s.

#### Scenario: Power-on reset executes MMC1 reset
- **WHEN** the reset label in crt0.s runs at power-on, it SHALL write 0x80 to $8000 to reset the MMC1 shift register
- **THEN** 

#### Scenario: MMC1 control configured
- **WHEN** the MMC1 reset sequence is followed, the reset code SHALL write the control byte 0x0E to $8000 using the MMC1 macro sequence (multiple STA $8000/LSR steps) to set mirroring/PRG/CHR mode as in src/crt0.s
- **THEN** 

_Evidence: src/crt0.s_

### Requirement: PRG bank switching mechanism and FXCALL wrapper
PRG bank switching SHALL be performed by the select_bank routine which issues multiple STA $E000 stores with LSR between them, and the FXCALL wrapper SHALL switch to the banked implementation (A=1/jsr select_bank), call it, then restore the bank (A=0/jmp select_bank) as defined in src/banks.s.

#### Scenario: Selecting a PRG bank
- **WHEN** select_bank is invoked with A containing the bank-control bits, it SHALL perform a sequence of STA $E000 separated by LSR instructions (five stores) to drive the mapper's shift-register writes as implemented in src/banks.s
- **THEN** 

#### Scenario: Calling banked implementations
- **WHEN** a banked FXCALL-wrapped function is invoked, the wrapper SHALL set A=1 and call select_bank to switch into the implementation bank, jsr the implementation, then set A=0 and jump to select_bank to restore the previous bank
- **THEN** 

_Evidence: src/banks.s_

### Requirement: Embedded CHR assets
The build SHALL embed CHR binary blobs into the ROM: build/chr_bg.bin at symbol _chr_bg and build/chr_spr.bin at symbol _chr_spr via .incbin in src/crt0.s.

#### Scenario: CHR background inclusion
- **WHEN** the assembly is linked, the background CHR binary SHALL be included into the ROM at symbol _chr_bg via .incbin of build/chr_bg.bin
- **THEN** 

#### Scenario: CHR sprite inclusion
- **WHEN** the assembly is linked, the sprite CHR binary SHALL be included into the ROM at symbol _chr_spr via .incbin of build/chr_spr.bin
- **THEN** 

_Evidence: src/crt0.s_

### Requirement: Exported startup and runtime symbols
The startup module SHALL export __STARTUP__ (absolute = 1) and SHALL export runtime helper symbols and zero-page symbols (for example _ppu_wait_nmi, _pad_poll, _vbuf, _chr_bg, _chr_spr and those declared with .exportzp) as declared in src/crt0.s.

#### Scenario: Startup symbol available to linker
- **WHEN** the assembly exports symbols, the symbol __STARTUP__ SHALL be exported as an absolute symbol as declared in crt0.s
- **THEN** 

#### Scenario: Runtime helpers exported
- **WHEN** other code links against the runtime, symbols like _ppu_wait_nmi, _pad_poll, _vbuf, _chr_bg, _chr_spr and zero-page exports declared with .exportzp SHALL be available for external linkage as indicated in crt0.s
- **THEN** 

_Evidence: src/crt0.s_
