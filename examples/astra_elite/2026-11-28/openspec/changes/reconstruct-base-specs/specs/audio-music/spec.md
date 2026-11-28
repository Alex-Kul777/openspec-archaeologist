# audio-music Specification

## Purpose
Provide a compact NES music driver and a generator for song data used by the game. The driver exposes a small API to request playback and a tick function to advance music playback each NMI; the generator emits note tables and encoded tracks consumed by the driver.

## ADDED Requirements

### Requirement: Exported driver API
The assembly SHALL export music_tick and _music_play so other code can call the tick handler and request playback.

#### Scenario: Symbols available to linker/runtime
- **WHEN** the build exports assembly symbols, THEN the symbols music_tick and _music_play SHALL be available for other modules to call.
- **THEN** WHEN the build exports assembly symbols, THEN the symbols music_tick and _music_play SHALL be available for other modules to call.

#### Scenario: Caller uses playback API
- **WHEN** game code invokes _music_play, THEN the symbol must exist and accept the song request encoding documented in the driver.
- **THEN** WHEN game code invokes _music_play, THEN the symbol must exist and accept the song request encoding documented in the driver.

_Evidence: src/music.s_

### Requirement: Song request encoding
The driver SHALL encode a requested song in the zeropage byte _mus_req as song_number + 1, with the special value $FF representing stop/silence.

#### Scenario: Request a valid song
- **WHEN** _music_play is called with a song index value X in 0..N-1, THEN the driver SHALL store X+1 into _mus_req (the request slot).
- **THEN** WHEN _music_play is called with a song index value X in 0..N-1, THEN the driver SHALL store X+1 into _mus_req (the request slot).

#### Scenario: Request silence/stop
- **WHEN** _music_play is called with the value $FF, THEN the driver SHALL set _mus_req to $FF so that on the next music_tick the driver will clear mus_on and silence playback.
- **THEN** WHEN _music_play is called with the value $FF, THEN the driver SHALL set _mus_req to $FF so that on the next music_tick the driver will clear mus_on and silence playback.

_Evidence: src/music.s_

### Requirement: Track data format
Song and track data SHALL be represented as [note, length] byte pairs, with note value 0 indicating a rest and 0xFF acting as the loop/terminator marker.

#### Scenario: Generator emits track pairs
- **WHEN** tools/gen_music.py emits track data, THEN each track SHALL be encoded as successive note,length pairs and terminated by 0xFF.
- **THEN** WHEN tools/gen_music.py emits track data, THEN each track SHALL be encoded as successive note,length pairs and terminated by 0xFF.

#### Scenario: Driver reads notes and lengths
- **WHEN** the music driver reads track bytes from memory, THEN it SHALL interpret the bytes as note,length pairs with note 0 meaning rest and 0xFF indicating loop/end.
- **THEN** WHEN the music driver reads track bytes from memory, THEN it SHALL interpret the bytes as note,length pairs with note 0 meaning rest and 0xFF indicating loop/end.

_Evidence: src/music.s, tools/gen_music.py_

### Requirement: APU channel ownership
The music subsystem SHALL reserve pulse 2 for the lead voice and the triangle for bass, leaving pulse 1 and noise free for SFX.

#### Scenario: Music occupies lead/bass channels
- **WHEN** music is playing, THEN the driver SHALL control pulse 2 (lead) and the triangle (bass) channels for the music.
- **THEN** WHEN music is playing, THEN the driver SHALL control pulse 2 (lead) and the triangle (bass) channels for the music.

#### Scenario: SFX use remaining channels
- **WHEN** sound effects are played by game code, THEN pulse 1 and noise SHALL remain available for SFX (not owned by the music driver).
- **THEN** WHEN sound effects are played by game code, THEN pulse 1 and noise SHALL remain available for SFX (not owned by the music driver).

_Evidence: src/music.s, src/main.c_
