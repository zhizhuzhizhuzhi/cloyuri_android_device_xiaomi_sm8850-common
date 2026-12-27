# SPDX-License-Identifier: Apache-2.0

# Keep product filtering local to this generated vendor list.
include vendor/xiaomi/sm8850-common/sm8850-common-vendor.mk
include device/xiaomi/common/radio.mk

# Only the AIDL display HAL is installed. No legacy display or QSAP executables.
PRODUCT_COPY_FILES := $(filter-out \
    %/vendor.xiaomi.hw.touchfeature-service.rc \
    %/vendor.qsap.mpamsvc.rc \
    %/vendor.qsap.qapeservice.rc \
    %/vendor.xiaomi.hardware.displayfeature_aidl-service.rc,$(PRODUCT_COPY_FILES))
PRODUCT_COPY_FILES += \
    device/xiaomi/sm8850-common/rootdir/etc/vendor.xiaomi.hardware.displayfeature_aidl-service.rc:$(TARGET_COPY_OUT_VENDOR)/etc/init/vendor.xiaomi.hardware.displayfeature_aidl-service.rc

# Install the filtered ODM init file from rootdir.
PRODUCT_PACKAGES += vendor.xiaomi.hw.touchfeature-service.rc

# Panels with a separate CIT implementation supply its package and firmware.
xiaomi_cit_panel := $(call soong_config_get,xiaomi_cit,panel)
ifneq ($(xiaomi_cit_panel),)
include vendor/xiaomi/sm8850-common/$(xiaomi_cit_panel)-cit/product.mk
endif

XIAOMI_GPU_ZAP_FIRMWARE ?= vendor/xiaomi/sm8850-common/proprietary/odm/firmware/gen80200_zap.mbn
PRODUCT_COPY_FILES += $(XIAOMI_GPU_ZAP_FIRMWARE):$(TARGET_COPY_OUT_ODM)/firmware/gen80200_zap.mbn
