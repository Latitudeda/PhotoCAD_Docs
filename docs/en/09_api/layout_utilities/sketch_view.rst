Sketch View
===========

Use ``PCell.use_sketch_view()`` to replace fixed components with their
footprints and port markers while you edit the routes between them. The connections you edit
stay outside the selected instances.

.. raw:: html

   <style>
   .sketch-pair {display:grid;grid-template-columns:repeat(auto-fit,minmax(min(245px,100%),1fr));gap:16px;margin:0 0 20px}
   .rst-content .sketch-pair figure, .rst-content .sketch-pair .figure {margin:0;min-width:0}
   .sketch-pair img {width:100%;height:auto}
   .sketch-pair figcaption, .sketch-pair .caption {text-align:center}
   </style>

**Rerouting optical waveguides on a traveling-wave MZM test site**

.. container:: sketch-pair

   .. figure:: ../image/site_full.png
      :width: 640px
      :align: center
      :alt: Full MZM with two banks of probe pads and four grating couplers.

      Full layout · 0.693 s

   .. figure:: ../image/site_sketch.png
      :width: 640px
      :align: center
      :alt: MZM sketch with the two access waveguides and the fiber alignment loop.

      Cached sketch · 0.274 s

With the MZM and its ten probe pads fixed, move the two outer
waveguides to adjust their routing. The four grating couplers and the
fiber alignment loop remain visible in both views. Reusing the stored
MZM sketch reduced build and GDS export time by **61%** across
12 paired routing changes. The timing excludes Python startup, plotting
and the initial sketch generation.

Use the full layout to check physical connections and export the final GDS.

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

Routing an MZM Test Site
------------------------

The probe and fiber pitches set the access points on this
test site. To adjust the optical routes between them, keep the 1 mm
phase shifters and both rows of probe pads in one cell, ``ProbeMZM``.
Select only that instance with ``use_sketch_view(["dut"])``. The four
grating couplers, three waveguides and metal labels remain in the
parent cell.

.. figure:: ../image/site_full.png
   :width: 640px
   :align: center
   :alt: Full MZM test site with two five-pad banks and four labeled grating couplers.

   PhotoCAD Layout View of the full layout. IN and OUT connect to the
   MZM. The center channels form an independent fiber alignment loop.
   The via layers are shown separately in the pad close-ups.

.. figure:: ../image/site_sketch.png
   :width: 640px
   :align: center
   :alt: MZM bounding box with the four couplers and outer routes unchanged.

   PhotoCAD Layout View of the sketch at the same scale. The optical ports lie inside the box, so
   the waveguides extend past its edges. Keep their endpoints at the port
   positions.

Probe Pads and Vias
~~~~~~~~~~~~~~~~~~~

.. figure:: ../image/site_full_pad.png
   :width: 640px
   :align: center
   :alt: Right optical lead turns upward before reaching the probe pads.

   Right side, full layout. The waveguide turns before the via arrays and
   passes under the M1 tapers. Each 100 µm × 75 µm pad has a 95 µm × 70 µm
   passivation opening and 6,120 vias on each of VIA1 and VIA2.

.. figure:: ../image/site_pad_vias.png
   :width: 640px
   :align: center
   :alt: A grid of 90 columns and 68 rows of VIA1 cuts in the center pad.

   Center pad on the right. The VIA1 layer contains 90 columns and
   68 rows of square cuts. The views below zoom in near the left edge
   of that pad at the same scale.

.. container:: sketch-pair

   .. figure:: ../image/site_via1_detail.png
      :width: 640px
      :alt: Close-up of the square VIA1 cuts between M1 and M2.

      VIA1 connects M1 to M2.

   .. figure:: ../image/site_via2_detail.png
      :width: 640px
      :alt: The same area showing the square VIA2 cuts between M2 and top metal.

      VIA2 connects M2 to top metal.

Each cut is 0.5 µm wide. The two via layers overlap in plan view.

The 100 µm probe pitch and 127 µm fiber pitch are example fixture
dimensions. Confirm the pin order, probe clearance, fiber tilt and
metal crossings against your setup and foundry rules before fabrication.
The GPDK example does not establish RF impedance or optical performance.

Building the Test Site
~~~~~~~~~~~~~~~~~~~~~~

Run the script once with ``use_sketch = False`` and again with
``use_sketch = True`` in a fresh process. Open ``site_full_370.gds``
and ``site_sketch_370.gds`` in KLayout with the GPDK layer properties.
The overview figures use PhotoCAD Layout View with selected waveguide,
metal and sketch layers. The pad and via close-ups use KLayout.
The optical core passed to ``TW_Mzm`` also supplies the two ports used
for routing in the parent cell.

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


   class ProbeMZM(fp.PCell):
       def build(self):
           insts, elems, ports = super().build()
           # Expose the optical ports of the same core used by TW_Mzm.
           core = pdk.Mzm(
               wg_length=1000, phase_shifter_spacing=120, np_offset=2,
               splitter_wg_length=22.9, transform=fp.translate(-500, 60),
           )
           mod = pdk.TW_Mzm(
               mzm=core, modulator_length=1000, delta=60,
               taper_length=210, pad_length=100, pad_width=75, period_pad=100,
           )
           insts += mod
           for port in core.ports:
               ports += port.with_name(port.name)
           for pin in mod.ports:
               ports += pin.with_name(pin.name)
           return insts, elems, ports


   class MZMTestSite(fp.PCell):
       def build(self):
           insts, elems, ports = super().build()
           dut = ProbeMZM()
           insts += dut, "dut"

           # Four fiber channels on a 127 um pitch.
           gc = pdk.GratingCoupler(waveguide_type=wg).rotated(degrees=90)
           positions = [-190.5, -63.5, 63.5, 190.5]
           names = ["IN", "REF1", "REF2", "OUT"]
           couplers = []
           for x, name in zip(positions, names):
               cell = gc.translated(x, 560)
               couplers.append(cell)
               insts += cell
               ports += cell["optfiber"].with_name(name)
               elems += fp.el.Label(
                   content=name, at=(x, 650), anchor=fp.Alignment.MIDDLE_CENTER,
                   font=FONT, font_size=20, layer=TECH.LAYER.MT_DRW,
               )

           def link(points):
               path = fp.g.Path.smooth(
                   points, bend_factory=fp.g.CircularBendFactory(radius=30)
               )
               return wg(curve=path)

           # Turn before the via arrays and keep the fiber row fixed.
           for side, port, cell in [(-1, "op_0", couplers[0]), (1, "op_1", couplers[3])]:
               x, y = dut[port].position
               u, v = cell["op_0"].position
               insts += link([(x, y), (side * 620, y), (side * 620, route_y),
                              (u, route_y), (u, v)])

           # The center channels form an independent alignment loop.
           a, b = [cell["op_0"].position for cell in couplers[1:3]]
           insts += link([a, (a[0], 440), (b[0], 440), b])
           elems += fp.el.Label(
               content="MZM 01", at=(0, -220), anchor=fp.Alignment.MIDDLE_CENTER,
               font=FONT, font_size=32, layer=TECH.LAYER.MT_DRW,
           )
           return insts, elems, ports


   output = Path(__file__).resolve().parent / "local"
   output.mkdir(exist_ok=True)
   mode = "sketch" if use_sketch else "full"
   file = output / f"site_{mode}_{route_y}.gds"

   start = perf_counter()
   device = MZMTestSite()
   if use_sketch:
       device = device.use_sketch_view(["dut"])
   library = fp.Library()
   library += device
   fp.export_gds(library, file=file)
   elapsed = perf_counter() - start
   print(file)
   print(f"Build and export: {elapsed:.3f} s")

Timing a Routing Change
~~~~~~~~~~~~~~~~~~~~~~~

Change ``route_y`` to move the horizontal sections of the two outer
waveguides. The couplers, loopback and probe pads stay fixed. After
the first sketch export, run both modes at each height from 320 to
430 µm in 10 µm steps. Use a fresh Python process for each export.

.. list-table:: Results for 12 routing changes
   :header-rows: 1
   :widths: 37 19 22 22

   * - Measurement
     - Full layout
     - Cached sketch
     - Reduction
   * - Build and GDS export
     - 0.693 s
     - 0.274 s
     - 60.8%
   * - Whole Python process
     - 7.221 s
     - 6.228 s
     - 10.8%

The build timer runs from creating the top cell through
``fp.export_gds()``. Neither timing includes opening the GDS in
KLayout. Compare the runs at the same height first, then take the
median of the 12 percentage reductions. The parent cell still builds
the couplers, labels and waveguides on every run.

Checking the Exported Layout
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The core and cladding polygons of all three routes matched across
both modes at each height. In the full layout, follow the optical path
through both arms and check the independent REF1 to REF2 loop.
The ten passivation openings line up with the two banks of probe pads.
Each via layer contains 61,200 cuts.

Clearing the Sketch Cache
-------------------------

If you change the coupler implementation and a previous sketch still
appears, call ``fp.clear_sketch_view(pdk.DirectionalCouplerBend)``
before creating ``CouplerPair()`` in a fresh run. This clears cached
sketches for the specified class. To return to the full layout, set
``view = "full"`` and export again.
