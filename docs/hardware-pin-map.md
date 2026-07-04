# Hardware / Electrical Schematic Plan

This is a representative one-room circuit. The hackathon does not require real hardware. The goal is to show a physically sensible design for sensing/controlling 2 fans and 3 lights.

## Safety assumption

The ESP32 never connects directly to real AC mains. In a real office, AC loads would be isolated using relay modules, optocouplers, contactors, or current sensors. In this simulation, LEDs represent lights and low-voltage fan indicators represent fans.

## Components

- ESP32 DevKit
- 5 toggle/slide switches
- 3 LEDs for lights
- 3 × 220Ω resistors
- 2 DC motor/fan indicators
- 2 transistor/MOSFET drivers for fans
- 2 flyback diodes for motors
- Optional ACS712 current sensor
- Breadboard and jumper wires

## Pin mapping

| Device | Type | ESP32 input pin | ESP32 output pin | Simulated load |
|---|---|---:|---:|---|
| Light 1 | Light | GPIO13 | GPIO23 | LED + 220Ω resistor |
| Light 2 | Light | GPIO12 | GPIO22 | LED + 220Ω resistor |
| Light 3 | Light | GPIO14 | GPIO21 | LED + 220Ω resistor |
| Fan 1 | Fan | GPIO27 | GPIO19 | DC motor/fan indicator through transistor |
| Fan 2 | Fan | GPIO26 | GPIO18 | DC motor/fan indicator through transistor |
| Room current sensor | Current sensing | ADC GPIO34 | N/A | ACS712 analog output |

## Switch wiring

For each switch:

```text
One switch terminal → GND
Other switch terminal → ESP32 input GPIO
ESP32 pin mode → INPUT_PULLUP
```

Meaning:

- Switch open = HIGH = OFF
- Switch closed = LOW = ON

This avoids floating input pins.

## Light LED wiring

```text
ESP32 output GPIO → 220Ω resistor → LED anode
LED cathode → GND
```

## Fan indicator wiring

```text
ESP32 GPIO → transistor/MOSFET gate/base
Fan/motor positive → external 5V
Fan/motor negative → transistor drain/collector
Transistor source/emitter → GND
Flyback diode across motor
Common GND between ESP32 and fan supply
```

## Optional current sensor

```text
ACS712 VCC → 5V
ACS712 GND → GND
ACS712 OUT → ESP32 ADC GPIO34
Load power line passes through ACS712 current path
```

The ESP32 reads the analog output and can estimate current. The hackathon implementation still uses simulated wattage for reliable demo behavior.

## Wokwi/Tinkercad build steps

1. Place ESP32 DevKit.
2. Add 5 switches and connect them to GPIO13, GPIO12, GPIO14, GPIO27, GPIO26 with INPUT_PULLUP behavior.
3. Add 3 LEDs with resistors on GPIO23, GPIO22, GPIO21.
4. Add 2 fan indicators or DC motors controlled by GPIO19 and GPIO18 through transistor drivers.
5. Optionally add ACS712 output to GPIO34.
6. Take a screenshot and save it as `docs/hardware-schematic.png` or include the provided `docs/hardware-schematic.svg` as the conceptual schematic.
