package com.xiaomi.settings.touch

import android.Manifest
import android.content.Context
import android.os.Binder
import android.os.Bundle
import android.util.Log
import com.android.settingslib.drawer.EntriesProvider
import com.android.settingslib.drawer.EntryController
import com.android.settingslib.drawer.ProviderSwitch
import com.xiaomi.settings.R

/** SettingsLib renders and updates the switch. This package only controls the device. */
class TouchSettingsProvider : EntriesProvider() {
    override fun createEntryControllers() = listOf<EntryController>(TouchMode(requireContext()))

    override fun call(method: String, arg: String?, extras: Bundle?): Bundle? {
        requireContext().enforceCallingOrSelfPermission(Manifest.permission.WRITE_SECURE_SETTINGS,
            "Touch mode is managed by Settings")
        val token = Binder.clearCallingIdentity()
        return try {
            super.call(method, arg, extras)
        } finally {
            Binder.restoreCallingIdentity(token)
        }
    }

    private class TouchMode(private val context: Context) : EntryController(), ProviderSwitch {
        override fun getKey() = TouchReportRateService.SETTING_KEY
        override fun getMetaData() = MetaData("com.android.settings.category.ia.display")
            .setTitle(R.string.touch_high_sampling_rate_title)
            .setSummary(R.string.touch_high_sampling_rate_footer)
        override fun isSwitchChecked() = runCatching { TouchReportRateService.readMode() }
            .onFailure { Log.w("TouchSettings", "Unable to read current mode", it) }
            .getOrDefault(false)

        override fun onSwitchCheckedChanged(checked: Boolean) = runCatching {
            TouchReportRateService.changeMode(context, checked)
        }.onFailure { Log.e("TouchSettings", "Unable to update touch mode", it) }.isSuccess

        override fun getSwitchErrorMessage(attemptedChecked: Boolean) =
            context.getString(R.string.touch_update_failed)
    }
}
