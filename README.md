#  Common device configuration for Xiaomi 8850 family

## Product integration

Select the SM8850 platform configuration from the product. Each board
provides its kernel, matching modules, service implementations and panel
rules. Set `xiaomi_ueventd.board_config` before inheriting the common product to
extend `sm8850_ueventd_base`. Select `init.xiaomi.legacy-qos.rc` only when
the kernel implements the corresponding sysfs controls.

Products whose framework already submits the PID to Perf2 can enable
`xiaomi_power.framework_launch_hint`. Other products keep the generic
Power HAL behaviour. Keep product-specific extraction callbacks in the
board extraction entry point.
