from types import SimpleNamespace

from tests.conftest import load_plugin_module


class FakeNotification:
	result = True
	instances = []
	shown_with = []

	def __init__(self, title, message):
		self.title = title
		self.message = message
		FakeNotification.instances.append(self)

	def Show(self, *args):
		FakeNotification.shown_with.append(args)
		return FakeNotification.result


def reset(result=True):
	FakeNotification.result = result
	FakeNotification.instances = []
	FakeNotification.shown_with = []


def collect_messages(monkeypatch):
	messages = []
	monkeypatch.setattr(__import__("ui"), "message", lambda msg: messages.append(msg), raising=False)
	return messages


def test_the_notification_is_shown_with_the_default_timeout(monkeypatch):
	module = load_plugin_module(monkeypatch)
	messages = collect_messages(monkeypatch)
	reset()
	monkeypatch.setattr(module, "NotificationMessage", FakeNotification, raising=False)

	module.GlobalPlugin._notify(SimpleNamespace(), "سبحان الله")

	assert [n.message for n in FakeNotification.instances] == ["سبحان الله"]
	assert [n.title for n in FakeNotification.instances] == ["Alzaker"]
	# No timeout argument: the old Show(50) kept it up for fifty seconds.
	assert FakeNotification.shown_with == [()]
	assert messages == []


def test_a_notification_that_does_not_show_is_spoken(monkeypatch):
	module = load_plugin_module(monkeypatch)
	messages = collect_messages(monkeypatch)
	reset(result=False)
	monkeypatch.setattr(module, "NotificationMessage", FakeNotification, raising=False)

	module.GlobalPlugin._notify(SimpleNamespace(), "سبحان الله")

	assert messages == ["سبحان الله"]


def test_a_notification_that_raises_is_spoken(monkeypatch):
	module = load_plugin_module(monkeypatch)
	messages = collect_messages(monkeypatch)

	def broken(title, message):
		raise RuntimeError("no notifications on this system")

	monkeypatch.setattr(module, "NotificationMessage", broken, raising=False)

	module.GlobalPlugin._notify(SimpleNamespace(), "الحمد لله")

	assert messages == ["الحمد لله"]


def test_the_notification_mode_speaks_when_the_toast_fails(monkeypatch):
	module = load_plugin_module(monkeypatch)
	messages = collect_messages(monkeypatch)
	reset(result=False)
	monkeypatch.setattr(module, "NotificationMessage", FakeNotification, raising=False)

	plugin = SimpleNamespace(
		texts_cache=["سبحان الله"],
		audio_cache=[],
		cfg={"type": 2, "enabled": True, "interval": 1, "volume": 50},
		last_zkr=None,
	)
	plugin._notify = lambda text: module.GlobalPlugin._notify(plugin, text)

	module.GlobalPlugin.trigger_reminder(plugin)

	assert plugin.last_zkr == "سبحان الله"
	assert messages == ["سبحان الله"]


def test_the_notification_mode_stays_quiet_when_the_toast_shows(monkeypatch):
	module = load_plugin_module(monkeypatch)
	messages = collect_messages(monkeypatch)
	reset(result=True)
	monkeypatch.setattr(module, "NotificationMessage", FakeNotification, raising=False)

	plugin = SimpleNamespace(
		texts_cache=["سبحان الله"],
		audio_cache=[],
		cfg={"type": 2, "enabled": True, "interval": 1, "volume": 50},
		last_zkr=None,
	)
	plugin._notify = lambda text: module.GlobalPlugin._notify(plugin, text)

	module.GlobalPlugin.trigger_reminder(plugin)

	assert [n.message for n in FakeNotification.instances] == ["سبحان الله"]
	assert messages == []
