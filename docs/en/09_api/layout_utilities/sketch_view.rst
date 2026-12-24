Sketch View
===========

Use ``PCell.use_sketch_view()`` to simplify selected instances while
checking placement and routing. A sketch shows the space occupied by
a component and marks the direction of its ports. Other instances keep
their full geometry.

When adjusting a waveguide route between fixed components, sketch
the components and keep the connecting waveguide in full detail.
After the first run creates the sketches, you can reuse them while
moving the route's waypoints.

In a circuit with two 10 mm spiral delay lines, reusing their sketches
reduced layout build and GDS export time by about **87%**
(median across 12 route changes). This figure excludes Python startup,
plotting and the initial sketch generation. For two components imported
from GDS, the same routing task showed no consistent speedup.
Switch back to the full layout for the final GDS export.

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

Clearing the Sketch Cache
-------------------------

If you change the coupler implementation and a previous sketch still
appears, call ``fp.clear_sketch_view(pdk.DirectionalCouplerBend)``
before creating ``CouplerPair()`` in a fresh run. This clears cached
sketches for the specified class. To return to the full layout, set
``view = "full"`` and export again.
