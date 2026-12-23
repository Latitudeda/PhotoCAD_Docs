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
Pass a shape to ``fp.el.Polygon`` to draw it on a layer, or pass it directly
to ``inverted()`` to set the boundary of the operation.

Basic Usage
-----------

The first mark uses six vertices to form an L. The second uses ``transform``
and ``origin`` to place a rotated copy in the opposite corner. The example
then builds a rectangular ``Shape`` from ``fp.get_bounding_box()`` and calls
``inverted()`` to keep the area inside the rectangle that the marks leave
uncovered.

The first figure shows the vertices and the dashed boundary. The second
shows the original marks on the left and the inverted pattern on the right.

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
   marks = fp.Device(
       name="corner_marks",
       content=[fp.el.Polygon(mark, layer=layer) for mark in (lower, upper)],
   )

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

   # Move the result to the right for the layout preview
   device = fp.Device(
       name="geometry_shape_examples",
       content=[marks, inverted.translated(16, 0)],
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
