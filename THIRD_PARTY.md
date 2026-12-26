# Third-party notices

## ECAD libraries
- **Seeed Studio OPL KiCad Library**, [source](https://github.com/Seeed-Studio/OPL_Kicad_Library), [XIAO-RP2040-SMD footprint](https://github.com/Seeed-Studio/OPL_Kicad_Library/blob/master/Seeed%20Studio%20XIAO%20Series%20Library/XIAO-RP2040-SMD.kicad_mod). The local corresponding XIAO_RP2040_Castellated_Direct.kicad_mod is an adaptation (recentered 14 edge pads, removed unused underside pads and paste apertures for hand assembly, updated outline). It is covered by the upstream CC BY-SA 4.0 license, reproduced in [Seeed_OPL_CC-BY-SA-4.0.txt](licenses/third_party/Seeed_OPL_CC-BY-SA-4.0.txt).
- **KiCad Libraries**, [source](https://github.com/KiCad/kicad-footprints) and [license](https://www.kicad.org/libraries/license/). Standard footprint-derived local cache files retain their upstream CC BY-SA 4.0 license with the KiCad exception. The upstream license and exception are reproduced in [KiCad_Footprints_LICENSE.md](licenses/third_party/KiCad_Footprints_LICENSE.md). The exception addresses design files using library elements. Third-party library-derived files are not relicensed as original work.

Original manufacturer 3D models (such as XIAO module STEP) are not included as CAD files. Official source: https://files.seeedstudio.com/wiki/XIAO-RP2040/res/seeed-studio-xiao-rp2040-3d-model.zip . The supplied STEP/FCStd models contain the original enclosure, bare carrier board and original illustrative wire routing only. Public images use original dimension-based proxy shapes instead of vendor package geometry; cable/connector envelopes are representative.

## Firmware and protocol
The previous external USB trigger protocol is described by [MonicaPH/SimpleArduinoHardwareTrigger](https://github.com/MonicaPH/SimpleArduinoHardwareTrigger), licensed GPL-3.0. This board implements the compatible interface independently using an active-high MCU output (inverted externally), a non-blocking state machine, 100 ms pulse and 40 ms recovery. The old source code is not bundled.

Build dependencies:
- [Seeed Studio platform-seeedboards](https://github.com/Seeed-Studio/platform-seeedboards), commit 8935c2d27cc01f93b2aa4b794d975a12887172e5, Apache-2.0; [license](licenses/third_party/Seeed_Platform_Apache-2.0.txt).
- [Arduino-Pico](https://github.com/earlephilhower/arduino-pico), LGPL-2.1, PlatformIO package framework-arduinopico 1.40402.0+sha.b506c010; [license](licenses/third_party/Arduino_Pico_LGPL-2.1.txt). The core and bundled SDK/dependencies may have additional license terms. This public repository contains firmware source only and does not distribute the compiled UF2 or dependencies. Anyone redistributing a binary must fulfill the applicable corresponding-source and relink requirements.

The original design is licensed as described in [LICENSE.md](LICENSE.md). Third-party rights and license conditions remain unchanged. Shimmer is used descriptively for compatibility and does not indicate origin, endorsement or certification.

