#!/usr/bin/env python3

import pytest

from kube_hunter.conf import Config, set_config
from kube_hunter.core.events.handler import EventQueue
from kube_hunter.core.types import Hunter, ActiveHunter, Discovery
from kube_hunter.core.events.types import Event


class TestEvent(Event):
    pass


class TestCoreHunter(Discovery):
    """Test Core Hunter
    This is a core discovery hunter for testing"""

    def __init__(self, event):
        self.event = event

    def execute(self):
        pass


class TestRegularHunter(Hunter):
    """Test Regular Hunter
    This is a regular hunter for testing"""

    def __init__(self, event):
        self.event = event

    def execute(self):
        pass


class TestActiveHunter(ActiveHunter):
    """Test Active Hunter
    This is an active hunter for testing"""

    def __init__(self, event):
        self.event = event

    def execute(self):
        pass


class TestNonHunterClass:
    """Test Non-Hunter Class
    This is not a hunter but might get registered as a subscriber"""

    def __init__(self, event):
        self.event = event

    def execute(self):
        pass


class TestCustomHunting:
    """Test class for custom hunting functionality"""

    def setup_method(self):
        """Set up a clean event queue for each test"""
        self.handler = EventQueue(1)

    def teardown_method(self):
        """Clean up after each test"""
        self.handler.free()

    def test_all_hunters_registered_when_no_custom_config(self):
        """Test that all hunters are registered when custom config is None"""
        set_config(Config(active=True, custom=None))

        # Register hunters
        self.handler.subscribe(TestEvent)(TestCoreHunter)
        self.handler.subscribe(TestEvent)(TestRegularHunter)
        self.handler.subscribe(TestEvent)(TestActiveHunter)

        # All hunters should be registered
        assert TestCoreHunter in self.handler.all_hunters
        assert TestRegularHunter in self.handler.passive_hunters
        assert TestActiveHunter in self.handler.active_hunters

    def test_only_core_hunters_when_empty_custom_list(self):
        """Test that only core hunters are registered when custom list is empty"""
        set_config(Config(active=True, custom=[]))

        # Register hunters
        self.handler.subscribe(TestEvent)(TestCoreHunter)
        self.handler.subscribe(TestEvent)(TestRegularHunter)
        self.handler.subscribe(TestEvent)(TestActiveHunter)

        # Only core hunter should be registered
        assert TestCoreHunter in self.handler.all_hunters
        assert TestRegularHunter not in self.handler.passive_hunters
        assert TestActiveHunter not in self.handler.active_hunters

    def test_custom_hunters_plus_core_hunters_registered(self):
        """Test that custom hunters plus core hunters are registered"""
        set_config(Config(active=True, custom=["TestRegularHunter"]))

        # Register hunters
        self.handler.subscribe(TestEvent)(TestCoreHunter)
        self.handler.subscribe(TestEvent)(TestRegularHunter)
        self.handler.subscribe(TestEvent)(TestActiveHunter)

        # Core hunter and specified custom hunter should be registered
        assert TestCoreHunter in self.handler.all_hunters
        assert TestRegularHunter in self.handler.passive_hunters
        assert TestActiveHunter not in self.handler.active_hunters

    def test_custom_hunters_by_display_name(self):
        """Test that custom hunters can be specified by display name"""
        set_config(Config(active=True, custom=["Test Regular Hunter"]))

        # Register hunters
        self.handler.subscribe(TestEvent)(TestCoreHunter)
        self.handler.subscribe(TestEvent)(TestRegularHunter)
        self.handler.subscribe(TestEvent)(TestActiveHunter)

        # Core hunter and specified custom hunter should be registered
        assert TestCoreHunter in self.handler.all_hunters
        assert TestRegularHunter in self.handler.passive_hunters
        assert TestActiveHunter not in self.handler.active_hunters

    def test_multiple_custom_hunters(self):
        """Test that multiple custom hunters can be specified"""
        set_config(Config(active=True, custom=["TestRegularHunter", "TestActiveHunter"]))

        # Register hunters
        self.handler.subscribe(TestEvent)(TestCoreHunter)
        self.handler.subscribe(TestEvent)(TestRegularHunter)
        self.handler.subscribe(TestEvent)(TestActiveHunter)

        # Core hunter and both specified custom hunters should be registered
        assert TestCoreHunter in self.handler.all_hunters
        assert TestRegularHunter in self.handler.passive_hunters
        assert TestActiveHunter in self.handler.active_hunters

    def test_nonexistent_custom_hunter_ignored(self):
        """Test that nonexistent custom hunters are ignored"""
        set_config(Config(active=True, custom=["NonExistentHunter", "TestRegularHunter"]))

        # Register hunters
        self.handler.subscribe(TestEvent)(TestCoreHunter)
        self.handler.subscribe(TestEvent)(TestRegularHunter)
        self.handler.subscribe(TestEvent)(TestActiveHunter)

        # Core hunter and valid custom hunter should be registered
        assert TestCoreHunter in self.handler.all_hunters
        assert TestRegularHunter in self.handler.passive_hunters
        assert TestActiveHunter not in self.handler.active_hunters

    def test_non_hunter_classes_handled_correctly(self):
        """Test that non-hunter classes (like Collector) are handled correctly"""
        set_config(Config(active=True, custom=["TestRegularHunter"]))

        # Register hunters and non-hunters
        self.handler.subscribe(TestEvent)(TestCoreHunter)
        self.handler.subscribe(TestEvent)(TestRegularHunter)
        self.handler.subscribe(TestEvent)(TestNonHunterClass)

        # Core and custom hunters should be registered
        # Non-hunter classes should be filtered based on their class name
        assert TestCoreHunter in self.handler.all_hunters
        assert TestRegularHunter in self.handler.passive_hunters
        # TestNonHunterClass should not be registered since it's not in custom list and not a core hunter
