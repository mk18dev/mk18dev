from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_signal_workflow_is_scheduled_and_publishes_output_branch():
    signal = (ROOT / ".github/workflows/signal.yml").read_text()
    assert "schedule:" in signal and "workflow_dispatch:" in signal
    assert "signal-output" in signal and "contents: write" in signal
    assert "Kooroush Masoumi" in signal
    assert not (ROOT / ".github/workflows/cards.yml").exists()
    assert not (ROOT / ".github/workflows/snake.yml").exists()
