package com.xiaomi.settings.touch

import android.os.IBinder
import android.os.ServiceManager
import vendor.xiaomi.hw.touchfeature.ITouchFeature

object TouchFeatureWrapper {
    @Volatile private var touchFeature: ITouchFeature? = null
    private val deathRecipient = IBinder.DeathRecipient { touchFeature = null }

    @Synchronized
    private fun getTouchFeature(): ITouchFeature {
        touchFeature?.let { return it }
        val name = "${ITouchFeature.DESCRIPTOR}/default"
        val binder = ServiceManager.checkService(name)
            ?: error("Touch HAL is not registered")
        val service = checkNotNull(ITouchFeature.Stub.asInterface(binder))
        binder.linkToDeath(deathRecipient, 0)
        touchFeature = service
        return service
    }

    fun requireAvailable() {
        getTouchFeature()
    }

    fun setModeValue(type: Int, mode: Int, value: Int) {
        val result = getTouchFeature().setModeValue(type, mode, value)
        check(result == 0) { "Touch HAL mode $mode failed: $result" }
    }
}
