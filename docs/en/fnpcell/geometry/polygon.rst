Polygon
=======

``fp.g.Polygon`` creates a closed shape from an ordered sequence of vertices.
Pass this shape and a layer to :doc:`fp.el.Polygon <../elem_polygon>` to
create a layout element. The :doc:`Shape <shape>` example uses the same
class to define an inversion boundary from a device's bounding box.
The class definition is in ``fnpcell`` > ``geometry`` > ``shape.pyi``.

Parameters
----------

.. list-table::
   :header-rows: 1
   :widths: 20 20 25 35

   * - Parameter
     - Type
     - Example
     - Description
   * - ``raw_shape_points``
     - Sequence of coordinate pairs
     - ``points``
     - Local vertices in boundary order. Use at least three noncollinear
       points to enclose an area.
   * - ``origin``
     - Coordinate pair or ``None``
     - ``(19, -3)``
     - Translation applied after ``transform``. Defaults to ``(0, 0)``.
   * - ``transform``
     - ``Affine2D``
     - ``fp.rotate(degrees=90)``
     - Transform applied to the local vertices. Defaults to the identity transform.

``shape_points`` returns the vertices after placement and repeats the first
point at the end to close the outline. You can omit this last point from
``raw_shape_points``.

``area`` gives the enclosed area in square layout units. For clockwise
vertices, ``is_clockwise`` is ``True`` and ``signed_area`` is negative.
Reversing the vertex order changes the sign of ``signed_area`` and leaves
``area`` unchanged.

Basic Usage
-----------

The first example defines a trapezoidal taper. The second places a
notched polygon with ``origin``. The third reuses the taper's vertices
and rotates them 90 degrees with ``transform``. The last passes a rectangular
boundary to ``inverted()``, leaving the two regions above and below the taper.

The first figure marks the vertices from ``shape_points`` and shows each
example's area in the legend. The taper and its rotated copy both have
an area of 48. The two parts of the inverted taper have a combined area
of 72 (120 − 48). In the second figure, ``PolygonPattern`` converts
the five shapes to polygon elements on M1.

Save the example as a Python script and run it to export a GDS file in the
``local`` folder next to the script.

.. code-block:: python

   from typing import Sequence

   import fnpcell.all as fp
   import matplotlib.pyplot as plt
   from gpdk.technology import get_technology

   TECH = get_technology()
   layer = TECH.LAYER.M1_DRW
   library = fp.Library()

   # Define a taper with four clockwise vertices
   points = [(0, -3), (0, 3), (12, 1), (12, -1)]
   taper = fp.g.Polygon(raw_shape_points=points)

   # Place a concave polygon to the right of the taper
   notched = fp.g.Polygon(
       raw_shape_points=[
           (0, 0), (12, 0), (12, 6), (9, 6),
           (8, 4), (4, 4), (3, 6), (0, 6),
       ],
       origin=(19, -3),
   )

   # Rotate the same taper 90 degrees before placing it below the original
   rotated = fp.g.Polygon(
       raw_shape_points=points,
       transform=fp.rotate(degrees=90),
       origin=(6, -22),
   )

   # Invert the taper within a 12-by-10 rectangle, then move the result
   boundary = fp.g.Polygon([(0, -5), (12, -5), (12, 5), (0, 5)])
   taper_element = fp.el.Polygon(taper, layer=layer)
   source = fp.el.PolygonSet([taper_element], layer=layer)
   inverted = source.inverted(boundary).translated(19, -16)

   examples = (
       ("Taper", (taper,)),
       ("Notched polygon", (notched,)),
       ("Rotated taper", (rotated,)),
       ("Inverted taper", inverted.region.shapes),
   )

   # Plot the closed outlines and report the total area of each example
   fig, ax = plt.subplots(num=2, figsize=(8, 5.5))
   for index, (label, shapes) in enumerate(examples):
       area = sum(shape.area for shape in shapes)
       for i, shape in enumerate(shapes):
           x, y = zip(*shape.shape_points)
           ax.plot(
               x, y, "o-", color=f"C{index}", markersize=4, linewidth=1,
               label=f"{label} (area = {area:g})" if i == 0 else None,
           )
   ax.set(title="Polygon vertices", xlabel="X", ylabel="Y", aspect="equal")
   ax.legend(loc="center left", bbox_to_anchor=(1, 0.5))
   fig.tight_layout()


   class PolygonPattern(fp.PCell):
       shapes: Sequence[fp.IShape] = fp.SequenceParam()
       layer: fp.ILayer = fp.LayerParam()

       def build(self):
           insts, elems, ports = super().build()
           for shape in self.shapes:
               elems += fp.el.Polygon(shape, layer=self.layer)
           return insts, elems, ports


   # Preview the three polygons and the two parts of the inverted taper
   device = PolygonPattern(
       name="geometry_polygon_examples",
       shapes=[taper, notched, rotated, *inverted.region.shapes],
       layer=layer,
   )
   output_file = TECH.OUTPUT.local_output_file(__file__)

   library += device
   with plt.ion():
       fp.export_gds(library, file=output_file)
       fp.plot(library)
   plt.show()

.. image:: ../image/geo_polygon_points.png
   :alt: Vertices and areas of a taper, a notched polygon, a rotated taper, and the two parts of the inverted taper
   :align: center
   :width: 640px

.. image:: ../image/geo_polygon_basic.png
   :alt: M1 layout with a taper and a notched polygon above a rotated taper and an inverted taper
   :align: center
   :width: 640px
