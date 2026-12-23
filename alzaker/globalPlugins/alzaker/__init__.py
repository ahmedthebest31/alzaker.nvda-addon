from __future__ import annotations

import json
import os
import threading
import wave
from random import choice
from typing import Any, Optional

import addonHandler
import api
import config
import globalPluginHandler
import inputCore
import nvwave
import ui
import wx
from gui.settingsDialogs import NVDASettingsDialog
from scriptHandler import script
from wx.adv import NotificationMessage

from .settings import AlzakerSettingsPanel

addonHandler.initTranslation()

ROLE_SECTION = "alzaker"
confspec = {
	"enabled": "boolean(default=true)",
	"type": "integer(default=0)",
	"interval": "integer(default=1)",
	"volume": "integer(default=50)",
	"counter_target": "integer(default=33)",
	"counter_sound": "boolean(default=true)",
}

if config.conf is not None:
	config.conf.spec[ROLE_SECTION] = confspec


class GlobalPlugin(globalPluginHandler.GlobalPlugin):
	scriptCategory = _("Alzaker")

	def __init__(self, *args: Any, **kwargs: Any):
		super().__init__(*args, **kwargs)

		AlzakerSettingsPanel.main_plugin = self
		if AlzakerSettingsPanel not in NVDASettingsDialog.categoryClasses:
			NVDASettingsDialog.categoryClasses.append(AlzakerSettingsPanel)

		self.last_zkr: Optional[str] = None
		self.tasbih_count = 0
		# Players currently feeding audio. Each one closes itself when its sound
		# has finished, so a long session never keeps a device open per reminder.
		self.players: set[Any] = set()
		self._players_lock = threading.Lock()

		self.resources_path = os.path.join(os.path.abspath(os.path.dirname(__file__)), "resources")
		self.tasbih_sound = os.path.join(self.resources_path, "tasbih.wav")
		self.texts_cache: list[str] = []
		self.audio_cache: list[str] = []
		# Each audio file's own dhikr, from resources/audio_texts.json.
		self.audio_texts: dict[str, str] = {}
		self._load_cache()

		self.worker_thread: Optional[threading.Thread] = None
		self.stop_event = threading.Event()

		self.restart_thread()

	def _load_cache(self) -> None:
		text_file = os.path.join(self.resources_path, "azkar.txt")
		if os.path.exists(text_file):
			try:
				with open(text_file, encoding="utf-8") as file:
					self.texts_cache = [line.strip() for line in file.readlines() if line.strip()]
			except OSError:
				pass

		sounds_path = os.path.join(self.resources_path, "sounds")
		if os.path.exists(sounds_path):
			try:
				self.audio_cache = [
					os.path.join(sounds_path, f) for f in os.listdir(sounds_path) if f.lower().endswith(".wav")
				]
			except OSError:
				pass

		self._load_audio_texts()

	def _load_audio_texts(self) -> None:
		map_file = os.path.join(self.resources_path, "audio_texts.json")
		self.audio_texts = {}
		if not os.path.exists(map_file):
			return
		try:
			with open(map_file, encoding="utf-8") as file:
				loaded = json.load(file)
		except (OSError, ValueError):
			return
		if not isinstance(loaded, dict):
			return
		self.audio_texts = {str(name): str(text).strip() for name, text in loaded.items() if str(text).strip()}

	@property
	def cfg(self) -> dict[str, Any]:
		return config.conf[ROLE_SECTION]

	def restart_thread(self) -> None:
		self.stop_event.set()
		if self.worker_thread and self.worker_thread.is_alive():
			self.worker_thread.join(timeout=1.0)

		if self.cfg["enabled"] and self.cfg["interval"] > 0:
			self.stop_event.clear()
			self.worker_thread = threading.Thread(target=self._reminder_worker, daemon=True)
			self.worker_thread.start()

	def _reminder_worker(self) -> None:
		while not self.stop_event.is_set():
			wait_time = self.cfg["interval"] * 60
			if self.stop_event.wait(wait_time):
				break

			if not self.cfg["enabled"]:
				break

			# The reminder has to reach the GUI from the main thread, not this one.
			wx.CallAfter(self.trigger_reminder)

	def trigger_reminder(self) -> None:
		if not self.texts_cache and self.cfg["type"] != 1:
			return

		rem_type = self.cfg["type"]

		if rem_type == 0:
			self.last_zkr = choice(self.texts_cache)
			ui.message(self.last_zkr)

		elif rem_type == 1:
			if self.audio_cache:
				audio_file = choice(self.audio_cache)
				self._play_independent_audio(audio_file)

		elif rem_type == 2:
			self.last_zkr = choice(self.texts_cache)
			self._notify(self.last_zkr)

	def _notify(self, text: str) -> None:
		# A Windows notification with the normal timeout. If it cannot be shown,
		# say the dhikr instead: this mode must never end in silence.
		try:
			shown = NotificationMessage(_("Alzaker"), text).Show()
		except Exception:
			shown = False
		if not shown:
			ui.message(text)

	def _play_independent_audio(self, filepath: str) -> None:
		# The text that goes with this sound is the only one that may be copied
		# while it plays; a sound with no known text leaves nothing to copy.
		self.last_zkr = self.audio_texts.get(os.path.basename(filepath)) or None
		self._play_sound(filepath)

	def _play_sound(self, filepath: str) -> None:
		try:
			with wave.open(str(filepath), "rb") as wf:
				player = nvwave.WavePlayer(
					channels=wf.getnchannels(), samplesPerSec=wf.getframerate(), bitsPerSample=wf.getsampwidth() * 8
				)
				player.setVolume(all=self.cfg["volume"] / 100)
				data = wf.readframes(wf.getnframes())
		except Exception:
			return

		with self._players_lock:
			self.players.add(player)

		# Feeding on its own thread keeps NVDA responsive while the file plays.
		threading.Thread(target=self._feed_player, args=(player, data), daemon=True).start()

	def _feed_player(self, player: Any, data: bytes) -> None:
		try:
			player.feed(data)
			player.idle()
		except Exception:
			pass
		finally:
			try:
				player.stop()
				player.close()
			except Exception:
				pass
			with self._players_lock:
				self.players.discard(player)

	@script(gesture="kb:NVDA+alt+z")
	def script_force_reminder(self, gesture: inputCore.InputGesture) -> None:
		if self.texts_cache:
			self.last_zkr = choice(self.texts_cache)
			ui.message(self.last_zkr)
		else:
			ui.message(_("The adhkar file is missing or empty"))

	script_force_reminder.__doc__ = _("Speak a random dhikr now")

	@script(gesture="kb:NVDA+alt+c")
	def script_count_tasbih(self, gesture: inputCore.InputGesture) -> None:
		target = self.cfg["counter_target"]
		self.tasbih_count += 1

		if target > 0 and self.tasbih_count >= target:
			if self.cfg["counter_sound"]:
				self._play_sound(self.tasbih_sound)
			ui.message(
				_("{count}. You reached the target, the counter starts again from zero.").format(
					count=self.tasbih_count
				)
			)
			self.tasbih_count = 0
			return

		ui.message(str(self.tasbih_count))

	script_count_tasbih.__doc__ = _("Count a tasbih and speak the number")

	@script(gesture="kb:NVDA+alt+x")
	def script_copy_last(self, gesture: inputCore.InputGesture) -> None:
		if self.last_zkr:
			if api.copyToClip(self.last_zkr):
				ui.message(_("The last dhikr was copied to the clipboard"))
		else:
			ui.message(_("No dhikr has been spoken yet to copy"))

	script_copy_last.__doc__ = _("Copy the last dhikr to the clipboard")

	def terminate(self) -> None:
		self.stop_event.set()

		with self._players_lock:
			players = list(self.players)
			self.players.clear()
		for player in players:
			try:
				player.stop()
				player.close()
			except Exception:
				pass

		try:
			NVDASettingsDialog.categoryClasses.remove(AlzakerSettingsPanel)
		except ValueError:
			pass

		super().terminate()
