#define LOG_TAG "PuddingSensorCwb"

#include <aidl/vendor/qti/hardware/display/config/BpDisplayConfig.h>
#include <android-base/properties.h>
#include <dlfcn.h>
#include <log/log.h>

namespace aidl::vendor::qti::hardware::display::config {

ndk::ScopedAStatus BpDisplayConfig::setCWBOutputBuffer(
        const std::shared_ptr<IDisplayConfigCallback>& callback, int32_t displayId,
        const Rect& rect, bool postProcessed,
        const ::aidl::android::hardware::common::NativeHandle& buffer) {
    using SubmitBuffer = ndk::ScopedAStatus (*)(
            BpDisplayConfig*, const std::shared_ptr<IDisplayConfigCallback>&, int32_t,
            const Rect&, bool, const ::aidl::android::hardware::common::NativeHandle&);
    static const auto submitBuffer = reinterpret_cast<SubmitBuffer>(dlsym(
            RTLD_NEXT,
            "_ZN4aidl6vendor3qti8hardware7display6config15BpDisplayConfig18setCWBOutputBufferERKNSt3__110shared_ptrINS4_22IDisplayConfigCallbackEEEiRKNS4_4RectEbRKNS_7android8hardware6common12NativeHandleE"));
    if (submitBuffer == nullptr) {
        ALOGE("Original DisplayConfig CWB method is unavailable");
        return ndk::ScopedAStatus::fromExceptionCodeWithMessage(
                EX_ILLEGAL_STATE, "Original DisplayConfig CWB method is unavailable");
    }

    auto status = submitBuffer(this, callback, displayId, rect, postProcessed, buffer);
    static const bool needsRefresh =
            ::android::base::GetProperty("ro.product.vendor.device", "") == "pudding";
    if (status.isOk() && needsRefresh) {
        // Request a frame after the stock service has queued its capture buffer.
        // Static content must still complete CWB and update screen-light compensation.
        auto refreshStatus = BpDisplayConfig::refreshScreen();
        if (!refreshStatus.isOk()) {
            ALOGW("CWB refresh request failed: %s", refreshStatus.getDescription().c_str());
        }
    }
    return status;
}

} // namespace aidl::vendor::qti::hardware::display::config
