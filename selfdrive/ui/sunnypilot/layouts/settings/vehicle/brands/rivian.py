"""
Copyright (c) 2021-, Haibin Wen, sunnypilot, and a number of other contributors.

This file is part of sunnypilot and is licensed under the MIT License.
See the LICENSE.md file in the root directory for more details.
"""
from openpilot.selfdrive.ui.sunnypilot.layouts.settings.vehicle.brands.base import BrandSettings
from openpilot.selfdrive.ui.ui_state import ui_state
from openpilot.system.ui.lib.multilang import tr
from openpilot.system.ui.sunnypilot.widgets.list_view import option_item_sp, LineSeparatorSP


class RivianSettings(BrandSettings):
  def __init__(self):
    super().__init__()

    self.follow_gap = option_item_sp(
      title=lambda: tr("Follow Gap"),
      param="FollowGap",
      description=lambda: tr("Time gap between you and the car ahead. Lower values follow closer. "
                              "Adjustable with the right scroll wheel while driving."),
      min_value=80, max_value=300, value_change_step=5,
      label_callback=lambda x: f"{x / 100:.2f}s",
    )

    self.braking_decel_limit = option_item_sp(
      title=lambda: tr("Deceleration Limit"),
      param="BrakingDecelLimit",
      description=lambda: tr("How hard the car is willing to brake when approaching stopped traffic. "
                              "Higher values brake later and firmer."),
      min_value=120, max_value=250, value_change_step=10,
      label_callback=lambda x: f"-{x / 100:.1f} m/s\u00b2",
    )

    self.braking_smoothness = option_item_sp(
      title=lambda: tr("Braking Smoothness"),
      param="BrakingSmoothness",
      description=lambda: tr("How gradually the car transitions into braking. "
                              "Lower values allow quicker, more natural braking responses."),
      min_value=50, max_value=200, value_change_step=10,
      label_callback=lambda x: f"{x}",
    )

    self.curve_responsiveness = option_item_sp(
      title=lambda: tr("Curve Responsiveness"),
      param="CurveResponsiveness",
      description=lambda: tr("How aggressively the car stays centered in lane through curves at highway speeds. "
                              "Higher values give tighter lane keeping."),
      min_value=80, max_value=200, value_change_step=10,
      label_callback=lambda x: f"{x}%",
    )

    self.items = [
      self.follow_gap,
      LineSeparatorSP(40),
      self.braking_decel_limit,
      self.braking_smoothness,
      LineSeparatorSP(40),
      self.curve_responsiveness,
    ]

  def update_settings(self):
    has_long = ui_state.has_longitudinal_control
    torque_allowed = True

    if ui_state.CP is not None:
      from cereal import car
      if ui_state.CP.steerControlType == car.CarParams.SteerControlType.angle:
        torque_allowed = False

    # Follow gap and braking params require longitudinal control
    self.follow_gap.action_item.set_enabled(has_long)
    self.braking_decel_limit.action_item.set_enabled(has_long)
    self.braking_smoothness.action_item.set_enabled(has_long)

    # Curve responsiveness requires torque lateral control
    self.curve_responsiveness.action_item.set_enabled(torque_allowed)
