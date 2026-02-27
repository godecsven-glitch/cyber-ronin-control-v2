# Wireless Video Systems (Teradek, Bolt) for Broadcast
## Quick Reference
| System | Range | Latency | Resolution | Use Case | Cost (AUD) |
|--------|-------|---------|------------|----------|------------|
| Teradek Bolt 4K LT | 150m | <1ms | 4K 60fps | Wireless monitoring, Steadicam | $3,500-5,000 |
| Teradek Bolt 6 | 600m | <1ms | 4K 120fps | Long-range wireless camera | $7,000-10,000 |
| Hollyland Mars 4K | 150m | 0.08s | 4K 30fps | Budget wireless (prosumer) | $800-1,200 |
| Paralinx Arrow-X | 900m | <2ms | 4K 60fps | High-end broadcast | $10,000-15,000 |

## Use this knowledge when:
- Planning wireless camera rigs (Steadicam, drone, moving vehicles)
- Replacing SDI cable runs with wireless links
- Multi-camera productions requiring mobility
- Director/client monitoring setups

---

## Teradek Bolt Systems

**Technology:**
- Proprietary zero-delay wireless (sub-1ms latency)
- Uncompressed HD/4K transmission
- AES-256 encryption (secure)

**Range:**
- **Line-of-sight:** 150-600 meters (depending on model)
- **Obstructed:** 30-100 meters (walls, trees reduce range)

**Use Cases:**
- **Steadicam/gimbal:** Camera operator wireless to video village
- **Jib/crane:** Long cable runs avoided
- **Wireless director monitor:** Real-time viewing without cables

**Models:**
- **Bolt 4K LT:** Entry-level, 150m range, AUD $3,500
- **Bolt 4K MAX:** Mid-range, 300m range, AUD $5,500
- **Bolt 6:** High-end, 600m range, 4K 120fps, AUD $9,000

**Power:**
- V-mount battery (camera side)
- AC power (receiver/monitor side)

---

## Hollyland Mars (Budget Alternative)

**Specs:**
- Latency: 0.08 seconds (80ms, acceptable for monitoring, not critical ops)
- Range: 150 meters line-of-sight
- Cost: AUD $800-1,200 (1/5 price of Teradek)

**Use Cases:**
- Budget productions (corporate, online content)
- Director monitoring (latency acceptable)
- Backup wireless (not primary camera feed)

**Limitations:**
- Higher latency (not suitable for live switching)
- Shorter range
- No encryption

---

## Frequency Licensing (Australia)

**Problem:**
- Wireless video uses 5 GHz spectrum
- Wi-Fi also uses 5 GHz (potential interference)

**Teradek Bolt:**
- Operates on licensed spectrum (requires ACMA permit)
- OR unlicensed ISM bands (crowded, less reliable)

**Licensing:**
- Class License (free, shared spectrum)
- Apparatus License (AUD $200-500/year, dedicated frequency)

**Best Practice:**
- Scout location (check for Wi-Fi congestion)
- Use licensed bands for critical broadcasts
- Redundancy (wired backup if wireless fails)

See: `wireless-frequency-licensing.md` for detailed licensing

---

## Multi-Receiver Setups

**Use Case:**
- 1 camera, multiple monitors (director, producer, DOP)

**Setup:**
- 1 Bolt transmitter (on camera)
- 3-4 Bolt receivers (multiple monitors)
- All receivers sync to single transmitter

**Cost:**
- Transmitter: AUD $2,500
- Receiver (each): AUD $2,000
- 4-monitor setup: AUD $10,500 total

---

## Range Extension

**Challenges:**
- 150m range insufficient for large venues (stadiums)
- Obstacles (buildings, trees) reduce range

**Solutions:**
- **Repeaters:** Bolt signal relayed through mid-point repeater
  - Doubles range (150m → 300m)
  - Cost: AUD $3,000 per repeater

- **Mesh network:** Multiple receivers/transmitters relay signal
  - Used in large outdoor events

---

## Related Knowledge Files
- `wireless-frequency-licensing.md` - Spectrum licensing
- `multi-camera-sports-broadcast.md` - Wireless integration
- `cameras/*.md` - Camera output specifications (HDMI/SDI)
