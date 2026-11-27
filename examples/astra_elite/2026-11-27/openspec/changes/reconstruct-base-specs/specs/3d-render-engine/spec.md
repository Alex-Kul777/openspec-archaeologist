# 3d-render-engine Specification

## Purpose
Provide a compact, high-performance wireframe 3D pipeline for the NES target, including object projection, object-centric transforms, and a double-buffered 1bpp framebuffer layout suitable for upload to CHR-RAM tiles.

## ADDED Requirements

### Requirement: exported-entrypoints
The renderer SHALL export its assembly entry points such as _draw_line, _fb_begin, _fb_submit, _fb_reset and object routines (_obj_center, _obj_wire, _obj_rot, _obj_fwd, _rot_all, _proj_ratio, etc.) so they are callable from C.

#### Scenario: link-time availability
- **WHEN** the assembly is assembled and linked into the ROM
- **THEN** other translation units (C code) can call into the assembly core using these symbols

_Evidence: src/gfx3d.s (.export lines at top)_

### Requirement: projection-near-test
The project routine SHALL treat 24-bit px,py,pz coordinates and SHALL signal "behind camera" by returning with the CPU carry flag set when the point fails the NEAR test.

#### Scenario: point behind the camera
- **WHEN** the projected point's pz is less than the NEAR threshold (or otherwise determined behind in project__behind)
- **THEN** the project routine SHALL indicate the point is behind the camera by returning with the CPU carry flag set

#### Scenario: point in front of the camera
- **WHEN** the point's pz is at or beyond the NEAR threshold
- **THEN** the project routine SHALL continue processing and return with carry clear (indicating not behind)

_Evidence: src/gfx3d.s (project: label and NEAR constant; project__behind and project__zok paths), src/gfx3d.s (comments above project: "project: px,py,pz (24 bit signed) -> psx,psy (16 bit signed screen coords). C=1: behind.")_

### Requirement: framebuffer-layout
The renderer SHALL use a 192x128 1-bit-per-pixel framebuffer laid out as two buffers in cartridge RAM with each half stored as 8 planes and per-row "cell touched" flags as documented in the gfx3d.s header comment.

#### Scenario: drawing to logical framebuffer
- **WHEN** assembly drawing routines execute on a frame buffer address
- **THEN** drawing routines SHALL write into the two-buffer 192x128 1bpp layout (top/bottom halves, 8 planes per half) described in the file

#### Scenario: tile upload expectation
- **WHEN** the framebuffer is prepared for CHR-RAM transfer
- **THEN** an uploader (NMI/frame uploader) SHALL be able to map the logical 192 tiles to CHR-RAM using the per-row touched flags

_Evidence: src/gfx3d.s (header comment: "Framebuffer: 192x128 px = 24x16 cells, 1 bit per pixel, two buffers in cartridge RAM... top and a bottom half ... 8 'planes')_

### Requirement: object-center-projection
The obj_center routine SHALL load the selected object's 3D coordinates using g_i-derived op pointer, SHALL call the project routine, and SHALL update c_vis and c_sx/c_sy according to the projection result.

#### Scenario: visible object center
- **WHEN** obj_center is called for an object whose projection is not behind the camera
- **THEN** obj_center SHALL increment c_vis and store the projected screen coordinates into c_sx/c_sy

#### Scenario: hidden object center
- **WHEN** obj_center is called for an object whose projection routine indicates behind (carry set)
- **THEN** obj_center SHALL set c_vis to zero (no increment) and return early when the object centre projects behind the camera

_Evidence: src/gfx3d.s (setop: builds op pointer from _g_i and _objs; _obj_center: jsr setop, reads (op),y into px/py/pz, calls project, sets _c_vis and stores psx->_c_sx/_c_sy), src/main.c (comment: "The wireframe 3D core lives in gfx3d.s")_
