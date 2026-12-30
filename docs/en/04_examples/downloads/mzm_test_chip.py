from pathlib import Path
from time import perf_counter

import fnpcell.all as fp
from gpdk import all as pdk
from gpdk.technology import get_technology
from gpdk.technology.fonts.font_std_vented import FONT

TECH = get_technology()
wg = TECH.WG.FWG.C.WIRE
use_sketch = False
route_y = 370
rows = 12
cols = 20
length_step = 0.01
lead_length = 10


class ProbeMZM(fp.PCell):
    length: float = fp.PositiveFloatParam()

    def build(self):
        insts, elems, ports = super().build()
        # Expose the optical ports of the same core used by TW_Mzm.
        core = pdk.Mzm(
            wg_length=self.length, phase_shifter_spacing=120, np_offset=2,
            splitter_wg_length=22.9, transform=fp.translate(-self.length / 2, 60),
        )
        mod = pdk.TW_Mzm(
            mzm=core, modulator_length=self.length, delta=60,
            taper_length=210, pad_length=100, pad_width=75, period_pad=100,
        )
        insts += mod
        for port in core.ports:
            ports += port.with_name(port.name)
        for pin in mod.ports:
            ports += pin.with_name(pin.name)
        return insts, elems, ports


class FiberRoutes(fp.PCell):
    length: float = fp.PositiveFloatParam()
    height: float = fp.PositiveFloatParam()

    def build(self):
        insts, elems, ports = super().build()
        gc = pdk.GratingCoupler(waveguide_type=wg).rotated(degrees=90)
        tips = []
        for i, name in enumerate(("IN", "REF1", "REF2", "OUT")):
            cell = gc.translated((i - 1.5) * 127, 560)
            insts += cell
            tips.append(cell["op_0"].position)
            elems += label(name, (i - 1.5) * 127, 650, 20)
        # Leave room for the straight leads at each MZM port.
        edge = self.length / 2 + 25
        for sign, tip in [(-1, tips[0]), (1, tips[3])]:
            x = sign * (edge + lead_length)
            turn = sign * (edge + 95)
            insts += link([(x, 0), (turn, 0), (turn, self.height),
                           (tip[0], self.height), tip])
        a, b = tips[1:3]
        insts += link([a, (a[0], 440), (b[0], 440), b])
        return insts, elems, ports


class OpticalAccess(fp.PCell):
    nominal_length: float = fp.PositiveFloatParam()
    length: float = fp.PositiveFloatParam()
    height: float = fp.PositiveFloatParam()

    def build(self):
        insts, elems, ports = super().build()
        insts += FiberRoutes(length=self.nominal_length, height=self.height)
        # Match both leads to the actual MZM while keeping the bends fixed.
        edge = self.length / 2 + 25
        join = self.nominal_length / 2 + 25 + lead_length
        lead = wg(curve=fp.g.Line(length=join - edge))
        insts += lead.translated(-join, 0)
        insts += lead.translated(edge, 0)
        return insts, elems, ports


def link(points):
    path = fp.g.Path.smooth(
        points, bend_factory=fp.g.CircularBendFactory(radius=30),
    )
    return wg(curve=path)


def label(text, x, y, size):
    return fp.el.Label(
        content=text, at=(x, y), anchor=fp.Alignment.MIDDLE_CENTER,
        font=FONT, font_size=size, layer=TECH.LAYER.MT_DRW,
    )


class TestChip(fp.PCell):
    def build(self):
        insts, elems, ports = super().build()
        for row in range(rows):
            nominal_length = 1000 + 200 * (row % 6)
            height = route_y if nominal_length == 1000 else 370
            for col in range(cols):
                x, y = 3000 * col, 1200 * row
                # A small per-site length offset keeps every MZM cell distinct.
                offset = ((row // 6) * cols + col) * length_step
                length = nominal_length + offset
                mod = ProbeMZM(length=length)
                access = OpticalAccess(
                    nominal_length=nominal_length, length=length, height=height,
                )
                insts += mod.translated(x, y), f"R{row + 1}C{col + 1}"
                insts += access.translated(x, y)
                elems += label(f"R{row + 1}C{col + 1} L{nominal_length}", x, y - 220, 32)

        # Independent short and long optical references above the array.
        gc = pdk.GratingCoupler(waveguide_type=wg).rotated(degrees=90)
        reference_y = rows * 1200 + 950
        for x, depth, name in [(0, 160, "OPT SHORT"), (3000, 540, "OPT LONG")]:
            a = gc.translated(x - 63.5, reference_y)
            b = gc.translated(x + 63.5, reference_y)
            insts += a
            insts += b
            u, v = a["op_0"].position, b["op_0"].position
            insts += link([u, (u[0], u[1] - depth), (v[0], v[1] - depth), v])
            elems += label(name, x, reference_y + 150, 42)

        # A top-metal continuity witness with the same probe pitch.
        # It is not an impedance standard.
        pad = pdk.BondPad(pad_width=100, pad_height=75)
        witness_y = rows * 1200 + 420
        for row in range(5):
            y = witness_y + 100 * row
            for x in (8300, 9700):
                insts += pad.translated(x, y)
            elems += fp.el.Rect(width=1400, height=20, center=(9000, y),
                                layer=TECH.LAYER.MT_DRW)
        elems += label("MT THRU", 9000, reference_y + 150, 42)
        return insts, elems, ports


output = Path(__file__).resolve().parent / "local"
output.mkdir(exist_ok=True)
mode = "sketch" if use_sketch else "full"
file = output / f"chip_{mode}_{route_y}.gds"

start = perf_counter()
device = TestChip()
if use_sketch:
    device = device.use_sketch_view([ProbeMZM])
library = fp.Library()
library += device
build_time = perf_counter() - start

export_start = perf_counter()
fp.export_gds(library, file=file)
export_time = perf_counter() - export_start

elapsed = perf_counter() - start
print(file)
print(f"Build: {build_time:.3f} s")
print(f"Export GDS: {export_time:.3f} s")
print(f"Build and export: {elapsed:.3f} s")
