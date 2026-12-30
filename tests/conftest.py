import sys

import pytest

if sys.platform == "win32":
    import pytest_socket

    pytest_socket.disable_socket = lambda *a, **k: None
    pytest_socket.socket_allow_hosts = lambda *a, **k: None

pytest_plugins = ["pytest_homeassistant_custom_component"]


@pytest.fixture(autouse=True)
def auto_enable(enable_custom_integrations):
    yield


@pytest.fixture(scope="session", autouse=True)
def mock_bluetooth_adapters():
    """Bluetooth is not used here, and the original does not match every habluetooth version."""
    yield
