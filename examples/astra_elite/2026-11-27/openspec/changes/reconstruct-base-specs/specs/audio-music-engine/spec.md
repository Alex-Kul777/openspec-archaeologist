# audio-music-engine Specification

## Purpose
Provide a lightweight NES music playback engine included in the ROM, with generated track data pulled into assembly. It supplies an API to request a song and performs per-frame music updates from the NMI, while leaving two other sound channels free for SFX.

## ADDED Requirements

### Requirement: Music playback request handling
The driver SHALL accept a playback request via _music_play which writes a request byte into _mus_req.

#### Scenario: Start song request
- **WHEN** call _music_play(song) with song in range 0..N-1
- **THEN** WHEN _music_play is called with a song index 0..N-1 THEN the driver SHALL store (song+1) into _mus_req so NMI code will start that song on the next tick.

#### Scenario: Stop music request
- **WHEN** call _music_play with 0xFF
- **THEN** WHEN _music_play is called with 0xFF constant (silence) THEN the driver SHALL store 0xFF into _mus_req and the music_tick SHALL stop playback and clear mus_on on processing that request.

_Evidence: src/music.s, ../build/music.inc (included by src/music.s)_

### Requirement: NMI-driven per-frame tick
The music_tick routine SHALL run from NMI and drive per-frame timing by decrementing mus_tick and performing channel updates when the tick counter hits zero.

#### Scenario: Idle tick
- **WHEN** NMI invokes music_tick and mus_on==0
- **THEN** WHEN music is not enabled (mus_on == 0) THEN music_tick SHALL return without doing music channel processing.

#### Scenario: Active tick tempo handling
- **WHEN** NMI invokes music_tick while mus_on==1 and mus_tick>0
- **THEN** WHEN mus_tick is non-zero THEN music_tick SHALL decrement mus_tick and return; when it reaches zero it SHALL reload mus_tick from mus_tempo and proceed channel processing.

_Evidence: src/music.s_

### Requirement: Song table and track data inclusion
The driver SHALL obtain song and track bytes via an included build artifact (../build/music.inc) and use a loop token ($FF) to control looping.

#### Scenario: Include generated music data
- **WHEN** Assembly assembled with ../build/music.inc present
- **THEN** WHEN the build includes music.inc THEN the assembly SHALL use songtab and track bytes from the included file to initialize mus_p/mus_tempo/mus_duty and mus_ptr/mus_start for channels.

#### Scenario: Loop token handling
- **WHEN** music_tick reads a track byte and compares to #$FF
- **THEN** WHEN a track byte equal to $FF is encountered by the channel parsing in music_tick THEN the driver SHALL interpret it as a loop marker (per comment) and handle loop behavior (control flow shows comparison with #$FF).

_Evidence: src/music.s_
