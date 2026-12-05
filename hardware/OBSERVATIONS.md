# Exact upstream inventory
Read-only audit of Blackwall f8f632ae0a8e6146dfbbe6279b440ac8c82ccefa via pinned Git blobs:
- stock24 71 declarations, Faceclaw38 70; stock-only boot.
- 13 differing declarations: rtc_model, xip_guard, gpio_role_input, uart0_adapter, iom6, em9305_reset, spi_header, guard_mram_tail, ota_marker, mspi0_config, cpu_normal_sleep, mspi0_tx, imu_identity.
- Both have activationWork at 0x21000000 (64 KiB), excluded from the new reference RAM.
- Do not import PC-dependent responses; the source GPIO contract documents RD0 base 0x40010404, RD4 0x40010414, pin156 bit28, but physical level and temple mapping unknown. New independent host candidate accepts only fully known input words; not an IRQ, native MMIO or wiring implementation. See pinned upstream docs/hardware/power/gpio-role-input-contract.md and gpio-role-input-model.md.

## Topology evidence
Manufacturer engineering article dated 2025-12-12 confirms wired FPC internal communication, not BLE between temples. openCFW research reports one Apollo510B per temple and EM9305/GX8002/PSoC 4000T/STM32G0. These part identities are external research leads, not measurements from our physical device. FCC ID 2BFKR-G2 internal photo exhibit is a further reference; pin-level confirmation remains open. See topology.json. Never model two temples as one larger shared RAM; FPC protocol and timing remain unknown.
