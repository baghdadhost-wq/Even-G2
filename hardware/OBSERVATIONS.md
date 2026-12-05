# Exact upstream inventory
Read-only audit of Blackwall f8f632ae0a8e6146dfbbe6279b440ac8c82ccefa via pinned Git blobs:
- stock24 71 declarations, Faceclaw38 70; stock-only boot.
- 13 differing declarations: rtc_model, xip_guard, gpio_role_input, uart0_adapter, iom6, em9305_reset, spi_header, guard_mram_tail, ota_marker, mspi0_config, cpu_normal_sleep, mspi0_tx, imu_identity.
- Both have activationWork at 0x21000000 (64 KiB), excluded from the new reference RAM.
- Do not import PC-dependent responses; the source GPIO contract documents RD0 base 0x40010404, RD4 0x40010414, pin156 bit28, but physical level and temple mapping unknown. New independent host candidate accepts only fully known input words; not an IRQ, native MMIO or wiring implementation. See pinned upstream docs/hardware/power/gpio-role-input-contract.md and gpio-role-input-model.md.

## Topology evidence
Manufacturer engineering article dated 2025-12-12 confirms wired FPC internal communication, not BLE between temples. openCFW research reports one Apollo510B per temple and EM9305/GX8002/PSoC 4000T/STM32G0. These part identities are external research leads, not measurements from our physical device. FCC ID 2BFKR-G2 internal photo exhibit is a further reference; pin-level confirmation remains open. See topology.json. Never model two temples as one larger shared RAM; FPC protocol and timing remain unknown.

## Apollo510B NVM and reset source
Ambiq DS-A510B-1p1p0 June 2026, pp.34,57,60, https://contentportal.ambiq.com/documents/20123/4530417/Apollo510B-SoC-Datasheet.pdf :
- SoC reference NVM 0x00400000..0x007fffff (4 MiB), first 64 KiB reserved for secure loader, application NVM starts at 0x00410000, separate 128 KiB boot ROM at 0x02000000. Secure aliases are not extra RAM.
- Four reset levels SYSRESETn, POR, POI, POA have different scope. POR CPU clock reference 96 MHz; actual G2 clock trace and retention remain unknown. No reset controller implemented; no assumed ROM contents or erased storage values.
- Stock 2.4.0.24 exact image preparation: verified vendor bundle and pinned upstream parser; private transient images only, no boot.
- External component research leads: Apollo510B docs/hardware/components/apollo510b.md Git blob ea8fdcfea0881becae042c160c7836ee60aa770b; EM9305 component doc blob 3dd235c91fd709bb82942283967e1b3332dbfa86, https://github.com/kalanihelekunihi/evenRealities-openCFW . BLEC in-package vs standalone is an inference, not physically resolved. FCC exhibit metadata https://fccid.io/document/8787893 identifies G2; schematics unavailable from that page. Optical teardown https://displaytechcenter.com/2026/03/01/even-realities-g2-optical-analysis/ identifies JBD panel family, exact model/bus not established.

## Independent FCC sample inspection
2026-12-05: visually reviewed all six pages of exhibit 8787893 (FCC ID 2BFKR-G2). Photos 3/6 and 7/8 show two board sets with AP510BFA package marking (clearer in 6/8), corroborating Apollo510B. Photo 2 labels left/right BLE antenna locations. Photo 11 cell label matches NTEK report N25071003936E p.6 (3.87 V, 96 mAh, 0.372 Wh). Radio report describes sample, not the user's revision. See `hardware/fcc_evidence.json` for source URLs, exact observations and limitations. No assumed number of battery cells, measured timing, FPC wire mapping, clock, or silicon stepping. Model and resource bounds unchanged. H05 remains open.
