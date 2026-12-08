"""All dimensions for the locked-ON tangent, in millimetres / degrees.

Coordinate frames
-----------------
* Carrier frame: origin at the centre of the tangent's back face (where the
  bosses start), +Z away from the wall, +Y up, untilted (rocker neutral).
* Wall frame: same origin, but the rocker is rotated into the ON position
  about the pivot axis. The front cap is built in this frame, so its face is
  parallel to the wall.

Values marked "TO VERIFY" were scaled from ruler photos in pics/ (±1 mm) and
should be confirmed with calipers or the fit coupon.
"""

from dataclasses import dataclass, replace
from math import ceil, radians, tan


@dataclass(frozen=True)
class TangentParams:
    # --- Original tangent body (fits inside the frame opening) ---
    width: float = 43.0  # TO VERIFY: frame opening is ~44.5
    height: float = 43.0  # TO VERIFY
    orig_face_thickness: float = 2.0  # TO VERIFY: original face plate, sets neutral front

    # --- Front cap (wall-parallel, covers the whole frame) ---
    cap_thickness: float = 3.0  # front skin + plate cavity + back floor
    cap_gap: float = 0.8  # air gap between cap back and frame rim
    rim_offset: float = 0.0  # TO VERIFY: rim front minus original tangent front (neutral)
    cap_edge_radius: float = 1.0

    # --- Shroud (perimeter wall from the cap back towards the wall, hides the frame) ---
    frame_size: float = 50.0  # TO VERIFY: outside of the square switch frame
    frame_depth: float = 11.0  # TO VERIFY: frame rim front to wall surface (+2 mm after fit test, shroud was short)
    shroud_wall: float = 1.6
    shroud_clearance: float = 0.5  # per side, shroud inside to frame outside
    wall_gap: float = 1.0  # shroud edge stops short of the wall (uneven paint)

    # --- Snap bosses (4x split tubes into the carrier holes) ---
    boss_pitch_x: float = 10.5  # TO VERIFY
    boss_pitch_y: float = 12.5  # TO VERIFY
    boss_od: float = 4.4  # TO VERIFY
    boss_id: float = 2.0
    boss_slot_w: float = 0.8
    boss_height: float = 5.7  # hole depth 6 mm (toothpick) minus 0.3 mm
    boss_lip: float = 0.2  # radial snap bead at the tip
    boss_lip_h: float = 1.0
    fit_clearance: float = 0.0  # added to the boss OD; negative = tighter

    # --- End stops (2x ribs on the vertical centreline; they only press on the base) ---
    stop_pitch: float = 29.0  # TO VERIFY
    stop_d: float = 3.5  # TO VERIFY: rib thickness (Y), the original pin diameter
    stop_w: float = 10.0  # rib width along the pivot axis (X); wide = strong, same tip height everywhere
    stop_len: float = 5.0  # same as boss_height, like the original
    on_tilt_deg: float = 11.05  # TO VERIFY: rocker tilt neutral -> ON; 12° made the OFF stop 0.5 mm too long
    on_side: str = "bottom"  # edge pressed in when the light is ON
    pivot_depth: float = 8.0  # TO VERIFY: pivot axis distance behind the back face

    # --- BILRESA magnet plate, sealed inside the cap (stadium, vertical) ---
    # Printed face-down: a few solid layers form the front skin, the print is
    # paused when the cavity is open, the plate is dropped in, and the next
    # layers bridge over it.
    plate_l: float = 48.0
    plate_w: float = 19.0
    plate_t: float = 1.0
    pocket_clearance: float = 0.4  # added to length and width, so the plate drops in
    pocket_z_clearance: float = 0.1  # headroom so the nozzle clears the plate
    pocket_offset_y: float = 0.0
    layer_h: float = 0.2  # slicer layer height; the cavity is snapped to it
    skin_layers: int = 3  # plastic between the plate and the remote
    min_floor: float = 1.2  # behind the cavity

    # --- Fit coupon ---
    coupon_thickness: float = 1.6
    coupon_margin: float = 3.0

    # --- Angle gauge (coupon + long pointer arm to measure the real ON tilt) ---
    gauge_arm_len: float = 100.0  # from plate centre; 1 deg ~ 1.7 mm of gap at the tip
    gauge_arm_w: float = 8.0
    gauge_tick_pitch: float = 10.0
    gauge_tick_w: float = 0.8
    gauge_tick_depth: float = 0.6

    # ---------- derived values ----------
    @property
    def tilt_sign(self) -> int:
        """+1 rotates the bottom edge towards the wall."""
        if self.on_side not in ("top", "bottom"):
            raise ValueError(f"on_side must be 'top' or 'bottom', got {self.on_side!r}")
        return 1 if self.on_side == "bottom" else -1

    @property
    def off_stop_len(self) -> float:
        """OFF-side pin length so it already touches the base in the ON position.

        With the pivot behind the back face, a pin tip at y=p swings by
        p*sin(tilt) each way; equating the base contact in OFF (original pin)
        and ON (long pin) gives L_off = L + 2*p*tan(tilt).
        """
        return self.stop_len + self.stop_pitch * tan(radians(self.on_tilt_deg))

    @property
    def cap_width(self) -> float:
        return self.frame_size + 2 * (self.shroud_clearance + self.shroud_wall)

    @property
    def cap_height(self) -> float:
        return self.cap_width

    @property
    def shroud_depth(self) -> float:
        """Shroud length behind the cap's back face: past the frame, short of the wall."""
        return self.cap_gap + self.frame_depth - self.wall_gap

    @property
    def cap_back_z(self) -> float:
        """Wall-frame Z of the cap's back face."""
        return self.orig_face_thickness + self.rim_offset + self.cap_gap

    @property
    def skin(self) -> float:
        """Plastic in front of the plate, a whole number of layers."""
        return self.skin_layers * self.layer_h

    @property
    def pocket_depth(self) -> float:
        """Cavity height, rounded up to whole layers so its ceiling is a layer boundary."""
        return ceil((self.plate_t + self.pocket_z_clearance) / self.layer_h - 1e-9) * self.layer_h

    @property
    def pause_z(self) -> float:
        """Print height (face-down) of the cavity's ceiling: pause before the layer above it."""
        return self.skin + self.pocket_depth

    @property
    def pocket_floor(self) -> float:
        return self.cap_thickness - self.skin - self.pocket_depth

    def with_overrides(self, **kw) -> "TangentParams":
        return replace(self, **kw)
