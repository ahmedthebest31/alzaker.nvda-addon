import sys
from types import SimpleNamespace

from tests.conftest import load_plugin_module


class FakeControl:
	def __init__(self, value):
		self._value = value

	def GetValue(self):
		return self._value

	def GetSelection(self):
		return self._value


def settings_module(monkeypatch):
	load_plugin_module(monkeypatch)
	return sys.modules["alzaker.globalPlugins.alzaker.settings"]


def test_on_save_writes_the_controls_into_the_config_and_restarts_the_worker(monkeypatch):
	module = settings_module(monkeypatch)

	saved = []
	monkeypatch.setattr(module.config.conf, "save", lambda: saved.append(True), raising=False)

	restarts = []
	cfg = {"enabled": False, "type": 0, "interval": 1, "volume": 50}
	plugin = SimpleNamespace(cfg=cfg, restart_thread=lambda: restarts.append(True))
	panel = SimpleNamespace(
		main_plugin=plugin,
		chk_enable=FakeControl(True),
		choice_type=FakeControl(2),
		spin_interval=FakeControl(30),
		slider_volume=FakeControl(80),
	)

	module.AlzakerSettingsPanel.onSave(panel)

	assert cfg == {"enabled": True, "type": 2, "interval": 30, "volume": 80}
	assert restarts == [True]
	assert saved == [True]


def test_on_save_without_a_plugin_leaves_the_config_alone(monkeypatch):
	module = settings_module(monkeypatch)

	saved = []
	monkeypatch.setattr(module.config.conf, "save", lambda: saved.append(True), raising=False)

	cfg = {"enabled": True, "type": 1, "interval": 5, "volume": 20}
	panel = SimpleNamespace(
		main_plugin=None,
		chk_enable=FakeControl(False),
		choice_type=FakeControl(0),
		spin_interval=FakeControl(60),
		slider_volume=FakeControl(10),
	)

	module.AlzakerSettingsPanel.onSave(panel)

	assert cfg == {"enabled": True, "type": 1, "interval": 5, "volume": 20}
	assert saved == []
