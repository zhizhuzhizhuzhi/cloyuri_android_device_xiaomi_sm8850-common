#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils python3
#
# SPDX-FileCopyrightText: 2026 The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

import extract_utils.tools
from extract_utils.fixups_blob import (
    blob_fixup,
    blob_fixups_user_type,
)
from extract_utils.fixups_lib import (
    lib_fixup_remove,
    lib_fixups,
    lib_fixups_user_type,
)
from extract_utils.main import (
    ExtractUtils,
    ExtractUtilsModule,
)
from pathlib import Path

namespace_imports = [
    'device/xiaomi/sm8850-common',
    'hardware/qcom-caf/sm8850',
    'hardware/qcom-caf/wlan',
    'hardware/xiaomi',
]

def lib_fixup_vendor_suffix(lib: str, partition: str, *args, **kwargs):
    return f'{lib}_{partition}' if partition == 'vendor' else None


lib_fixups: lib_fixups_user_type = {
    **lib_fixups,
    (
        'vendor.qti.ImsRtpService-V2-ndk',
        'vendor.qti.diaghal-V1-ndk',
        'vendor.qti.qccsyshal_aidl-V1-ndk',
        'vendor.qti.qccvndhal_aidl-V2-ndk',
    ): lib_fixup_vendor_suffix,
    (
        'libcamxcommonutils',
        'libframemaster',
        'libmialgo',
        'vendor.xiaomi.hardware.aon.auth-V1-ndk',
    ): lib_fixup_remove,
}

blob_fixups: blob_fixups_user_type = {
    "odm/etc/init/vendor.qti.camera.provider-service_64.rc": blob_fixup().regex_replace(r"/odm/bin/hw/vendor\.qti\.camera\.provider-service_64", "/vendor/bin/hw/vendor.qti.camera.provider-service_64"),
    'system_ext/etc/init/qspa_system.rc': blob_fixup()
        .regex_replace(r'\$\{ro\.boot\.vendor\.qspa:-default\}', 'default'),
    (
        'odm/lib64/hw/displayfeature.default.so',
        'odm/lib64/libmiXmlParser.so',
        'vendor/bin/hw/audiohalservice.qti',
        'vendor/bin/hw/vendor.qti.hardware.display.composer-service',
        'vendor/lib64/hw/libaudioeffecthal.qti.so',
        'vendor/lib64/libaudiocloudctrl.so',
        'vendor/lib64/libdemura_oem_plugin.so',
        'vendor/lib64/libxlog.so',
        'vendor/lib64/soundfx/libquasar.so',
    ): blob_fixup()
        .replace_needed('libtinyxml2.so', 'libtinyxml2-v36.so'),
    'vendor/lib64/libsdmclient.so': blob_fixup()
        .patchelf_version('0_9')
        .replace_needed('libtinyxml2.so', 'libtinyxml2-v36.so'),
     (
       'odm/lib64/hw/displayfeature.default.so',
       'odm/lib64/libadaptivehdr.so',
       'odm/lib64/libcolortempmode.so',
       'odm/lib64/libdither.so',
       'odm/lib64/libflatmode.so',
       'odm/lib64/libhistprocess.so',
       'odm/lib64/libmiBrightness.so',
       'odm/lib64/libmiSensorCtrl.so',
       'odm/lib64/libpaperMode.so',
       'odm/lib64/librhytheyecare.so',
       'odm/lib64/libsdr2hdr.so',
       'odm/lib64/libsre.so',
       'odm/lib64/libtruetone.so',
       'odm/lib64/libvideomode.so',
       'odm/lib64/libdynamicelvss.so',
     ): blob_fixup()
        .replace_needed('android.hardware.sensors-V2-ndk.so','android.hardware.sensors-V3-ndk.so'),
     (
       'vendor/lib64/libdolbyui.so',
     ): blob_fixup()
        .replace_needed('android.hardware.graphics.common-V6-ndk.so','android.hardware.graphics.common-V7-ndk.so'),
    (
        'vendor/lib64/libqcodec2_core.so',
    ): blob_fixup()
        .replace_needed('android.hardware.graphics.common-V5-ndk.so', 'android.hardware.graphics.common-V7-ndk.so'),
    (
        'vendor/bin/hw/vendor.qti.media.c2@1.0-service',
        'vendor/bin/hw/vendor.qti.media.c2audio@1.0-service',
    ): blob_fixup()
        .replace_needed('android.hardware.media.c2-V1-ndk.so', 'android.hardware.media.c2-V2-ndk.so'),
    (
        'vendor/lib64/libaudioserviceexampleimpl.so',
    ): blob_fixup()
        .add_needed('libaudioutils_shim.so')
        .add_needed('libbluetooth_audio_session_aidl_shim.so'),
    'system_ext/lib64/libwfdmmsrc_system.so': blob_fixup()
        .replace_needed('libaudioclient.so', 'libaudiobase.so'),
    'system_ext/lib64/libwfdservice.so': blob_fixup()
        .add_needed('libaudiobase.so')
        .replace_needed('android.media.audio.common.types-V4-cpp.so', 'android.media.audio.common.types-V5-cpp.so'),
}  # fmt: skip


def write_audio_inputs(ctx):
    # The device namespace chooses the matching implementation. Keep extraction
    # independent of the choice and keep all module names available to Make.
    listing = Path(__file__).with_name('proprietary-files.txt').read_text()
    audio = listing.split('# OS4 audio inputs\n', 1)[1].split('\n\n', 1)[0]
    paths = [line.removesuffix(';EXTRACT_ONLY') for line in audio.splitlines()]
    modules = set()
    for path in paths:
        module_name = Path(path).name.removesuffix('.so')
        if path.startswith(('vendor/bin/', 'vendor/lib64/')):
            modules.add(module_name)
        ctx.bp_out.write(f"""
filegroup {{
    name: "sm8850_audio_{module_name}",
    srcs: ["proprietary/{path}"],
    visibility: ["//device/xiaomi:__subpackages__"],
}}
""")
    ctx.product_mk_out.write('\nPRODUCT_PACKAGES += \\\n    ' + ' \\\n    '.join(sorted(modules)) + '\n')


def write_device_inputs(ctx, packages_ctx):
    write_audio_inputs(ctx)
    # These clients also require the PAL logging library at runtime.
    # Their prebuilt declarations live beside the generated file.
    for name in ('libdev_tiantongrx', 'libdev_tiantongtx'):
        ctx.bp_out.write(f"""
filegroup {{
    name: "sm8850_{name}",
    srcs: ["proprietary/vendor/lib64/{name}.so"],
    visibility: ["//vendor/xiaomi/sm8850-common/audio-clients:__pkg__"],
}}
""")
        ctx.product_mk_out.write(f'\nPRODUCT_PACKAGES += {name}\n')
    # The ROM defines the configurable boot JAR. Avoid a duplicate module.
    ctx.product_mk_out.write('\nPRODUCT_PACKAGES += WfdCommon\nPRODUCT_BOOT_JARS += WfdCommon\n')
    # Keep the reviewed input pinned. The device tree fixes the manifest before
    # signing, including after a clean extraction or --regenerate_makefiles.
    ctx.bp_out.write('''
filegroup {
    name: "sm8850_wfd_service_prebuilt",
    srcs: ["proprietary/system_ext/priv-app/WfdService/WfdService.apk"],
    visibility: ["//device/xiaomi/sm8850-common/wfd:__pkg__"],
}
''')
    ctx.product_mk_out.write('\nPRODUCT_PACKAGES += WfdService\n')


module = ExtractUtilsModule(
    'sm8850-common',
    'xiaomi',
    blob_fixups=blob_fixups,
    lib_fixups=lib_fixups,
    namespace_imports=namespace_imports,
    skip_main_proprietary_file=True,
)
module.add_proprietary_file(
    'proprietary-files.txt',
    post_makefile_generation_fn=write_device_inputs,
)

if __name__ == '__main__':
    utils = ExtractUtils.device(module)
    utils.run()
