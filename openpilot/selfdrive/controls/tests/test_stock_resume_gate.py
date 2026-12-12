from openpilot.selfdrive.controls.controlsd import (
  STOCK_RESUME_DEBOUNCE_FRAMES,
  STOCK_RESUME_MIN_D_REL,
  STOCK_RESUME_MIN_V_LEAD,
  StockResumeGate,
)


def test_blocks_close_or_slow_creep():
  gate = StockResumeGate()
  # Lead creeps forward slowly at close range
  for _ in range(STOCK_RESUME_DEBOUNCE_FRAMES * 2):
    assert not gate.update(True, True, True, d_rel=5.0, v_lead=1.0)
  # Lead is fast enough, but still too close
  for _ in range(STOCK_RESUME_DEBOUNCE_FRAMES * 2):
    assert not gate.update(True, True, True, d_rel=STOCK_RESUME_MIN_D_REL - 0.1, v_lead=STOCK_RESUME_MIN_V_LEAD + 1.0)
  # Lead is far enough, but stopped / barely creeping
  for _ in range(STOCK_RESUME_DEBOUNCE_FRAMES * 2):
    assert not gate.update(True, True, True, d_rel=STOCK_RESUME_MIN_D_REL + 2.0, v_lead=STOCK_RESUME_MIN_V_LEAD - 0.1)


def test_resumes_after_debounce_when_lead_pulls_away():
  gate = StockResumeGate()
  for _ in range(STOCK_RESUME_DEBOUNCE_FRAMES - 1):
    assert not gate.update(True, True, True, d_rel=STOCK_RESUME_MIN_D_REL, v_lead=STOCK_RESUME_MIN_V_LEAD)
  assert gate.update(True, True, True, d_rel=STOCK_RESUME_MIN_D_REL, v_lead=STOCK_RESUME_MIN_V_LEAD)


def test_resets_if_lead_stops_mid_debounce():
  gate = StockResumeGate()
  for _ in range(STOCK_RESUME_DEBOUNCE_FRAMES - 1):
    assert not gate.update(True, True, True, d_rel=10.0, v_lead=3.0)
  # Lead slows down again before debounce completes
  assert not gate.update(True, True, True, d_rel=10.0, v_lead=0.5)
  # Must satisfy full debounce window again
  for _ in range(STOCK_RESUME_DEBOUNCE_FRAMES - 1):
    assert not gate.update(True, True, True, d_rel=10.0, v_lead=3.0)
  assert gate.update(True, True, True, d_rel=10.0, v_lead=3.0)


def test_resumes_after_debounce_when_no_lead():
  gate = StockResumeGate()
  for _ in range(STOCK_RESUME_DEBOUNCE_FRAMES - 1):
    assert not gate.update(True, True, False, d_rel=0.0, v_lead=0.0)
  assert gate.update(True, True, False, d_rel=0.0, v_lead=0.0)
