from pathlib import Path
from unittest.mock import patch
import pytest

from slr_engine.ui.mac import theme, shell


def test_mac_styles_embeds_distributable_fonts():
    css = theme.mac_styles()
    assert "ChiKareGo2 SLR" in css and "FindersKeepers SLR" in css
    assert "data:font/ttf;base64," in css
    assert "https://" not in css
    fonts = Path(theme.__file__).parent / "fonts"
    assert (fonts / "ChiKareGo2SLR.ttf").stat().st_size > 1000
    assert (fonts / "FindersKeepersSLR.ttf").stat().st_size > 1000
    assert "Giles Booth" in (fonts / "FONT-NOTICE.txt").read_text()


def test_mac_copy_is_escaped():
    with patch.object(shell.st, "html") as output:
        shell.render_screen_heading("<script>alert(1)</script>", pattern="teal", help_text="<svg/onload=alert(1)>")
        shell.render_note("<script>alert(1)</script>", tone="warning")
    for call in output.call_args_list:
        value = call.args[0]
        assert "<script>" not in value and "&lt;script&gt;" in value
    with pytest.raises(ValueError):
        shell.render_note("text", tone="invalid")
    with pytest.raises(ValueError):
        shell.render_screen_heading("text", pattern="invalid", help_text="help")


def test_stored_screening_reason_is_rendered_literally():
    from slr_engine.ui import panels
    from unittest.mock import MagicMock
    reason='**Model output** ![external](https://example.invalid/leak.png)'
    fake_st=MagicMock();fake_st.form_submit_button.return_value=False
    with patch.object(panels,'st',fake_st),patch.object(panels,'latest_decision',return_value={'label':'INCLUDE','reason':reason}),patch.object(panels,'decision_history',return_value=[]):
        panels.screening_form(None,'project','protocol','paper','V1')
    fake_st.text.assert_called_once_with('Quyết định gần nhất: INCLUDE — '+reason)
