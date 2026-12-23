from __future__ import annotations

import webbrowser as web
from typing import Any

import addonHandler
import config
import ui
import wx
from gui import guiHelper
from gui.settingsDialogs import SettingsPanel

addonHandler.initTranslation()


class AlzakerSettingsPanel(SettingsPanel):
	title = _("Alzaker")
	main_plugin: Any = None

	def makeSettings(self, settingsSizer: wx.Sizer) -> None:
		if self.main_plugin is None:
			raise ValueError(_("The Alzaker settings panel is not connected to the add-on"))

		cfg = self.main_plugin.cfg
		sHelper = guiHelper.BoxSizerHelper(self, sizer=settingsSizer)

		# Enable and disable the reminders.
		self.chk_enable = sHelper.addItem(wx.CheckBox(self, label=_("Enable automatic Alzaker reminders")))
		self.chk_enable.SetValue(cfg["enabled"])

		# How the reminder is delivered.
		sHelper.addItem(wx.StaticText(self, label=_("Reminder type:"), name="type_lbl"))
		self.choice_type = sHelper.addItem(wx.Choice(self, name="type_lbl"))
		self.choice_type.Set([_("Spoken (TTS)"), _("Audio files"), _("Windows notification")])
		self.choice_type.SetSelection(cfg["type"])

		# Minutes between reminders. The minimum is 1: zero would loop without pause.
		sHelper.addItem(wx.StaticText(self, label=_("Minutes between reminders:"), name="interval_lbl"))
		self.spin_interval = sHelper.addItem(wx.SpinCtrl(self, name="interval_lbl", min=1, max=500))
		self.spin_interval.SetValue(cfg["interval"] if cfg["interval"] > 0 else 1)

		# Volume of the audio files.
		sHelper.addItem(wx.StaticText(self, label=_("Audio volume:"), name="vol_lbl"))
		self.slider_volume = sHelper.addItem(
			wx.Slider(self, name="vol_lbl", value=cfg["volume"], minValue=0, maxValue=100, style=wx.SL_HORIZONTAL)
		)

		# Tasbih counter: the number to reach, and whether it makes a sound.
		sHelper.addItem(wx.StaticText(self, label=_("Tasbih target:"), name="target_lbl"))
		self.spin_target = sHelper.addItem(wx.SpinCtrl(self, name="target_lbl", min=1, max=9999))
		self.spin_target.SetValue(cfg["counter_target"] if cfg["counter_target"] > 0 else 33)
		self.chk_counter_sound = sHelper.addItem(
			wx.CheckBox(self, label=_("Play a sound when the tasbih target is reached"))
		)
		self.chk_counter_sound.SetValue(cfg["counter_sound"])

		btn_donate = sHelper.addItem(wx.Button(self, label=_("Donate to the developer")))
		btn_donate.Bind(wx.EVT_BUTTON, self.on_donate)

	def postInit(self) -> None:
		self.chk_enable.SetFocus()

	def onSave(self) -> None:
		if self.main_plugin is None:
			return

		cfg = self.main_plugin.cfg

		cfg["enabled"] = self.chk_enable.GetValue()
		cfg["type"] = self.choice_type.GetSelection()
		cfg["interval"] = self.spin_interval.GetValue()
		cfg["volume"] = self.slider_volume.GetValue()
		cfg["counter_target"] = self.spin_target.GetValue()
		cfg["counter_sound"] = self.chk_counter_sound.GetValue()
		config.conf.save()

		# Apply the new interval and type without restarting NVDA.
		self.main_plugin.restart_thread()

	def on_donate(self, event: wx.Event) -> None:
		ui.message(_("Please wait..."))
		web.open("https://www.paypal.me/ahmedthebest31")
