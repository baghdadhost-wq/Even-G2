# Even-G2 — hardware-first emulator
Phase 1: one evidence-backed firmware-independent board. Phase 2: modified OS only after hardware qualification. This is an initial native CPU/memory foundation, not a bootable G2 yet.

Run `python3 -m unittest discover -s tests -v`, `python3 emulator.py inventory`, `python3 emulator.py native-probe` (pinned ARM64 Docker image required). `python3 emulator.py qualify` deliberately exits 2 until the real hardware is qualified. No vendor binaries or physical flashing. See AGENTS.md and HANDOFF.md.
