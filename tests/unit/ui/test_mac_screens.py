import pytest
from slr_engine.ui.mac.screens import SCREENS, get_screen


def test_registry_covers_fourteen_official_screens():
    assert {s.code for s in SCREENS.values()} == {f'{n:02}' for n in range(14)}
    assert len({s.title for s in SCREENS.values()}) == 14
    assert {s.pattern for s in SCREENS.values()} <= {'teal','lavender','sand'}
    assert get_screen(None).code=='00'
    assert get_screen('Protocol').code=='02'
    with pytest.raises(ValueError):get_screen('unknown')
