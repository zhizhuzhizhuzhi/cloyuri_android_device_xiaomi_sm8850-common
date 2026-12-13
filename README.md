#  Common device configuration for Xiaomi 8850 family

Currently supported devices
- Xiaomi 17 (Pudding)
- Xiaomi 17 Pro Max (Popsicle)
- Redmi K90 Pro Max / Poco F8 Ultra (Myron)
- Redmi K100 Pro (Athens)
- Redmi K100 Pro Max (Songyuan)

## Cloyuri integration

Select the SM8850 platform configuration from the product. The product
supplies the kernel and matching modules. The common tree does not select
a default kernel image. For pudding the three device-specific ELF inputs
listed in `pudding-blob-rules.json` must already match their recorded SHA-256
values. Extraction rejects other versions without rewriting executable code.
See `device/xiaomi/pudding/BUILDING.md` for the full input verification step.
