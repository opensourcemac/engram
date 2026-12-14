---
tags: [project, hardware]
updated: 2026-12-10
---

# Garden Bot

Soil moisture sensors on a microcontroller that send a text when a plant needs water.

## Status
- Four sensors running on the balcony.
- Texts arrive within a minute of the threshold.
- Battery life is the open problem, see [[Open Loops]].

## Parts
| Part | Why |
|---|---|
| Capacitive soil sensor | No corrosion, unlike the resistive kind |
| Low-power board | Deep sleep between readings |
| Small solar panel | Planned, to fix the battery |

## Next
- Measure current in deep sleep.
- Read every 30 minutes instead of every 5.
