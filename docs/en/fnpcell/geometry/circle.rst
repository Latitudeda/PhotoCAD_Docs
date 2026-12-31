Circle
======

``fp.g.Circle`` creates a circular shape or a sector from a radius and an
angular range. The :ref:`Circle element <api_elem_circle>` uses this shape to
draw on a technology layer. The class definition is in ``fnpcell`` >
``geometry`` > ``circle.pyi``.

Parameters
----------

.. list-table::
   :header-rows: 1
   :widths: 20 20 25 35

   * - Parameter
     - Type
     - Example
     - Description
   * - ``radius``
     - ``float``
     - ``8``
     - Positive radius in layout units.
   * - ``initial_radians``
     - ``float`` or ``None``
     - ``math.pi / 6``
     - Start angle in radians. Defaults to zero if neither start angle is set.
   * - ``initial_degrees``
     - ``float`` or ``None``
     - ``20``
     - Start angle in degrees.
   * - ``final_radians``
     - ``float`` or ``None``
     - ``-math.pi / 2``
     - End angle in radians. Defaults to ``2 * math.pi`` if neither end angle is set.
   * - ``final_degrees``
     - ``float`` or ``None``
     - ``150``
     - End angle in degrees.
   * - ``angle_step``
     - ``float`` or ``None``
     - ``math.radians(30)``
     - Positive angular sampling step in radians. Use ``None`` for automatic sampling.
   * - ``origin``
     - Coordinate pair or ``None``
     - ``(20, 0)``
     - Placement offset for the center. Defaults to ``(0, 0)``.
   * - ``transform``
     - ``Affine2D``
     - ``fp.translate(20, -19)``
     - Transform applied to the shape. Defaults to the identity transform.

Radians take precedence if both units are supplied for the same endpoint.
Increasing angles sweep counterclockwise, and decreasing angles sweep
clockwise. Omitting both endpoints gives a full circle. A sector's boundary
includes the center to close the shape along the two radial edges.

Basic Usage
-----------

The first example creates a full circle. The second defines a sector in
degrees and places it with ``origin``. The third uses radians for a clockwise
sector and translates it with ``transform``. The last uses the same radius
as the first circle and sets ``angle_step`` with ``math.radians(30)`` for
coarser sampling.

The first figure marks the vertices returned by ``shape_points`` and connects
them into closed outlines. In the second figure, ``CirclePattern`` uses
``fp.el.Polygon`` to convert the same shapes to polygons on ``FWG_COR``.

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

   # Full circle with automatic sampling
   circle = fp.g.Circle(radius=8)

   # Counterclockwise sector in degrees, placed at origin
   sector_degrees = fp.g.Circle(
       radius=8,
       initial_degrees=20,
       final_degrees=150,
       origin=(20, 0),
   )

   # Clockwise sector in radians, placed by a translation
   sector_radians = fp.g.Circle(
       radius=8,
       initial_radians=math.pi / 6,
       final_radians=-math.pi / 2,
       transform=fp.translate(20, -19),
   )

   # Full circle with a coarser sampling step
   coarse_circle = fp.g.Circle(
       radius=8,
       angle_step=math.radians(30),
       origin=(0, -19),
   )

   examples = (
       ("Full circle", circle),
       ("Sector in degrees", sector_degrees),
       ("Sector in radians", sector_radians),
       ("30-degree step", coarse_circle),
   )

   # Close each outline for plotting and count the original vertices
   fig, ax = plt.subplots(num=2, figsize=(8, 5))
   for label, shape in examples:
       points = shape.shape_points
       x, y = zip(*points, points[0])
       ax.plot(x, y, "o-", markersize=2, linewidth=1, label=f"{label} ({len(points)})")
   ax.set(title="Circle boundary points", xlabel="X", ylabel="Y", aspect="equal")
   ax.legend(loc="center left", bbox_to_anchor=(1, 0.5))
   fig.tight_layout()


   class CirclePattern(fp.PCell):
       shapes: Sequence[fp.IShape] = fp.SequenceParam()
       layer: fp.ILayer = fp.LayerParam()

       def build(self):
           insts, elems, ports = super().build()
           for shape in self.shapes:
               elems += fp.el.Polygon(shape, layer=self.layer)
           return insts, elems, ports


   # Convert the four shapes to polygons on FWG_COR
   device = CirclePattern(
       name="geometry_circle_examples",
       shapes=[shape for _, shape in examples],
       layer=TECH.LAYER.FWG_COR,
   )
   output_file = TECH.OUTPUT.local_output_file(__file__)

   library += device
   with plt.ion():
       fp.export_gds(library, file=output_file)
       fp.plot(library)
   plt.show()

.. image:: ../image/geo_circle_points.png
   :alt: Closed outlines and sampled vertices of two full circles and two sectors
   :align: center
   :width: 640px

.. image:: ../image/geo_circle_basic.png
   :alt: Layout preview of the two circles and two sectors as filled polygons
   :align: center
   :width: 640px
