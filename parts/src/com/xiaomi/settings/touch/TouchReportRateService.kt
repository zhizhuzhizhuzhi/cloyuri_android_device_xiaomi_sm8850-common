/*
 * SPDX-FileCopyrightText: The LineageOS Project
 * SPDX-License-Identifier: Apache-2.0
 */

package com.xiaomi.settings.touch

import android.content.Context
import android.content.Intent
import android.os.UserHandle
import org.cloyuri.hardware.TouchPollingBackend
import org.cloyuri.hardware.TouchPollingRestoreService

internal object TouchReportRate : TouchPollingBackend("touch_high_sampling_rate") {
    private const val TOUCH_ID = 0
    private const val MODE_GAME_MODE = 0
    private const val MODE_ACTIVE_MODE = 202

    // Mode 202 is queued asynchronously. Its integer getter reports command status,
    // not the selected policy. As in XiaomiParts, show the current user's saved choice.
    override fun readHigh(): Boolean? {
        TouchFeatureWrapper.requireAvailable()
        return null
    }

    override fun writeHigh(enabled: Boolean) {
        if (enabled) {
            TouchFeatureWrapper.setModeValue(TOUCH_ID, MODE_GAME_MODE, 1)
            TouchFeatureWrapper.setModeValue(TOUCH_ID, MODE_ACTIVE_MODE, 1)
        } else {
            TouchFeatureWrapper.setModeValue(TOUCH_ID, MODE_ACTIVE_MODE, 0)
            TouchFeatureWrapper.setModeValue(TOUCH_ID, MODE_GAME_MODE, 0)
        }
    }
}

class TouchReportRateService : TouchPollingRestoreService() {
    override fun backend(): TouchPollingBackend = TouchReportRate

    companion object {
        fun startService(context: Context) {
            context.startServiceAsUser(
                Intent(context, TouchReportRateService::class.java),
                UserHandle.SYSTEM,
            )
        }
    }
}
