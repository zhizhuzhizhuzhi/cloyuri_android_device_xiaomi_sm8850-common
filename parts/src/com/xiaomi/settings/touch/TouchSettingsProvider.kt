// SPDX-License-Identifier: Apache-2.0
package com.xiaomi.settings.touch

import org.cloyuri.hardware.TouchPollingBackend
import org.cloyuri.hardware.TouchPollingProvider

class TouchSettingsProvider : TouchPollingProvider() {
    override fun backend(): TouchPollingBackend = TouchReportRate
}
