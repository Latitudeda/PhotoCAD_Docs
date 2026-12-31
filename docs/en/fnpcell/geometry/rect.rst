Rect
====

``fp.g.Rect`` creates a rectangular shape without assigning it to a layer.
GPDK uses it for electrical pins, optical ports, and vias. To create a
polygon, pass the shape and a layer to ``fp.el.Polygon``. You can also create a
:ref:`Rect element <api_elem_rect>` directly.
The class definition is in ``fnpcell`` > ``geometry`` > ``rect.pyi``.

Parameters
----------

.. list-table::
   :header-rows: 1
   :widths: 20 20 25 35

   * - Parameter
     - Type
     - Example
     - Description
   * - ``width``
     - ``float``
     - ``12``
     - Positive width in layout units.
   * - ``height``
     - ``float``
     - ``6``
     - Positive height in layout units.
   * - ``corner_radius``
     - ``float`` or sequence of floats
     - ``(0, 0, 2, 2)``
     - Corner radii in layout units. A radius of ``0`` leaves a corner
       square. Defaults to ``0`` for all four corners.
   * - ``bottom_left``
     - Coordinate pair or ``None``
     - ``(11, 7)``
     - Bottom-left corner of the rectangle before rounding or rotation.
   * - ``center``
     - Coordinate pair or ``None``
     - ``(0, -2)``
     - Center of the rectangle.
   * - ``transform``
     - ``Affine2D``
     - ``fp.rotate(degrees=30)``
     - Transform applied in local coordinates before placement. Defaults
       to the identity transform.

Specify either ``center`` or ``bottom_left`` to place the rectangle.
The ``origin`` argument is deprecated. Use ``center`` instead.

For ``corner_radius``, a single number or a one-item sequence sets the same
radius at every corner. Four values apply to the top left, bottom left,
bottom right, and top right, in that order. Two values repeat across
opposite corners, so ``(a, b)`` is equivalent to ``(a, b, a, b)``.

Basic Usage
-----------

The first example translates a rectangle to the pin position and passes it
to ``fp.Pin`` as its ``shape``. The second uses ``bottom_left`` and rounds all
four corners. The third rounds only the two corners on the right. The last
uses ``transform`` to rotate the rectangle 30 degrees about its center.

The first figure plots the boundary points returned by ``shape_points``.
For the second figure, ``RectPattern`` uses ``fp.el.Polygon`` to draw
the same four outlines on M1.

Save the example as a Python script and run it to export a GDS file in the
``local`` folder next to the script.

.. code-block:: python

   from typing import Sequence

   import fnpcell.all as fp
   import matplotlib.pyplot as plt
   from gpdk.technology import get_technology

   TECH = get_technology()
   library = fp.Library()

   # Move a centered rectangle to the electrical pin position
   pin_position = (0, 10)
   pin_shape = fp.g.Rect(width=12, height=6, center=(0, 0)).translated(*pin_position)
   pin = fp.Pin(
       name="ep_1",
       position=pin_position,
       degrees=90,
       shape=pin_shape,
       metal_line_type=TECH.METAL.M1.W20,
   )

   # Place the rectangle by its bottom-left corner and round all four corners
   rounded = fp.g.Rect(
       width=12,
       height=6,
       bottom_left=(11, 7),
       corner_radius=2,
   )

   # Round only the bottom-right and top-right corners
   rounded_right = fp.g.Rect(
       width=12,
       height=6,
       center=(0, -2),
       corner_radius=(0, 0, 2, 2),
   )

   # Rotate the rectangle about its center
   rotated = fp.g.Rect(
       width=12,
       height=6,
       center=(17, -2),
       transform=fp.rotate(degrees=30),
   )

   examples = (
       ("Pin shape", pin.shape),
       ("All corners rounded", rounded),
       ("Right corners rounded", rounded_right),
       ("Rotated 30°", rotated),
   )

   # Plot the closed boundaries returned by shape_points
   fig, ax = plt.subplots(num=2, figsize=(8, 5))
   for label, shape in examples:
       x, y = zip(*shape.shape_points)
       ax.plot(x, y, "o-", markersize=2.5, linewidth=1, label=label)
   ax.set(title="Rect boundary points", xlabel="X", ylabel="Y", aspect="equal")
   ax.legend(loc="center left", bbox_to_anchor=(1, 0.5))
   fig.tight_layout()


   class RectPattern(fp.PCell):
       shapes: Sequence[fp.IShape] = fp.SequenceParam()
       layer: fp.ILayer = fp.LayerParam()

       def build(self):
           insts, elems, ports = super().build()
           for shape in self.shapes:
               elems += fp.el.Polygon(shape, layer=self.layer)
           return insts, elems, ports


   # Convert the four shapes to polygons on M1
   device = RectPattern(
       name="geometry_rect_examples",
       shapes=[shape for _, shape in examples],
       layer=TECH.LAYER.M1_DRW,
   )
   output_file = TECH.OUTPUT.local_output_file(__file__)

   library += device
   with plt.ion():
       fp.export_gds(library, file=output_file)
       fp.plot(library)
   plt.show()

.. image:: ../image/geo_rect_points.png
   :alt: Boundary points of the pin shape, two rounded rectangles, and a rotated rectangle
   :align: center
   :width: 640px

.. image:: ../image/geo_rect_basic.png
   :alt: Four rectangles on the M1 layer with square, rounded, and rotated outlines
   :align: center
   :width: 640px
