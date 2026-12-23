from types import SimpleNamespace

from tests.conftest import load_plugin_module


def make_plugin(module, cfg, played):
	plugin = SimpleNamespace(
		cfg=cfg,
		tasbih_count=0,
		tasbih_sound="/resources/tasbih.wav",
		_play_sound=lambda path: played.append(path),
	)
	return plugin


def collect_messages(monkeypatch):
	messages = []
	monkeypatch.setattr(__import__("ui"), "message", lambda msg: messages.append(msg), raising=False)
	return messages


def test_counting_speaks_each_number_up_to_the_target(monkeypatch):
	module = load_plugin_module(monkeypatch)
	messages = collect_messages(monkeypatch)
	played = []
	plugin = make_plugin(module, {"counter_target": 33, "counter_sound": True}, played)

	for _ in range(3):
		module.GlobalPlugin.script_count_tasbih(plugin, None)

	assert messages == ["1", "2", "3"]
	assert plugin.tasbih_count == 3
	assert played == []


def test_reaching_the_target_plays_the_sound_announces_and_resets(monkeypatch):
	module = load_plugin_module(monkeypatch)
	messages = collect_messages(monkeypatch)
	played = []
	plugin = make_plugin(module, {"counter_target": 3, "counter_sound": True}, played)

	for _ in range(3):
		module.GlobalPlugin.script_count_tasbih(plugin, None)

	assert played == ["/resources/tasbih.wav"]
	assert plugin.tasbih_count == 0
	assert "3" in messages[-1]
	assert "target" in messages[-1]
	assert messages[:2] == ["1", "2"]


def test_the_sound_can_be_switched_off(monkeypatch):
	module = load_plugin_module(monkeypatch)
	messages = collect_messages(monkeypatch)
	played = []
	plugin = make_plugin(module, {"counter_target": 2, "counter_sound": False}, played)

	for _ in range(2):
		module.GlobalPlugin.script_count_tasbih(plugin, None)

	assert played == []
	assert plugin.tasbih_count == 0
	assert "2" in messages[-1]


def test_the_counter_starts_again_after_the_target(monkeypatch):
	module = load_plugin_module(monkeypatch)
	messages = collect_messages(monkeypatch)
	played = []
	plugin = make_plugin(module, {"counter_target": 2, "counter_sound": True}, played)

	for _ in range(4):
		module.GlobalPlugin.script_count_tasbih(plugin, None)

	assert messages == ["1", messages[1], "1", messages[3]]
	assert plugin.tasbih_count == 0
	assert len(played) == 2
