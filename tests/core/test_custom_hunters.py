import time

from kube_hunter.conf import Config, set_config
from kube_hunter.core.types import Hunter, Discovery
from kube_hunter.core.events.types import Event, Service
from kube_hunter.core.events.handler import EventQueue

counter = 0


class TestEvent(Service, Event):
    def __init__(self):
        Service.__init__(self, "Test Service")


def test_all_hunters_run_without_custom_flag():
    global counter
    counter = 0
    set_config(Config())

    handler = EventQueue(10)

    @handler.subscribe(TestEvent)
    class TestHunter1(Hunter):
        def __init__(self, event):
            global counter
            counter += 1

    @handler.subscribe(TestEvent)
    class TestHunter2(Hunter):
        def __init__(self, event):
            global counter
            counter += 1

    handler.publish_event(TestEvent())
    time.sleep(0.02)

    assert counter == 2
    handler.free()


def test_only_specified_hunters_run_with_custom_flag():
    global counter
    counter = 0
    set_config(Config(custom_hunters=["TestHunter1"]))

    handler = EventQueue(10)

    @handler.subscribe(TestEvent)
    class TestHunter1(Hunter):
        def __init__(self, event):
            global counter
            counter += 1

    @handler.subscribe(TestEvent)
    class TestHunter2(Hunter):
        def __init__(self, event):
            global counter
            counter += 1

    handler.publish_event(TestEvent())
    time.sleep(0.02)

    assert counter == 1
    handler.free()


def test_discovery_hunters_always_run():
    global counter
    counter = 0
    set_config(Config(custom_hunters=["TestHunter1"]))

    handler = EventQueue(10)

    @handler.subscribe(TestEvent)
    class TestDiscovery(Discovery):
        def __init__(self, event):
            global counter
            counter += 1

    @handler.subscribe(TestEvent)
    class TestHunter1(Hunter):
        def __init__(self, event):
            global counter
            counter += 1

    @handler.subscribe(TestEvent)
    class TestHunter2(Hunter):
        def __init__(self, event):
            global counter
            counter += 1

    handler.publish_event(TestEvent())
    time.sleep(0.02)

    assert counter == 2
    handler.free()


def test_empty_custom_hunters_list_runs_only_discovery():
    global counter
    counter = 0
    set_config(Config(custom_hunters=[]))

    handler = EventQueue(10)

    @handler.subscribe(TestEvent)
    class TestDiscovery(Discovery):
        def __init__(self, event):
            global counter
            counter += 1

    @handler.subscribe(TestEvent)
    class TestHunter1(Hunter):
        def __init__(self, event):
            global counter
            counter += 1

    handler.publish_event(TestEvent())
    time.sleep(0.02)

    assert counter == 1
    handler.free()
