"""
Copyright (c) 2021-, Haibin Wen, sunnypilot, and a number of other contributors.

This file is part of sunnypilot and is licensed under the MIT License.
See the LICENSE.md file in the root directory for more details.
"""

from openpilot.common.params import Params


class LatControlTorqueExtOverride:
  def __init__(self, CP):
    self.CP = CP
    self.params = Params()
    self.enforce_torque_control_toggle = self.params.get_bool("EnforceTorqueControl")  # only during init
    self.torque_override_enabled = self.params.get_bool("TorqueParamsOverrideEnabled")
    self.frame = -1

    # Curve responsiveness — independent frame counter (runs regardless of enforce_torque_control_toggle)
    self.curve_frame = -1
    self.curve_responsiveness = int(self.params.get("CurveResponsiveness", return_default=True)) / 100.0

  def update_override_torque_params(self, torque_params) -> bool:
    if not self.enforce_torque_control_toggle:
      return False

    self.frame += 1
    if self.frame % 300 == 0:
      self.torque_override_enabled = self.params.get_bool("TorqueParamsOverrideEnabled")

      if not self.torque_override_enabled:
        return False

      torque_params.latAccelFactor = float(self.params.get("TorqueParamsOverrideLatAccelFactor", return_default=True))
      torque_params.friction = float(self.params.get("TorqueParamsOverrideFriction", return_default=True))
      return True

    return False

  def update_curve_responsiveness(self, pid, base_kp_interp):
    """Scale KP at highway speeds based on CurveResponsiveness param.
    Runs independently of enforce_torque_control_toggle."""
    self.curve_frame += 1
    if self.curve_frame % 300 == 0:
      self.curve_responsiveness = int(self.params.get("CurveResponsiveness", return_default=True)) / 100.0

    if self.curve_responsiveness == 1.0:
      return

    # Scale KP values at indices 4-8 (speeds >= 5 m/s) — highway speeds
    # Low-speed entries (indices 0-3, speeds 1-3 m/s) remain unchanged
    scaled_kp = list(base_kp_interp)
    for i in range(4, len(scaled_kp)):
      scaled_kp[i] = base_kp_interp[i] * self.curve_responsiveness
    pid.kp[1] = scaled_kp
