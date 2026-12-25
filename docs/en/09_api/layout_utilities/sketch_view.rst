Sketch View
===========

During circuit design, you may adjust just one waveguide bend and
export GDS again to check the route. On a large chip, rebuilding and
exporting unchanged components with dense via arrays can take longer
than generating the route you changed.

Use ``PCell.use_sketch_view()`` to replace these components with cached
outlines and port markers. The connecting waveguides remain visible
in the GDS, so you can check each routing change without waiting for
the full component geometry to be generated and exported again.

:ref:`See the 240-site Mach-Zehnder modulator (MZM) test chip example <sketch-mzm-site>`

When rerouting the optical leads at 40 sites, cached sketches reduced
the time to build the layout and export GDS by **76.3% on engine 1**
and **75.3% on engine 2**.

.. list-table::
   :header-rows: 1

   * - Geometry engine
     - Full layout
     - Cached sketch
   * - 1
     - 8.600 s
     - 1.962 s
   * - 2
     - 8.133 s
     - 2.224 s

Each of the 240 MZMs has a distinct cell definition. The times
and percentage reductions are medians over four
paired runs, excluding cache generation, Python startup and plotting.
The views below show the full layout and cached sketches on engine 1.

.. raw:: html

   <style>
   .sketch-pair {display:grid;grid-template-columns:repeat(auto-fit,minmax(min(245px,100%),1fr));gap:16px;margin:0 0 20px}
   .rst-content .sketch-pair figure, .rst-content .sketch-pair .figure {margin:0;min-width:0}
   .sketch-pair img {width:100%;height:auto}
   .sketch-pair figcaption, .sketch-pair .caption {text-align:center}
   </style>

.. container:: sketch-pair

   .. figure:: ../image/chip_full.png
      :width: 640px
      :align: center
      :alt: Full layout with 240 MZM sites and optical and electrical reference structures.

      Full layout · 8.600 s

   .. figure:: ../image/chip_sketch.png
      :width: 640px
      :align: center
      :alt: The same chip with 240 MZM footprints and the original external optical routes.

      Cached sketches · 1.962 s

Parameters
----------

Pass the targets as the first positional argument. To override the
GPDK defaults, pass an ``fp.SketchConfig`` as the ``config`` keyword
argument.

.. list-table::
   :header-rows: 1
   :widths: 24 22 54

   * - Parameter
     - Type
     - Description
   * - ``targets``
     - Iterable
     - PCell classes, instance names, or a combination of both.
   * - ``config``
     - ``fp.SketchConfig`` or ``None``
     - Uses ``TECH.SKETCH_VIEW.DEFAULT_CONFIG`` when omitted.

The following settings belong to ``fp.SketchConfig``.

.. list-table::
   :header-rows: 1
   :widths: 28 26 46

   * - Parameter
     - GPDK default
     - Description
   * - ``sketch_layer``
     - ``TECH.LAYER.TEXT_NOTE``
     - Layer for the simplified geometry.
   * - ``marker_layer``
     - ``TECH.LAYER.FLYLINE_MARK``
     - Layer for the port arrows.
   * - ``marker_width``
     - ``5``
     - Arrow width in µm.
   * - ``marker_length``
     - ``5``
     - Arrow length in µm.
   * - ``silhouette_mode``
     - ``False``
     - Use the bounding box by default. Set to ``True`` to follow the
       component outline.

Basic Usage
-----------

The example places two directional couplers 130 µm apart and connects
their facing ports with two straight waveguides. Each ``fp.LinkBetween``
joins one pair of ports. The four outer ports remain available for
connections to the rest of the circuit.

Start with ``view = "full"``, then change ``view`` and run the script
in a fresh Python process for each comparison. Select the view before
accessing the ports or building the library so that a previously built
cell is not reused.

.. code-block:: python

   from pathlib import Path

   import fnpcell.all as fp
   from gpdk import all as pdk
   from gpdk.technology import get_technology

   TECH = get_technology()
   view = "full"  # full, both, one, or outline


   class CouplerPair(fp.PCell):
       def build(self):
           insts, elems, ports = super().build()
           coupler = pdk.DirectionalCouplerBend(
               coupler_spacing=1.5,
               coupler_length=31,
               bend_radius=25,
               waveguide_type=TECH.WG.MWG.C.WIRE,
           )
           left = coupler.rotated(degrees=-90)
           right = left.translated(130, 0)
           insts += left, "dc_0"
           insts += right, "dc_1"

           # Connect the upper and lower pairs of facing ports.
           insts += fp.LinkBetween(start=left["op_0"], end=right["op_1"])
           insts += fp.LinkBetween(start=left["op_3"], end=right["op_2"])

           # Expose only the four outer ports.
           ports += left["op_1"].with_name("in_top")
           ports += left["op_2"].with_name("in_bottom")
           ports += right["op_0"].with_name("out_top")
           ports += right["op_3"].with_name("out_bottom")
           return insts, elems, ports


   device = CouplerPair()
   if view == "both":
       # Select every instance of this class.
       device = device.use_sketch_view([pdk.DirectionalCouplerBend])
   elif view == "one":
       # Select only the instance on the right.
       device = device.use_sketch_view(["dc_1"])
   elif view == "outline":
       config = fp.SketchConfig(
           sketch_layer=TECH.LAYER.TEXT_NOTE,
           marker_layer=TECH.LAYER.FLYLINE_MARK,
           marker_width=5,
           marker_length=5,
           silhouette_mode=True,
       )
       device = device.use_sketch_view(["dc_1"], config=config)
   elif view != "full":
       raise ValueError("Choose full, both, one or outline")

   output = Path(__file__).resolve().parent / "local"
   output.mkdir(exist_ok=True)
   library = fp.Library()
   library += device
   fp.export_gds(library, file=output / f"pair_{view}.gds")
   fp.plot(library)

.. figure:: ../image/sketch_full.png
   :width: 640px
   :align: center
   :alt: Two directional couplers joined by upper and lower straight waveguides.

   With ``view = "full"``, the upper waveguide connects ``op_0`` to
   ``op_1`` and the lower waveguide connects ``op_3`` to ``op_2``,
   reading from left to right.

The script previews the library and saves a GDS file under ``local``.
The Layout Views below show ``dc_0`` on the left and ``dc_1`` on the
right. Use ``pair_full.gds`` when you need the original device layers.
The other files contain the simplified geometry.

Selecting Instances
-------------------

Set ``view = "both"`` to select by class. Both instances were created
from ``pdk.DirectionalCouplerBend``, so both appear as sketches.

.. figure:: ../image/sketch_both.png
   :width: 640px
   :align: center
   :alt: Two bounding boxes connected by the original pair of straight waveguides.

   The red arrows mark the ports of each coupler. Both links remain
   visible because only the coupler class was selected.

Set ``view = "one"`` to select by instance name. The string ``"dc_1"``
matches the name assigned in ``insts += right, "dc_1"``.

.. figure:: ../image/sketch_one.png
   :width: 640px
   :align: center
   :alt: The left coupler retains its waveguides and the right coupler becomes a bounding box.

   Both waveguides meet the left edge of the sketch at the original
   port positions. The four outer ports keep their names and orientations.

Customizing the Sketch View
---------------------------

Set ``view = "outline"`` to apply ``silhouette_mode=True`` to the same
instance. The outline makes the space between the bends visible.

.. figure:: ../image/sketch_outline.png
   :width: 640px
   :align: center
   :alt: The right sketch follows the bends of the coupler and retains its four port arrows.

   The outline follows the outer edges of ``dc_1``. The internal
   waveguide cores remain hidden.

.. _sketch-mzm-site:

Routing an MZM Test Chip
------------------------

The 12 rows by 20 columns contain 240 MZM sites. The nominal phase
shifter length sweeps from 1.0 to 2.0 mm in 0.2 mm steps over six
rows, and that pattern repeats twice. Each nominal length therefore
occurs in two rows of 20 sites. The column pitch is 3,000 µm and the
row pitch is 1,200 µm. The GDS labels identify each site and its
nominal length.

Within each group of 40 sites, the phase-shifter length increases in
0.01 µm steps from the nominal length to 0.39 µm above it. This gives
each MZM its own cell definition. The bends and grating couplers in
``FiberRoutes`` stay fixed within each group. For every 0.01 µm increase
in length, each optical port moves outward by 0.005 µm, so
``OpticalAccess`` shortens each straight lead by the same amount.

Each MZM has two banks of five probe pads at 100 µm pitch and four
grating couplers at 127 µm pitch. These values are fixture assumptions.
Check the probe footprint and pin map, fiber-array angle and clearance,
and available die area against the actual setup.

Measurement Access
~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Measurement
     - Layout and setup
   * - Fiber alignment and optical loss
     - Each site has four fiber ports: IN and OUT connect to the MZM,
       while REF1 and REF2 form a separate local loopback for alignment.
       Above the array, OPT SHORT and OPT LONG are independent two-port
       references with identical couplers and bend counts. Their path
       lengths differ by 760 µm, allowing a differential loss estimate
       if the coupling conditions are comparable.
   * - DC transfer and modulation efficiency
     - Sweep the approved junction bias with a source-measure unit
       while recording output power at a fixed wavelength. Use the
       transfer curve for extinction ratio and bias point. Extract
       Vπ or VπL from a suitable transfer-curve fit if the allowed
       bias sweep does not cover a full fringe.
   * - Electrical and electro-optic bandwidth
     - Use the two pad banks for RF launch and termination. Use a
       calibrated VNA with a calibrated optical receiver, or an LCA,
       to measure electrical reflection and electro-optic S21 near
       quadrature. Confirm the pin assignment, line impedance and
       termination with the chosen fixture and process.
   * - Probe continuity
     - The five top-metal lines at MT THRU let you check pad contact
       and end-to-end electrical continuity with the same pad pitch.
       Use an appropriate calibration substrate or characterized
       standards for RF calibration and de-embedding.

See the `FormFactor wafer test overview <https://www.formfactor.com/applications/measureone/silicon-photonics-test/>`_,
`Keysight's on-wafer measurement guide <https://www.keysight.com/fi/en/assets/7018-01890/application-notes/5989-9136.pdf>`_,
and the `published silicon traveling-wave MZM measurement setup <https://orca.cardiff.ac.uk/id/eprint/116719/1/oe-25-12-13252.pdf#page=5>`_.

.. container:: sketch-pair

   .. figure:: ../image/chip_full_site.png
      :width: 640px
      :align: center
      :alt: Complete R1C1 with both probe banks and the four fiber channels.

      R1C1 in the full layout. The outer fiber channels connect to the MZM.

   .. figure:: ../image/chip_sketch_site.png
      :width: 640px
      :align: center
      :alt: R1C1 with the two optical routes and the local reference loop around the sketch.

      R1C1 in sketch view. The external optical routes remain visible.

Probe Pads and Vias
~~~~~~~~~~~~~~~~~~~

.. container:: sketch-pair

   .. figure:: ../image/chip_pad_bank.png
      :width: 640px
      :align: center
      :alt: The five right-hand probe pads and their metal tapers.

      The right-hand probe bank of R1C1.

   .. figure:: ../image/chip_pad_vias.png
      :width: 640px
      :align: center
      :alt: The 90 by 68 VIA1 grid in the center pad.

      VIA1 in the center pad. Each layer has 6,120 cuts.

.. container:: sketch-pair

   .. figure:: ../image/chip_via1_detail.png
      :width: 640px
      :align: center
      :alt: VIA1 cuts in a magnified view.

      VIA1 connects M1 to M2.

   .. figure:: ../image/chip_via2_detail.png
      :width: 640px
      :align: center
      :alt: VIA2 cuts in the same magnified area.

      VIA2 connects M2 to top metal.

The 240 MZMs have 2,400 pads in total. The pads contain 14,688,000
placed via cuts on each of VIA1 and VIA2, or 29,376,000 across both
layers. GDS array references store the repeated via geometry
compactly. The benchmark replaces each complete MZM, including its
optical and electrical geometry, with its own sketch. The probe
continuity witness has ten additional pads outside that count.

The example uses the GPDK and checks layout geometry. Foundry sign-off
and fixture qualification require the production PDK, the actual probe
card or probe heads, and electrical and optical models.

Building the Test Chip
~~~~~~~~~~~~~~~~~~~~~~

Set ``use_sketch = False`` for the full layout. In a fresh process,
set ``use_sketch = True`` to generate the 240 sketches. Run it again
with the same setting to reuse the cache. Select only ``ProbeMZM`` at the chip level so that the
external routes remain visible. Use the full GDS for connection and
fabrication checks.

The full-chip views use PhotoCAD Layout View. The close-ups of R1C1,
the probe pads and the vias use KLayout. Each view shows selected
layers from the exported GDS.

.. code-block:: python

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

.. _sketch-timing:

Timing the Routing Change
~~~~~~~~~~~~~~~~~~~~~~~~~

Change ``route_y`` from 340 to 370 µm in 10 µm steps. Only the 40
sites with nominal length 1.0 mm, in the first and seventh rows,
change. Their two outer optical leads move while the loopbacks, pad
banks, other sites and reference structures stay fixed. Run both modes
with a fresh Python process at each height. Alternate the execution
order. Exclude the warm-up at 330 µm that generates the cached
sketches.

.. list-table:: Geometry engine 1: median times for four paired routing heights
   :header-rows: 1
   :widths: 38 20 20 22

   * - Measurement
     - Full layout
     - Cached sketch
     - Reduction
   * - Build (instantiate and construct)
     - 4.596 s
     - 0.733 s
     - 82.4%
   * - Export GDS
     - 4.005 s
     - 1.229 s
     - 67.0%
   * - Build and export
     - 8.600 s
     - 1.962 s
     - 76.3%
   * - Whole Python process
     - 16.185 s
     - 8.309 s
     - 47.3%

The build timer starts before creating the top cell and ends after
``library += device``. It therefore includes ``TestChip()``,
``use_sketch_view()`` and the lazy geometry build triggered by adding
the PCell to the library. The export timer covers only
``fp.export_gds()``. The process timer includes Python startup and
imports. All exclude viewing the result. Each entry is a median over
the four routing heights, with one fresh process per mode and height.
The reduction column is the median of the four paired percentage reductions,
``100 * (1 - sketch / full)``, calculated separately for each pair.

If many sites share the same MZM cell, the full layout can reuse that
cell and the time savings may be smaller.

Comparing Geometry Engines
~~~~~~~~~~~~~~~~~~~~~~~~~~

In the GPDK environment, ``gpdk/technology/geometry.py`` sets the
geometry engine through ``GEOMETRY.ENGINE``. The following runs used
the same GDS export settings. Each engine generated its own sketch
cache. The timings exclude the 330 µm warm-up and cover four matched
routing heights from 340 to 370 µm.

.. list-table:: Median time in seconds for the 240 distinct MZM cells
   :header-rows: 1
   :widths: 14 24 18 22 22

   * - Engine
     - Layout
     - Build
     - Export GDS
     - Build and export
   * - 1
     - Full
     - 4.596
     - 4.005
     - 8.600
   * - 1
     - Cached sketch
     - 0.733
     - 1.229
     - 1.962
   * - 2
     - Full
     - 4.827
     - 3.319
     - 8.133
   * - 2
     - Cached sketch
     - 0.846
     - 1.379
     - 2.224

Sketch View reduced build time by 82.4% on engine 1 and 84.7% on
engine 2. GDS export time fell by 67.0% and 60.2%, respectively.

Clearing the Sketch Cache
-------------------------

If you change the coupler implementation and a previous sketch still
appears, call ``fp.clear_sketch_view(pdk.DirectionalCouplerBend)``
before creating ``CouplerPair()`` in a fresh run. This clears cached
sketches for the specified class.

For the MZM test chip, call ``fp.clear_sketch_view(ProbeMZM)`` before
creating ``TestChip()`` in a fresh run. Its 240 distinct MZM
definitions produce 240 GDS/JSON cache pairs per geometry engine. A
first run that regenerates these caches does not represent a cache-hit
timing. To return to the full layout, set ``use_sketch = False`` and
export again.
