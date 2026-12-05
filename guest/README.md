# Original guest: phase-1 diagnostic, not a flashable replacement

The user's ultimate target is an independently developed replacement for the G2's main firmware, not a phone application. This original freestanding guest is a deliberately small phase-1 hardware test. It does not use stock code, stock signatures, or firmware-specific peripheral shims. It runs on the unchanged reference CPU fixture, with an explicitly synthetic vector entry and fixture SysTick clock. It must not be installed on glasses.

The current test initializes BSS, sets VTOR, enables architectural SysTick, counts four delivered interrupts, alternates two cooperative task counters and writes completion/fault markers in reference DTCM. It is not a scheduler with context switching or an RTOS. It deliberately does not use unsupported peripherals or guessed G2 clocks.

## Replacement acceptance gates

1. Qualify a common hardware board for the original exact image and independent guest, including real boot/reset/NVM behavior. Existing qualification remains blocked.
2. Establish actual bootloader handoff, executable partition, update authorization, version handling, secure boot and recovery with lawful documentation. Do not invent keys or assume a custom payload will be accepted.
3. Implement production startup, exception handling, scheduler, heap/stack limits, interrupt/time/power HAL using measured hardware and published registers. Retain independently verified stock peripheral firmware where compatible; do not replace touch, radio, audio or case firmware unnecessarily.
4. Implement both temple role and FPC link, radio transport, display/GPU, touch, sensor, power/battery drivers. Validate communication timing and failure recovery with real traces. Avoid increasing physical resource bounds.
5. Implement original UI and application services, Arabic shaping and RTL display, BLE host integration, configuration and user-selectable features. These are future design targets, not implemented here.
6. Verify actual original and replacement boot on unchanged qualified board; compare with measured hardware, exercise interrupted updates and recover stock through an independently verified path. No flashing from CI and no release image until those checks pass.

The public repo contains only original source, tooling and public reference metadata. No proprietary binaries are committed. A raw guest.bin is deliberately not an EVENOTA update, not signed, and not distributable as an installable firmware.

Run: python3 guest_probe.py (pinned Renode image already present, clang/lld/llvm installed).
