# Read a Type C packet

[Overview](../README.md) · [Field register](../register/README.md) · [Studies](../research/README.md)

A decoded Type C packet has **368 bytes**. Offsets start at zero, so the final byte is `0x16F` (367). Multibyte values use little-endian order. The extension begins at `0x158`. An absent byte in a shorter packet is missing data.

## Read a few useful fields

| Offset | Type | Meaning |
| --- | --- | --- |
| `0x000` | 4 bytes | Expected signature `0S7G` with a leading zero |
| `0x03C` | float32 | Engine speed in rpm |
| `0x04C` | float32 | Magnitude of local longitudinal speed in m/s |
| `0x070` | int32 | Packet counter |
| `0x08E` | uint16 | Status word. Several bits can be set together |
| `0x091`, `0x092` | uint8 each | Indicated throttle and brake command |
| `0x124` | int32 | Vehicle ID. Zero can occur during transitions |
| `0x13C`, `0x13D` | uint8 each | Upstream throttle and modulated brake |
| `0x158–0x15B` | 4 bytes | Surface under each wheel, in driver-relative order |

Wheel order is front left (FL), front right (FR), rear left (RL), rear right (RR). For physical units and exceptions consult the [complete field table](../register/fields.csv).

## Python example

Pass one decoded packet as `bytes`. The example uses only the standard library.

```python
import struct

def read_packet(data):
    if len(data) != 368 or data[:4] != b"0S7G":
        raise ValueError("Expected a decoded Type C packet")
    flags = struct.unpack_from("<H", data, 0x08E)[0]
    return {
        "car_id": struct.unpack_from("<i", data, 0x124)[0],
        "packet_id": struct.unpack_from("<i", data, 0x070)[0],
        "rpm": struct.unpack_from("<f", data, 0x03C)[0],
        "speed_kmh": 3.6 * struct.unpack_from("<f", data, 0x04C)[0],
        "state_bit_3": bool(flags & 0x0008),
        "throttle_bytes": (data[0x091], data[0x13C]),
        "front_left_word": struct.unpack_from("<I", data, 0x140)[0],
    }
```

A set bit 3 accompanies the observed transmission state. It cannot measure clutch travel. Keep the two throttle bytes separate because [small positive commands can produce two zeros](../research/throttle-zero.md). The raw front-left word distinguishes +0 (`0x00000000`) from −0 (`0x80000000`).

## Before comparing samples

1. Preserve the original packet, receive time, decoder version and session context. Split on vehicle changes, reset counters, duplicates, gaps and frozen motion.
2. Keep monotonic receive time and the game lap timer separate. See [UDP reception and lap timing](../research/udp-timing.md).
3. Select comparable driving phases. Record assists and setup independently. A brake signal alone cannot identify ABS mode.
4. Keep `0x154` signed, including values above one. The [reference experiment](../research/reference-checks.md#0x154--normalized-driving-torque) supports a torque ratio only at steady full throttle in four configurations.

For working examples with local data, see [CSV input and checks](../scripts/README.md).
