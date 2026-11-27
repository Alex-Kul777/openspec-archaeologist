# web-player-and-rom-distribution Specification

## Purpose
Provide browser-playable pages and a packaged ROM for NOVA DRIFT — NES. The repository must produce identical online and offline HTML players with embedded JSNES and ROM data, and expose the ROM as a downloadable asset.

## ADDED Requirements

### Requirement: identical-pages
The repository SHALL provide index.html and play.html that are byte-for-byte identical.

#### Scenario: generator-writes-pages
- **WHEN** tools/make_player.py is executed to generate pages
- **THEN** index.html and play.html are written to the repository root by tools/make_player.py and contain the generated page content.

#### Scenario: test-asserts-equality
- **WHEN** tools/kross-test-player.js runs its equality check
- **THEN** the test in tools/kross-test-player.js will pass its assertion that index.html equals play.html.

_Evidence: tools/make_player.py, tools/kross-test-player.js, index.html, play.html_

### Requirement: html-download-link
The generated HTML pages SHALL include a download link referencing novadrift.nes using href="novadrift.nes" and download="novadrift.nes".

#### Scenario: html-contains-download-attribute
- **WHEN** the generated HTML is inspected (as done by the test assertion in tools/kross-test-player.js)
- **THEN** the HTML page includes an anchor with href="novadrift.nes" and download="novadrift.nes" so the ROM is offered as a download.

_Evidence: tools/kross-test-player.js, play.html, index.html_

### Requirement: inline-resources
The page generator SHALL inline the JSNES engine and SHALL base64-encode novadrift.nes into the generated HTML pages.

#### Scenario: embed-jsnes-and-rom
- **WHEN** tools/make_player.py reads tools/vendor/jsnes.min.js and novadrift.nes and writes index.html/play.html
- **THEN** the PAGE template written by tools/make_player.py contains an inlined JSNES script and an inlined base64 ROM payload in the generated HTML files.

_Evidence: tools/make_player.py, tools/vendor/jsnes.min.js, novadrift.nes, play.html_

### Requirement: rom-id-hash
The generator SHALL compute and inject a ROM identifier equal to the first 16 hex characters of the SHA-256 digest of the novadrift.nes bytes into the generated pages.

#### Scenario: stable-rom-id
- **WHEN** tools/make_player.py computes hashlib.sha256(rom_bytes).hexdigest()[:16] and injects it into the page
- **THEN** the generated page contains a ROM identifier equal to the first 16 hex characters of SHA-256 of the ROM bytes as produced by tools/make_player.py.

_Evidence: tools/make_player.py_
