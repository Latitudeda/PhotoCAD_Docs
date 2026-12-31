Shape
=====

``fp.g.Shape`` creates a closed outline from an ordered sequence of vertices.
GPDK's ``example_boolean_ops.py`` uses a rectangular ``Shape`` to limit an
inversion to the bounding box of a device. ``fp.g.Shape`` and
:doc:`fp.g.Polygon <polygon>` refer to the same class.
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
     - Local vertices in boundary order. The outline closes automatically.
   * - ``origin``
     - Coordinate pair or ``None``
     - ``(12, 8)``
     - Position of the local origin after placement. Defaults to ``(0, 0)``.
   * - ``transform``
     - ``Affine2D``
     - ``fp.rotate(degrees=180)``
     - Transform applied to the vertices before placement at ``origin``.
       Defaults to the identity transform.

``shape_points`` returns the vertices after transformation and placement.
Pass a shape and a layer to ``fp.el.Polygon`` to create a layout element.
You can also pass the shape directly to ``inverted()`` as a boundary.

Basic Usage
-----------

The first mark uses six vertices to form an L. The second uses ``transform``
and ``origin`` to place a rotated copy in the opposite corner. ``CornerMarks``
converts the two shapes to polygons on M1. The example uses
``fp.get_bounding_box(marks)`` to define the rectangular boundary for
``inverted()``.

The first figure shows the vertices and the dashed boundary. In the
second figure, ``MarkComparison`` places the inverted pattern 4 µm to the
right of the original marks.

Save the example as a Python script and run it to export a GDS file in the
``local`` folder next to the script.

.. code-block:: python

   import fnpcell.all as fp
   import matplotlib.pyplot as plt
   from gpdk.technology import get_technology

   TECH = get_technology()
   layer = TECH.LAYER.M1_DRW
   library = fp.Library()

   # Place two L-shaped marks in opposite corners
   points = [(0, 0), (6, 0), (6, 2), (2, 2), (2, 6), (0, 6)]
   lower = fp.g.Shape(raw_shape_points=points)
   upper = fp.g.Shape(points, transform=fp.rotate(degrees=180), origin=(12, 8))


   class CornerMarks(fp.PCell):
       lower: fp.IShape = fp.ShapeParam()
       upper: fp.IShape = fp.ShapeParam()
       layer: fp.ILayer = fp.LayerParam()

       def build(self):
           insts, elems, ports = super().build()
           elems += fp.el.Polygon(self.lower, layer=self.layer)
           elems += fp.el.Polygon(self.upper, layer=self.layer)
           return insts, elems, ports


   marks = CornerMarks(name="corner_marks", lower=lower, upper=upper, layer=layer)

   # Use the device bounds to define the inversion boundary
   (x_min, y_min), (x_max, y_max) = fp.get_bounding_box(marks)
   boundary = fp.g.Shape([
       (x_min, y_min), (x_max, y_min), (x_max, y_max), (x_min, y_max),
   ])
   inverted = marks.polygon_set(layer=layer).inverted(boundary)

   # Compare the two marks with the area left inside the boundary
   fig, axes = plt.subplots(1, 2, num=2, figsize=(8, 3.6), sharey=True)
   for ax, title, shapes in (
       (axes[0], "Corner marks", (lower, upper)),
       (axes[1], "Inverted marks", inverted.region.shapes),
   ):
       x, y = zip(*boundary.shape_points)
       ax.plot(x, y, "--", color="0.5")
       for shape in shapes:
           x, y = zip(*shape.shape_points)
           ax.fill(x, y, color="C0", alpha=0.15)
           ax.plot(x, y, "o-", color="C0", markersize=4)
       ax.set(title=title, xlabel="X", aspect="equal")
   axes[0].set_ylabel("Y")
   fig.tight_layout()


   class MarkComparison(fp.PCell):
       marks: fp.IDevice = fp.DeviceParam()
       inverted: fp.IPolygonSet = fp.Param()
       gap: float = fp.NonNegFloatParam(default=4)

       def build(self):
           insts, elems, ports = super().build()
           (x0, _), (x1, _) = fp.get_bounding_box(self.marks)
           insts += self.marks
           elems += self.inverted.translated(x1 - x0 + self.gap, 0)
           return insts, elems, ports


   device = MarkComparison(
       name="geometry_shape_examples",
       marks=marks, inverted=inverted,
   )
   output_file = TECH.OUTPUT.local_output_file(__file__)

   library += device
   with plt.ion():
       fp.export_gds(library, file=output_file)
       fp.plot(library)
   plt.show()

.. image:: ../image/geo_shape_points.png
   :alt: Two L-shaped marks and their inverse inside the same dashed bounding rectangle
   :align: center
   :width: 640px

.. image:: ../image/geo_shape_basic.png
   :alt: M1 layout with two corner marks on the left and their inverted pattern on the right
   :align: center
   :width: 640px
