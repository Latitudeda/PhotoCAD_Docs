RegularPolygon
==============

``fp.g.RegularPolygon`` creates a regular polygon from the number of sides
and the length of each side. GPDK's ``ContactHole`` uses
:doc:`fp.el.RegularPolygon <../elem_regular_polygon>` to draw the via.
It passes ``via.shape``, an instance of ``fp.g.RegularPolygon``, to ``fp.Pin``.
The class definition is in ``fnpcell`` > ``geometry`` > ``regular_polygon.pyi``.

Parameters
----------

.. list-table::
   :header-rows: 1
   :widths: 20 20 25 35

   * - Parameter
     - Type
     - Example
     - Description
   * - ``sides``
     - ``int``
     - ``6``
     - Number of sides. Must be at least ``3``.
   * - ``side_length``
     - ``float``
     - ``6``
     - Length of each side in layout units. Must be positive.
   * - ``origin``
     - Coordinate pair or ``None``
     - ``(16, 0)``
     - Center of the polygon before any translation from ``transform``.
       Defaults to ``(0, 0)``.
   * - ``transform``
     - ``Affine2D``
     - ``fp.rotate(degrees=30)``
     - Transform applied in local coordinates before placement at ``origin``.
       Defaults to the identity transform.

If ``width`` is the diameter of the inscribed circle, the side length is
``width * math.tan(math.pi / sides)``. For a regular octagon, this diameter
is the distance between two opposite, parallel sides.

Basic Usage
-----------

The square and the first hexagon have the same ``side_length``. The second
hexagon sits directly below the first and uses ``transform`` to rotate it
30 degrees about its center. The octagon follows the calculation in
``ContactHole`` for a width of 10 layout units.

The first figure marks the vertices returned by ``shape_points`` and connects
the last vertex to the first. In the second figure, ``RegularPolygonPattern``
uses the same four outlines to create polygons on ``FWG_COR``.

Save the example as a Python script and run it to export a GDS file in the
``local`` folder next to the script.

.. code-block:: python

   import math
   from typing import Sequence

   import fnpcell.all as fp
   import matplotlib.pyplot as plt
   from gpdk.technology import get_technology

   TECH = get_technology()
   library = fp.Library()

   # Square centered at the origin
   square = fp.g.RegularPolygon(sides=4, side_length=6)

   # Keep the side length and place a hexagon to the right
   hexagon = fp.g.RegularPolygon(sides=6, side_length=6, origin=(16, 0))

   # Rotate a second hexagon about its center
   rotated_hexagon = fp.g.RegularPolygon(
       sides=6,
       side_length=6,
       origin=(16, -16),
       transform=fp.rotate(degrees=30),
   )

   # Calculate the side length from the width across flats, as in ContactHole
   sides = 8
   width = 10
   octagon = fp.g.RegularPolygon(
       sides=sides,
       side_length=width * math.tan(math.pi / sides),
       origin=(0, -16),
   )

   examples = (
       ("Square", square),
       ("Hexagon", hexagon),
       ("Hexagon at 30°", rotated_hexagon),
       ("Octagon", octagon),
   )

   # Repeat the first vertex only to close the outline in the plot
   fig, ax = plt.subplots(num=2, figsize=(8, 5.5))
   for label, polygon in examples:
       points = polygon.shape_points
       x, y = zip(*points, points[0])
       ax.plot(x, y, "o-", markersize=4, linewidth=1, label=f"{label} ({len(points)} vertices)")
   ax.set(title="RegularPolygon vertices", xlabel="X", ylabel="Y", aspect="equal")
   ax.legend(loc="center left", bbox_to_anchor=(1, 0.5))
   fig.tight_layout()


   class RegularPolygonPattern(fp.PCell):
       shapes: Sequence[fp.IShape] = fp.SequenceParam()
       layer: fp.ILayer = fp.LayerParam()

       def build(self):
           insts, elems, ports = super().build()
           for polygon in self.shapes:
               elems += fp.el.Polygon(polygon, layer=self.layer)
           return insts, elems, ports


   # Convert the four shapes to polygons on FWG_COR
   device = RegularPolygonPattern(
       name="geometry_regular_polygons",
       shapes=[polygon for _, polygon in examples],
       layer=TECH.LAYER.FWG_COR,
   )
   output_file = TECH.OUTPUT.local_output_file(__file__)

   library += device
   with plt.ion():
       fp.export_gds(library, file=output_file)
       fp.plot(library)
   plt.show()

.. image:: ../image/geo_regular_polygon_points.png
   :alt: Vertices of a square, two hexagons 30 degrees apart in orientation, and an octagon
   :align: center
   :width: 640px

.. image:: ../image/geo_regular_polygon_basic.png
   :alt: Layout with a square above an octagon on the left and two hexagons on the right
   :align: center
   :width: 640px
