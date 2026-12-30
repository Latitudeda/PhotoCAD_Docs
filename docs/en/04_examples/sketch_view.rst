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

Each of the 240 MZMs has a distinct cell definition. The times and
percentage reductions are medians over four paired runs, excluding cache generation, Python startup and plotting.
The views below show the full layout and cached sketches on engine 1.

.. raw:: html

   <style>
   .sketch-pair {display:grid;grid-template-columns:repeat(auto-fit,minmax(min(245px,100%),1fr));gap:16px;margin:0 0 20px}
   .rst-content .sketch-pair .sketch-view-item {margin:0;min-width:0}
   .sketch-pair img {width:100%;height:auto}
   .sketch-view-item p {text-align:center}
   </style>

.. container:: sketch-pair

   .. container:: sketch-view-item

      .. image:: image/chip_full.png
         :width: 640px
         :align: center
         :alt: Full layout with 240 MZM sites and optical and electrical reference structures.

      Full layout · 8.600 s

   .. container:: sketch-view-item

      .. image:: image/chip_sketch.png
         :width: 640px
         :align: center
         :alt: The same chip with 240 MZM sketches and the original external optical routes.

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

Selecting Components for Sketch View
------------------------------------

Pass PCell classes and instance names together in the same list.
A class selects all its instances, and a name selects an individual
instance. For example, if a circuit contains directional couplers
and two grating couplers named ``gc_0`` and ``gc_1``, this call
simplifies every ``DirectionalCouplerBend`` and only ``gc_0``.
The grating coupler ``gc_1`` retains its full geometry.

.. code-block:: python

    device = device.use_sketch_view([pdk.DirectionalCouplerBend, "gc_0"])

The example below connects two directional couplers with two straight
waveguides. The ``view`` variable and ``if`` branches are only for
comparing the four views. In your own circuit, call ``use_sketch_view()``
directly before accessing the ports or building the library.

Start with ``view = "full"`` and run the script in a fresh Python
process for each setting.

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

The script saves each layout as ``local/pair_{view}.gds``. Both
connecting waveguides remain visible in all four views. Red arrows
mark the ports on each sketch.

.. container:: sketch-pair

   .. container:: sketch-view-item

      .. image:: image/sketch_full.png
         :width: 640px
         :align: center
         :alt: Two directional couplers joined by upper and lower straight waveguides.

      ``view = "full"``. Both couplers retain their original geometry.

   .. container:: sketch-view-item

      .. image:: image/sketch_both.png
         :width: 640px
         :align: center
         :alt: Two bounding boxes connected by the original pair of straight waveguides.

      ``view = "both"``. Selecting ``pdk.DirectionalCouplerBend`` by class simplifies both couplers.

.. container:: sketch-pair

   .. container:: sketch-view-item

      .. image:: image/sketch_one.png
         :width: 640px
         :align: center
         :alt: The left coupler retains its waveguides and the right coupler becomes a bounding box.

      ``view = "one"``. Selecting ``"dc_1"`` by name simplifies only the right coupler.

   .. container:: sketch-view-item

      .. image:: image/sketch_outline.png
         :width: 640px
         :align: center
         :alt: The right sketch follows the bends of the coupler and retains its four port arrows.

      ``view = "outline"``. With ``silhouette_mode=True``, the sketch follows the bends of ``dc_1`` instead of its bounding box.

.. _sketch-mzm-site:

Rerouting an MZM Test Chip
--------------------------

The following example changes the optical routes at 40 of the 240
sites. Only the modulators stay in the sketch cache. Their connecting
waveguides belong to a separate cell, so you can adjust the bends and
see the new routes in each export.

:download:`Download the MZM example (Python) <downloads/mzm_test_chip.py>`

The script selects the modulators by class before adding the top cell
to the library.

.. code-block:: python

    device = TestChip()
    if use_sketch:
        device = device.use_sketch_view([ProbeMZM])
    library = fp.Library()
    library += device

Compare the two views of the same site. The waveguides still reach
the marked ports when the MZM is shown as a sketch.

.. container:: sketch-pair

   .. container:: sketch-view-item

      .. image:: image/chip_full_site.png
         :width: 640px
         :align: center
         :alt: Complete R1C1 with both probe banks and the four fiber channels.

      R1C1 in the full layout. The outer fiber channels connect to the MZM.

   .. container:: sketch-view-item

      .. image:: image/chip_sketch_site.png
         :width: 640px
         :align: center
         :alt: R1C1 with the two optical routes and the local reference loop around the sketch.

      R1C1 in sketch view. The external optical routes remain visible.

Why the Export Takes Less Time
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Each MZM has a different length, so the full layout contains 240
distinct MZM cells. Their pads contain 29,376,000 vias across two
layers. The close-ups below show some of the geometry that the
cached sketches omit. If your layout reuses a small number of
identical cells, the time savings may be smaller.

.. container:: sketch-pair

   .. container:: sketch-view-item

      .. image:: image/chip_pad_bank.png
         :width: 640px
         :align: center
         :alt: The five right-hand probe pads and their metal tapers.

      The right-hand probe bank of R1C1.

   .. container:: sketch-view-item

      .. image:: image/chip_pad_vias.png
         :width: 640px
         :align: center
         :alt: The 90 by 68 VIA1 grid in the center pad.

      VIA1 in the center pad. Each layer has 6,120 cuts.

.. container:: sketch-pair

   .. container:: sketch-view-item

      .. image:: image/chip_via1_detail.png
         :width: 640px
         :align: center
         :alt: VIA1 cuts in a magnified view.

      VIA1 connects M1 to M2.

   .. container:: sketch-view-item

      .. image:: image/chip_via2_detail.png
         :width: 640px
         :align: center
         :alt: VIA2 cuts in the same magnified area.

      VIA2 connects M2 to top metal.

.. _sketch-timing:

Compare the Two Modes
~~~~~~~~~~~~~~~~~~~~~

Run the downloaded script in a PhotoCAD project with the GPDK.
Start a fresh Python process for each run and keep the script in
the same directory.

#. Set ``use_sketch = True`` and run once to populate the cache.
   Exclude this first run from the comparison.
#. Change ``route_y`` to adjust the waveguides. Run once with
   ``use_sketch = False`` and once with ``use_sketch = True`` at
   the same height.
#. Compare ``Build and export`` in the console. Open the two GDS
   files in ``local`` to check that the external routes match.
   Use the full layout for final clearance checks.

For the measurements above, we warmed the cache at 330 µm and
alternated the run order at 340, 350, 360 and 370 µm. For each
height, we calculated ``100 * (1 - sketch / full)`` using the
combined build and export times, then reported the median reduction.

Clearing the Sketch Cache
-------------------------

If you change the coupler implementation and a previous sketch still
appears, call ``fp.clear_sketch_view(pdk.DirectionalCouplerBend)``
before creating ``CouplerPair()`` in a fresh run. This clears cached
sketches for the specified class.

For the MZM test chip, call ``fp.clear_sketch_view(ProbeMZM)`` before
creating ``TestChip()`` in a fresh run. Its 240 sketches
will be regenerated on the next sketch export.
