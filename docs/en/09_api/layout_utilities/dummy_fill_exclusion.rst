Dummy Fill Exclusion
====================

Use ``dummy_exclude()`` to remove dummy fill that overlaps a waveguide
or another protected area. Even a small overlap removes the entire
fill polygon. The remaining polygons keep their original shapes.

Parameters
----------

Import ``dummy_exclude`` from ``fnpcell.internal.util.dummy_util``.
The function takes three keyword arguments and returns an
``IPolygonSet`` containing the retained fill.

.. list-table::
   :header-rows: 1
   :widths: 23 22 55

   * - Parameter
     - Type
     - Description
   * - ``obstacles``
     - ``IPolygonSet``
     - Polygons defining the area to keep clear.
   * - ``input_dummies``
     - ``IPolygonSet``
     - Candidate fill polygons to check individually.
   * - ``output_layer``
     - ``ILayer``
     - Layer for the retained polygons.

Basic Usage
-----------

The example places a 15 × 8 array of 5 µm squares on an 8 µm pitch
across an S-shaped waveguide. It uses the cladding on ``FWG_CLD`` as
the obstacle, so the exclusion area extends beyond the waveguide core.

Save the example as ``dummy_fill_exclusion.py``. Run it first with
``use_gds = False`` to process the PCell directly and save the original
layout as ``local/fill_before.gds``. Set ``use_gds = True`` to read that
file on the next run. Both paths write ``local/fill_after.gds``.

.. code-block:: python

   from pathlib import Path

   import fnpcell.all as fp
   from fnpcell.internal.util.dummy_util import dummy_exclude
   from gpdk.technology import get_technology

   TECH = get_technology()
   LAYER = TECH.LAYER
   output = Path(__file__).resolve().parent / "local"
   output.mkdir(exist_ok=True)


   class FillExample(fp.PCell):
       def build(self):
           insts, elems, ports = super().build()

           # Route an S-shaped waveguide through the fill area.
           curve = fp.g.Bezier(
               start=(0, 12), controls=[(60, 12), (60, 48)], end=(120, 48)
           )
           insts += TECH.WG.FWG.C.WIRE(curve=curve)

           # Place separate squares on a dedicated temporary layer.
           square = fp.el.Rect(
               width=5, height=5, center=(0, 0), layer=LAYER.FLYLINE_MARK
           )
           elems += square.new_array(
               cols=15, rows=8, col_width=8, row_height=8,
               reposition_origin=fp.Alignment.BOTTOM_LEFT,
           ).translated(1.5, 1.5)
           return insts, elems, ports


   use_gds = False
   if use_gds:
       device = fp.import_from_gds(file=output / "fill_before.gds")
   else:
       device = FillExample()
       fp.export_gds(device, file=output / "fill_before.gds")

   # Preserve each square as a separate polygon.
   dummies = device.polygon_set(layer=LAYER.FLYLINE_MARK, union=False)
   cladding = device.polygon_set(layer=LAYER.FWG_CLD, union=False)
   kept = dummy_exclude(
       obstacles=cladding,
       input_dummies=dummies,
       output_layer=LAYER.ERROR_MARK,
   )
   print(len(dummies.polygons), len(kept.polygons))

   # Export only the updated device.
   filtered = device.with_patches(kept).layers_excluded(
       layers=[LAYER.FLYLINE_MARK]
   )
   library = fp.Library()
   library += filtered
   fp.export_gds(library, file=output / "fill_after.gds")
   # Compare the original layout and the filtered result.
   fp.plot(device)
   fp.plot(library)

.. figure:: ../image/dummy_before.png
   :align: center
   :width: 640px
   :alt: An S-shaped waveguide crossing an array of 120 fill squares on FLYLINE_MARK.

   The first Layout View shows all 120 squares on ``FLYLINE_MARK``.
   Toggle ``FWG_CLD`` to see which areas the cladding covers.

Excluding Dummy Patterns
------------------------

Pass ``union=False`` to ``polygon_set()`` to keep the candidate polygons
separate. A square that shares only an edge or a point with an obstacle
is retained. For additional clearance, include the required margin in
the obstacle geometry before calling ``dummy_exclude()``.

.. figure:: ../image/dummy_detail.png
   :align: center
   :width: 640px
   :alt: The lower right corner of a fill square overlaps the cladding. The entire square disappears after exclusion.

   This enlarged comparison uses the exported GDS polygons. The dashed
   box marks the square centered at (28, 20) µm. Only its lower right
   corner overlaps the cladding, yet the entire square disappears.

Applying the Result
-------------------

``with_patches(kept)`` adds the retained fill on ``ERROR_MARK``.
``layers_excluded()`` then removes the entire ``FLYLINE_MARK`` layer.
Reserve that layer for candidate fill and choose a different output
layer. For an existing GDS, match these layer names to your layout.

.. figure:: ../image/dummy_after.png
   :align: center
   :width: 640px
   :alt: The waveguide passes through a gap in the array of 99 retained squares on ERROR_MARK.

   The second Layout View shows 99 squares on ``ERROR_MARK``. The script
   prints ``120 99``. The waveguide core and cladding are unchanged.

The new library contains only the filtered device. Using a separate
library keeps the original layout out of the final GDS file.

Protecting Multiple Layers in a Transceiver
-------------------------------------------

A square can clear the waveguide cladding and still overlap a metal
trace or block the area reserved for fiber alignment. In this GPDK
transceiver, checking only ``FWG_CLD`` leaves 3,160 such squares in place.

The example starts with 22,360 squares on a 20 µm pitch. Each call to
``dummy_exclude()`` checks only the squares retained by the previous
call. A square that overlaps two protected layers is counted once,
on the first layer that removes it.

.. list-table::
   :header-rows: 1
   :widths: 24 36 20 20

   * - Layer
     - Protected area
     - Removed in pass
     - Remaining
   * - ``FWG_CLD``
     - Waveguide cladding
     - 736
     - 21,624
   * - ``MT_DRW``
     - Top metal
     - 3,031
     - 18,593
   * - ``M1_DRW``
     - First metal
     - 46
     - 18,547
   * - ``FIBTGT_NOTE``
     - Fiber alignment target
     - 43
     - 18,504
   * - ``M1KO_DRW``
     - M1 keep-out
     - 40
     - 18,464

Run this example as a separate script. It generates ``local/tx_before.gds``
and writes the complete filtered layout to ``local/tx_after.gds``.
The three Layout Views show selected layers in two small windows so
you can inspect individual squares.

.. code-block:: python

   from pathlib import Path

   import fnpcell.all as fp
   from fnpcell.internal.util.dummy_util import dummy_exclude
   from gpdk.examples.circuits.example_ringmod_transceiver import Transceiver
   from gpdk.technology import get_technology

   L = get_technology().LAYER
   output = Path(__file__).resolve().parent / "local"
   output.mkdir(exist_ok=True)

   # Add a 10 µm square every 20 µm across the transceiver.
   square = fp.el.Rect(width=10, height=10, center=(0, 0), layer=L.FLYLINE_MARK)
   grid = square.new_array(
       cols=430, rows=52, col_width=20, row_height=20,
       reposition_origin=fp.Alignment.BOTTOM_LEFT,
   ).translated(-300, -100)
   layout = fp.Device(name="transceiver_fill", content=[Transceiver(), grid])
   fp.export_gds(layout, file=output / "tx_before.gds")
   device = fp.import_from_gds(file=output / "tx_before.gds")

   # Pass only the surviving squares to the next layer.
   layers = [L.FWG_CLD, L.MT_DRW, L.M1_DRW, L.FIBTGT_NOTE, L.M1KO_DRW]
   fill = device.polygon_set(layer=L.FLYLINE_MARK, union=False)
   target = L.ERROR_MARK
   for layer in layers:
       obstacles = device.polygon_set(layer=layer, union=False)
       fill = dummy_exclude(
           obstacles=obstacles, input_dummies=fill, output_layer=target
       )
       print(layer, len(fill.polygons))
       if layer == L.FWG_CLD:
           cladding_only = fill
       target = L.FLYLINE_MARK if target == L.ERROR_MARK else L.ERROR_MARK

   # Five passes leave the retained squares on ERROR_MARK.
   filtered = device.layers_excluded(layers=[L.FLYLINE_MARK]).with_patches(fill)
   fp.export_gds(filtered, file=output / "tx_after.gds")


   # Clip only the previews, keeping the full layout in the GDS.
   def preview(name, center, visible, squares, width=320, height=200):
       window = fp.el.Rect(width=width, height=height, center=center, layer=L.ERROR_MARK)
       parts = []
       for layer in visible + [L.ERROR_MARK]:
           source = squares if layer == L.ERROR_MARK else device.polygon_set(layer=layer)
           clipped = fp.el.PolygonSet.boolean_and(source, window, layer=layer)
           parts.append(fp.el.Group(clipped))
       fp.plot(fp.Device(name=name, content=parts))


   metal = [L.MT_DRW, L.M1_DRW]
   preview("cladding_only", (2200, 400), metal, cladding_only)
   preview("metal_clear", (2200, 400), metal, fill)

   # Inspect the last ring modulator and its three bond pads.
   ring_layers = metal + [L.VIA1_DRW, L.FWG_CLD, L.FWG_COR]
   preview("ring_modulator", (3490, 635), ring_layers, fill, width=420, height=320)

Inspecting the Metal Routing
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. figure:: ../image/dummy_metal_before.png
   :align: center
   :width: 640px
   :alt: Fill squares overlap four horizontal MT traces and a vertical M1 trace.

   After the cladding pass, follow the column of squares centered at
   x = 2,145 µm. It runs directly over the vertical M1 trace.

.. figure:: ../image/dummy_metal_after.png
   :align: center
   :width: 640px
   :alt: The same crossing with clear channels along both metal layers.

   After all five passes, the column is gone. Four horizontal gaps
   also follow the MT traces. Squares between the traces remain.

Inspecting the Ring Modulator
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. figure:: ../image/dummy_ring.png
   :align: center
   :width: 640px
   :alt: Three bond pads above a ring modulator with a bent waveguide on the left and metal traces below.

   Follow the waveguide as it bends down between the left and center
   pads. The fill stops along the bend and resumes in the open space
   beside it. Below the ring, the diagonal MT trace and the vertical
   M1 trace leave two distinct gaps in the array.

For an existing GDS, start at ``fp.import_from_gds()`` with your input
file and select the obstacle layers required by your process. Reserve
both working layers for fill. The example alternates between them in
memory and adds the result to the layout only once. Five passes end on
``ERROR_MARK``, while an even number ends on ``FLYLINE_MARK``. Check the
final layer assignment against your fill specification before export.
