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
   fp.plot(library)

.. figure:: ../image/dummy_before.png
   :align: center
   :width: 640px
   :alt: An S-shaped waveguide crossing an array of 120 orange fill squares.

   The original array covers the entire fill area. The light blue
   band shows the cladding used for the overlap check.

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

   The dashed box marks the square centered at (28, 20) µm. Only its
   lower right corner overlaps the cladding. No fragment remains.

Applying the Result
-------------------

``with_patches(kept)`` adds the retained fill on ``ERROR_MARK``.
``layers_excluded()`` then removes the entire ``FLYLINE_MARK`` layer.
Reserve that layer for candidate fill and choose a different output
layer. For an existing GDS, match these layer names to your layout.

.. figure:: ../image/dummy_after.png
   :align: center
   :width: 640px
   :alt: The waveguide passes through a gap in the array of 99 retained green squares.

   The script prints ``120 99``. It removes 21 squares and leaves the
   waveguide core and cladding unchanged.

The new library contains only the filtered device. Using a separate
library keeps the original layout out of the final GDS file.
