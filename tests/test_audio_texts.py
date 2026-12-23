import json
from types import SimpleNamespace

from tests.conftest import load_plugin_module


def test_audio_texts_are_loaded_once_from_the_json_file(monkeypatch, tmp_path):
	(tmp_path / "audio_texts.json").write_text(
		json.dumps({"1.wav": "سبحان الله", "2.wav": "الحمد لله", "3.wav": "   "}, ensure_ascii=False),
		encoding="utf-8",
	)

	module = load_plugin_module(monkeypatch)
	plugin = SimpleNamespace(resources_path=str(tmp_path), audio_texts={"stale.wav": "old"})

	module.GlobalPlugin._load_audio_texts(plugin)

	assert plugin.audio_texts == {"1.wav": "سبحان الله", "2.wav": "الحمد لله"}


def test_a_missing_or_broken_map_leaves_no_texts(monkeypatch, tmp_path):
	module = load_plugin_module(monkeypatch)

	plugin = SimpleNamespace(resources_path=str(tmp_path), audio_texts={"stale.wav": "old"})
	module.GlobalPlugin._load_audio_texts(plugin)
	assert plugin.audio_texts == {}

	(tmp_path / "audio_texts.json").write_text("not json", encoding="utf-8")
	plugin = SimpleNamespace(resources_path=str(tmp_path), audio_texts={"stale.wav": "old"})
	module.GlobalPlugin._load_audio_texts(plugin)
	assert plugin.audio_texts == {}


def test_a_sound_sets_the_last_dhikr_to_its_own_text(monkeypatch):
	module = load_plugin_module(monkeypatch)
	played = []
	plugin = SimpleNamespace(
		audio_texts={"2.wav": "الحمد لله"},
		last_zkr="سبحان الله",
		_play_sound=lambda path: played.append(path),
	)

	module.GlobalPlugin._play_independent_audio(plugin, "/resources/sounds/2.wav")

	assert plugin.last_zkr == "الحمد لله"
	assert played == ["/resources/sounds/2.wav"]


def test_a_sound_without_a_known_text_leaves_nothing_to_copy(monkeypatch):
	module = load_plugin_module(monkeypatch)
	played = []
	plugin = SimpleNamespace(
		audio_texts={"2.wav": "الحمد لله"},
		last_zkr="سبحان الله",
		_play_sound=lambda path: played.append(path),
	)

	module.GlobalPlugin._play_independent_audio(plugin, "/resources/sounds/9.wav")

	assert plugin.last_zkr is None
	assert played == ["/resources/sounds/9.wav"]
