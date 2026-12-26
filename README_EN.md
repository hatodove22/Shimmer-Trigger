# Shimmer Trigger

[日本語](README.md) | **English**

**Unofficial, independent USB optical/electrical synchronization accessory for research recordings**

<img src="docs/images/hero_assembled.png" width="80%" alt="Shimmer Trigger assembled CAD">

> This independently designed research accessory is intended to interoperate with compatible Shimmer devices. It is not a product of Shimmer Research (Shimmer Sensing), nor has that company designed, approved, endorsed or certified it.

Shimmer Trigger generates an optical marker visible in a camera recording and an electrical marker recorded by a Shimmer analog input. Sending a USB serial command turns the LED off and drives the analog output low for 100 ms. The two marker signals provide a common event for aligning independently recorded video and sensor data. The command protocol is compatible with the previous laboratory USB trigger.

**Current hardware configuration: direct-wire PCB and screwless PLA enclosure.** The Rev B2 PCB replaces the JST header and optional jack with four direct-solder pads, including two independent parking pads, while retaining the electrical circuit, firmware, and compatible A4 enclosure. This is a research prototype with completed design, firmware build, CAD and manufacturing-file checks. Physical operation, print fit, durability and electrical safety remain unverified. Do not connect the trigger to human-attached instrumentation or use it for medical purposes.

## Downloads

| Item | Files |
|---|---|
| PCB fabrication | [Gerber and drill ZIP](hardware/production/ShimmerTrigger_RevB_Gerber.zip) |
| Assembly and components | [BOM](hardware/production/BOM.csv), [CPL](hardware/production/CPL.csv), [full component list](hardware/production/BOM_full.csv), [JLCPCB quote and placement corrections](docs/quote.md) |
| Editable KiCad project | [Project](hardware/ecad/ShimmerTrigger.kicad_pro), [PCB](hardware/ecad/ShimmerTrigger.kicad_pcb), [schematic](hardware/ecad/ShimmerTrigger.kicad_sch) |
| Mechanical CAD | [Enclosure STEP](mechanical/ShimmerTrigger_A4_Enclosure.step), [wire routing, enclosure and PCB STEP](mechanical/ShimmerTrigger_RevB_A4_WireRouting.step), [FreeCAD model](mechanical/ShimmerTrigger_RevB_A4_WireRouting.FCStd), [FreeCAD generation script](mechanical/generate_enclosure.py) |
| Individual enclosure STEP solids | [Base](mechanical/ShimmerTrigger_A4_Base.step), [lid](mechanical/ShimmerTrigger_A4_Lid.step) |
| 0.4 mm nozzle PLA print files | [Base STL](mechanical/print_ready/RevA4_PLA_base.stl), [lid STL](mechanical/print_ready/RevA4_PLA_lid.stl), [all fit and pull-test coupons](mechanical/print_ready/) |
| Firmware and host software | [firmware source](firmware/) (source-only public distribution), [host example](host/trigger.py) |
| Documentation and verification | [Japanese design report](docs/ShimmerTrigger_RevB_DirectWire_JP.pdf), [electrical design reference](docs/schematic_RevB.pdf), [verification records](validation/) |

STEP files contain the original enclosure and PCB geometry. Original vendor package models (including the Seeed XIAO model) are not redistributed here; official sources are linked below. The public renderings use the exact enclosure and PCB layout together with original dimension-based envelope models for all components, cables and mating connectors; they do not reproduce vendor STEP surfaces.

## 1. Specifications

| Parameter | Value |
|---|---|
| Microcontroller | Seeed Studio XIAO RP2040, soldered directly to 14 castellated pads |
| Host interface and power | USB-C; USB CDC serial at 115200; 5 V VBUS |
| Trigger command | One ASCII byte, `1` (no newline, no response) |
| Marker waveform | Idle: LED on and ADC high; active: both low for 100 ms; 40 ms recovery; recommended command interval ≥150 ms |
| Shimmer connection | Dedicated four-pole TRRS cable soldered directly to four through-hole pads (two independent parking pads): tip = ADC, sleeve = isolated ground, both rings unconnected |
| ADC output | Nominal 0–2.5 V; actual high level depends on ADC load and optocoupler characteristics |
| PCB | 48 × 60 × 1.6 mm, two-layer FR-4, top-side assembly |
| Enclosure | 53 × 65 × 12.6 mm; 73 mm long including reinforced cable saddle; LED top at 14.55 mm |
| Retention | Screwless, four outward-release integral base latches, PCB locating pins and lid keepers |
| Printing | PLA, 0.4 mm nozzle, 0.2 mm layers |

## 2. Signal generation and synchronization

When the RP2040 receives ASCII `1`, it drives D2 (GPIO28) high. The P-channel MOSFET Q1 turns both the visible LED and the optocoupler input off, causing the optical marker and the ADC output to go low. After 100 ms, D2 returns low, switching the LED and the analog marker back on.

```text
                    <-------- 100 ms -------->
USB RX '1'          |
MCU D2         LOW  | HIGH                    | LOW
LED            ON   | OFF                     | ON
ADC tip        HIGH | LOW                     | HIGH
```

USB CDC reception latency depends on the host operating system. Synchronize the independent recordings using the observed falling edges (or the recovery rising edges) of the optical and electrical markers, rather than assuming the host's transmission timestamp is the actual event time.

Real LED response, optocoupler switching, analog input loading, ADC sampling and camera exposure introduce timing offsets and jitter. These must be measured. The [analytical load sweep](validation/load_sweep.csv) is a model, not measured prototype data. The Shimmer sampling period also limits the temporal resolution of event alignment.

## 3. Electrical design and safety

- The USB VBUS supplies a functionally isolated power domain through a Murata **NXE1S0505MC-R7** DC/DC converter. C1, C2 and L1 form the input network. C3, the R4/R5 load resistors and TPS70925DBVR provide the regulated 2.5 V domain. The control signal crosses the boundary through the LTV-817S-TA1-B optocoupler (U2).
- R7 (1 kΩ) limits the normal output current. D2 and U4 form the output clamp network. The nominal normal-operation short-circuit upper bound is 2.55 V / 1 kΩ = 2.55 mA (approximately 2.58 mA at the resistor's −1% tolerance). This estimate assumes a functioning 2.5 V regulator; it is not a single-fault safety guarantee.
- The ADC's DC input impedance has not been established from the Shimmer documentation. Measure the input loading and verify that the voltage remains within the applicable 0–3 V input range. The repository includes a model-based sweep for loads such as 10, 20 and 100 kΩ.
- USB ground and ISO_GND must not be connected directly. The conservative copper spacing between the connected-pad envelopes of the two domains is at least 4.08 mm. This is a functional isolation boundary; it has not been qualified for creepage, dielectric withstand, leakage current or medical electrical safety.
- **Never use the trigger with electrodes or other human-attached Shimmer instrumentation, with a Shimmer connected to a charger or USB dock, or with an unidentified expansion connector.** This prototype is intended only for a dedicated off-body recording unit. Do not use a three-pole TRS plug, a stereo splitter or connect either ring contact to the circuit or ground. Do not connect or disconnect a powered TRRS plug.

### Dedicated cable and port identification

| TRRS contact | Connection |
|---|---|
| Tip | J2 pin 1 (TRIGGER_TIP) → selected ADC input |
| Ring 1 | J2 pin 3 (R1 NC, isolated parking pad) |
| Ring 2 | J2 pin 4 (R2 NC, isolated parking pad) |
| Sleeve | J2 pin 2 (ISO_GND) |

Do not confuse the Shimmer3 Proto3 J5 expansion port with Shimmer3R J3. On Shimmer3R J3, the tip is Int A3, Ring 1 is Int A2, Ring 2 is PV_SW, and the sleeve is GND. Verify the exact instrument, hardware module, connector location and analog-input mode against the relevant official documentation and the physical unit. Do not use the Shimmer3R J2 connector, which also supports I2C-related functions. Avoid connection to REGSW or PV_SW. Configure the corresponding ADC channel in the recording software. J2 has four plated through-hole pads with 0.9 mm drills and 2.2 mm copper width. The square TIP pad and round ISO_GND pad have a 3.2 mm pitch. The rear R1 NC and R2 NC pads are separate copper islands with no traces, vias, copper pours or shared net, and 1 mm local clearance. Ring 2 may carry a supply voltage on the instrument side; preserve electrical isolation of both parking pads.

Use a four-pole TRRS cable with flying leads, e.g. [Bitstrong BS-DCCPT-AUX-354P-1M](https://www.bitstrong.co.jp/store/bs-dccpt-aux-354p-1m/), nominal 3.5 mm jacket diameter and 28 AWG conductors. Identify each contact by continuity testing rather than wire color. Solder each otherwise-unused ring conductor to its corresponding R1 NC or R2 NC pad. With power disconnected, confirm no continuity from either pad to any other pad or USB ground, then insulate each exposed joint separately on both sides using suitable electronics-grade neutral-cure silicone or another nonconductive insulating material. Target a total underside protrusion, including insulation, of no more than 0.6 mm and verify the nominal 1.2 mm floor clearance physically. The parking pads retain spare conductors, not cable tension; the cable saddle supports the jacket.

With both units powered off, connect the verified TRRS cable. Power the Shimmer and start recording before supplying USB power to the trigger. At the end of a session, remove the trigger's USB power first, then stop and power off the Shimmer. Disconnect the TRRS plug only after confirming both units are off. Verify startup, shutdown and contact sequencing on the actual hardware.

## 4. Manufacturing and assembly

<img src="docs/images/exploded_assembly.png" width="80%" alt="Exploded assembly CAD">

1. Fabricate the PCB using the [Gerber ZIP](hardware/production/ShimmerTrigger_RevB_Gerber.zip): two-layer FR-4, 1.6 mm, 1 oz copper, green solder mask, white silkscreen, tented vias and lead-free HASL. The carrier PCB does not require castellated-hole processing; the XIAO module itself already has castellations.
2. For top-side assembly, use the BOM and CPL. Hand-solder A1 (XIAO), D1 (5 mm LED), U1 (isolated DC/DC) and L1 (15 µH). Hand-solder U3 (TPS70925DBVR) as well because it was unavailable at JLCPCB when quoted. Check [the quote record](docs/quote.md) for the current availability of U3 and the revised JLCPCB selection. Confirm part numbers, pinouts, polarity, and the placement orientations against the actual Gerber before ordering.
3. Solder the XIAO directly rather than adding pin headers or sockets. Use flux and tack two opposite terminals to align the module before soldering all 14 edge terminals. The underside pads are unused. Set the LED's lead length, insulation, polarity and protrusion height to fit the enclosure.
4. With power disconnected, check continuity, polarity, shorts and separation of the USB and isolated grounds. Without the Shimmer connected, verify power rails, LED behavior and the analog output waveform.
5. Print the enclosure as described below. Before seating the PCB, trim the cable jacket, strip approximately 2.5–3 mm from the ends of all four leads, tin them and insert them from the top. Solder from the underside and trim the protruding leads to at most 0.6 mm (nominal clearance to the enclosure floor is 1.2 mm). Confirm that both parking pads are electrically isolated, insulate their individual joints, and check the underside clearance. Place the PCB over the locating pins, then secure the outer cable jacket to the saddle so external tension cannot pull directly on the solder joints. Align the LED with the lid collar and engage all four latches.

<img src="docs/images/wire_detail.png" width="80%" alt="Direct-wire solder pads and reinforced cable saddle CAD">

<img src="docs/images/parking_pads.png" width="60%" alt="Four solder pads showing independent R1 and R2 NC parking pads">

Wire colors are illustrative; verify the contact mapping of the actual cable.

### PLA printing and screwless retention

- The STLs in [print_ready](mechanical/print_ready/) have already been oriented for printing: the base floor and exterior of the lid face the build plate. Start with a printer-specific PLA profile, 0.4 mm nozzle/line width, 0.2 mm layers, three wall lines, 15% infill, and no support. Tune temperature and cooling to the actual material and printer. Inspect the small latch ledges and slots for print defects or blockage.
- Print both nominal fit coupons first and inspect retention, whitening and cracking after approximately ten open/close cycles. Loose and tight variants are provided. The four base-integral cantilever latches deflect outward. To release the lid, use a nonconductive pick carefully in the shallow free-end recess, lift one end slightly and release the opposite end. Avoid overflexing the latches.
- The reinforced cable saddle has a maximum root width of 21 mm, a 5.35 mm height and two 2.4 mm wide reinforcing webs. Pass an approximately 2.5 mm wide nylon cable tie through the two slots, around the cable jacket and into the underside relief. Cut the excess from the top. The 3.5 mm jacket diameter used in CAD is nominal; verify the actual jacket dimensions. Verify the actual cable fit; consider a thin compliant sleeve for a smaller jacket rather than overtightening the tie. Never clamp bare individual wires. Leave slight slack along the approximately 9–12 mm internal lead path to the solder pads.
- Use the provided pull-test coupon for a controlled bench test, disconnected from power and not attached to a person. Secure the base coupon in a fixture, apply a 10 N axial force for ten seconds using a spring gauge, and repeat ten times. Check for cable slip, whitening, cracking and looseness. A simple nominal root stress estimate is about 0.70 MPa; it excludes stress concentrations, layer strength and cable-tie slip and is not a strength rating. Avoid leaving the PLA enclosure in hot environments.

## 5. Firmware and host interface

This public repository distributes firmware source only. Build it with PlatformIO, put the XIAO RP2040 into BOOTSEL mode, and copy the generated firmware.uf2 from the build output to the RPI-RP2 drive. The Seeed board platform is pinned to the tested commit.

```sh
pio run -d firmware
python -m pip install pyserial
python host/trigger.py COM5
```

Replace `COM5` with the actual XIAO serial port. The existing host scripts only need to send ASCII `1` at 115200 baud. Allow at least 150 ms between consecutive commands. The supplied host example sends one trigger by default.

## 6. Verification status

| Check | Result |
|---|---|
| KiCad DRC | Zero DRC violations, unconnected items or footprint errors |
| Net connectivity | 56 connected pins across 14 nets match the current PCB and schematic; the previous optional jack’s two redundant connections were removed, and two isolated parking pads added. Clearance from traces and filled zones checked on both copper layers. |
| Firmware | Successful PlatformIO build; state-machine tests pass for the 100 ms active pulse, 40 ms recovery and timer wraparound |
| CAD assembly | Zero modeled volumetric intersection between enclosure, PCB, component packages, XIAO, cable, tie and internal wire proxies |
| Latch release clearance | Four latches × eleven poses of simplified outward hook translation and lid lifting; zero intersection. This is not nonlinear FEA. |
| Print files | Nine closed-solid STLs; all successfully sliced with CuraEngine at 0.4 mm nozzle/0.2 mm layers and no support toolpaths |
| Physical prototype | Not yet produced. Electrical operation, actual timing/jitter, isolation, print fit, pull-out strength and durability require testing. |

Before use, measure the outputs with the Shimmer disconnected, using dummy loads, a differential or isolated probe and an LED photodiode. Then validate the matching optical/electrical event times on a dedicated off-body recording unit. Report the relative timing delay and jitter across repeated trials; do not interpret the nominal pulse duration or analytical load model as measured synchronization accuracy.

## 7. Documentation, credits and licensing

- [Shimmer3 Proto3 documentation](https://www.shimmersensing.com/support/documentation/shimmer3/hardware/proto3/), [Shimmer3 user manual](https://www.shimmersensing.com/support/documentation/shimmer3/user-manual/), [External synchronization](https://shimmersensing.com/wp-content/uploads/2022/11/Sync_Shimmer_with_External_System_rev.B.pdf)
- [Previous trigger protocol implementation](https://github.com/MonicaPH/SimpleArduinoHardwareTrigger/blob/main/triggering.ino)
- [Seeed XIAO RP2040 documentation](https://wiki.seeedstudio.com/XIAO-RP2040/), [official XIAO 3D model](https://files.seeedstudio.com/wiki/XIAO-RP2040/res/seeed-studio-xiao-rp2040-3d-model.zip), [Seeed OPL KiCad Library](https://github.com/Seeed-Studio/OPL_Kicad_Library)
- [Murata NXE1 data sheet](https://www.murata.com/products/productdata/8807031865374/kdc-nxe1.pdf), [TI TPS709 data sheet](https://www.ti.com/lit/ds/symlink/tps709.pdf), [TI TLV431 data sheet](https://www.ti.com/lit/ds/symlink/tlv431.pdf)
- [KiCad Libraries license](https://www.kicad.org/libraries/license/)

This public repository documents an unofficial research accessory. Original hardware is licensed CERN-OHL-P-2.0, original firmware and host software under MIT, and original documents and renderings under CC BY 4.0. See [LICENSE.md](LICENSE.md) for scope. Third-party footprints and dependencies remain subject to their respective licenses; see [THIRD_PARTY.md](THIRD_PARTY.md). Shimmer is a product name of Shimmer Research; inclusion of that name does not imply endorsement or certification of this prototype.


