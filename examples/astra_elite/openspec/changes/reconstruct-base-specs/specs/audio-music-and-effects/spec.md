# audio-music-and-effects Specification

## Purpose
This domain covers NES music playback for three distinct themes and the management of sound effects on shared APU channels, together with their integration into emulator and browser-based players. It ensures that generated banked music data and in-game sound triggers produce non-silent, finite audio output under JSNES and the HTML player. It also constrains channel usage so that music playback and sound effects can coexist without corrupting visual timing or game logic.

## ADDED Requirements

### Requirement: Channel Allocation Between Music and Effects
The audio subsystem SHALL allocate NES APU channels such that sound effects use pulse 1 and noise while the music driver owns pulse 2 and triangle.

#### Scenario: Music uses dedicated channels
- **WHEN** a music theme is playing via the music driver
- **THEN** the music driver’s use of pulse 2 and triangle SHALL leave pulse 1 and noise free for concurrent sound effects.

#### Scenario: Effects avoid music channels
- **WHEN** a sound effect is triggered alongside background music
- **THEN** sound effects SHALL be implemented using only pulse 1 and noise, without touching the music driver’s pulse 2 and triangle configuration.

_Evidence: src/main.c_

### Requirement: Three Music Tracks Produce Non-Silent Audio
The music playback engine SHALL provide three distinct tracks that, when selected via `_mus_req` in JSNES tests, produce finite non-silent stereo NES audio samples.

#### Scenario: Each track emits audio
- **WHEN** `_mus_req` is set to a value between 1 and 3 and the game runs long enough to play the requested song
- **THEN** the average energy per sample SHALL exceed a small threshold, indicating non-silent output for that track.

#### Scenario: Finite numeric samples
- **WHEN** `Game` is constructed with audio enabled and `nes.opts.onAudioSample` is invoked during emulation
- **THEN** every audio callback sample SHALL be a finite number for both left and right channels.

_Evidence: tools/kross-test-rom.js_

### Requirement: ROM Timing and Stack Safety Under Audio
The integrated ROM, including its music and effects code, SHALL respect PPU timing constraints and maintain a stack pointer of at least 0xC0 during JSNES-based timing tests.

#### Scenario: PPU writes constrained to vblank
- **WHEN** the JSNES memory map write hook observes writes to address 0x2007 while `_ppu_mask` indicates rendering is active
- **THEN** the number of PPU data writes to $2007 during visible scanlines SHALL remain zero or trigger a test failure.

#### Scenario: Stack usage stays within bounds
- **WHEN** the CPU emulate hook is used to track `REG_SP` over 360 frames of game execution
- **THEN** the emulated CPU stack pointer SHALL never drop below 0xC0 during extended runs.

_Evidence: tools/kross-test-rom.js_

### Requirement: Browser Player Audio Context and Sample Rate Synchronization
The browser-based player SHALL initialize an AudioContext when available and synchronize JSNES and PAPU sample rates to the context’s sampleRate before audio playback.

#### Scenario: AudioContext initialization
- **WHEN** `startAudio` is invoked and the environment provides `window.AudioContext` or `window.webkitAudioContext`
- **THEN** a ScriptProcessor node SHALL be created and connected to the audio destination when the browser supports AudioContext.

#### Scenario: Sample rate alignment
- **WHEN** `syncSampleRate` is called after audio context creation in the browser player
- **THEN** JSNES and its PAPU audio engine SHALL use the same sampleRate as the created AudioContext.

_Evidence: tools/make_player.py_

### Requirement: Runtime Audio Gating Based on Mute, Pause, and Visibility
The audio playback loop in the browser player SHALL gate ring buffer output by `muted`, `paused`, and `document.hidden`, producing silence when any of these conditions inhibit sound and consuming buffered samples only when playback is allowed.

#### Scenario: Muted or paused or hidden
- **WHEN** `muted` is true, or `paused` is true, or `document.hidden` is true during audio processing
- **THEN** the output samples from the ScriptProcessor SHALL be zeros regardless of ring buffer contents.

#### Scenario: Live playback
- **WHEN** `available > 0` and the game is unmuted, unpaused, and the document is visible
- **THEN** stereo samples SHALL be read from `ringL` and `ringR`, advancing the ring buffer indices and decreasing `available`, when conditions permit.

_Evidence: tools/make_player.py_

### Requirement: Deterministic HTML Player Structure and Audio Node Creation for Testing
The JSNES player harness SHALL ensure that the generated HTML player matches the offline page structure and that an audio node is constructible under the stubbed AudioContext used for tests.

#### Scenario: HTML integrity
- **WHEN** `kross-test-player.js` reads `index.html` and `play.html` and executes its assertions on equality and regex matching
- **THEN** the main HTML page contents and the offline player HTML SHALL be identical, and the NES ROM download link shall match the expected filename.

#### Scenario: Audio node presence
- **WHEN** the embedded player scripts execute with the stubbed `AudioContext` implementation provided by `kross-test-player.js`
- **THEN** a ScriptProcessor-like audio node object SHALL be created when the player code calls `createScriptProcessor` in the test environment.

_Evidence: tools/kross-test-player.js_
