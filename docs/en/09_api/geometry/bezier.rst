Bezier
======

``fp.g.Bezier`` creates a centerline from a start point, intermediate control
points, and an end point. GPDK's ``BendBezier`` passes this centerline to a
waveguide type. The class definition is in ``fnpcell`` > ``geometry`` >
``bezier.pyi``.

Parameters
----------

.. list-table::
   :header-rows: 1
   :widths: 20 20 25 35

   * - Parameter
     - Type
     - Example
     - Description
   * - ``start``
     - Coordinate pair
     - ``(0, 8)``
     - Start point in local coordinates.
   * - ``controls``
     - Sequence of coordinate pairs
     - ``[(9, 19)]``
     - Intermediate control points, in order from start to end.
   * - ``end``
     - Coordinate pair
     - ``(18, 8)``
     - End point in local coordinates.
   * - ``origin``
     - Coordinate pair or ``None``
     - ``(12, -11)``
     - Placement offset applied after ``transform``. Defaults to ``(0, 0)``.
   * - ``transform``
     - ``Affine2D``
     - ``fp.rotate(degrees=90)``
     - Transform applied to the local coordinates. Defaults to the identity transform.
   * - ``on_grid``
     - ``bool``
     - ``True``
     - Snaps samples to the export grid before adding tangent helper points. Defaults to ``False``.

One intermediate control point gives a quadratic curve, and two give a
cubic curve. The curve is sampled automatically, and ``curve_points``
returns the placed sample coordinates.

Basic Usage
-----------

The first two examples use one and two control points. The third rotates
the curve and places it with ``origin``. The last sets ``on_grid=True``:
its start point at ``(28.00027, -9.00032)`` is sampled at ``(28.0, -9.0)``.
The first figure uses Matplotlib to mark the points returned by
``curve_points``. The second uses ``fp.el.Curve`` and ``fp.plot`` to show
the layout preview.

Save the example as a Python script and run it to export a GDS file in the
``local`` folder next to the script.

.. code-block:: python

   import fnpcell.all as fp
   import matplotlib.pyplot as plt
   from gpdk.technology import get_technology

   TECH = get_technology()
   library = fp.Library()

   # Quadratic Bezier with one control point
   quadratic = fp.g.Bezier(start=(0, 8), controls=[(9, 19)], end=(18, 8))

   # Cubic Bezier with two control points
   cubic = fp.g.Bezier(start=(28, 8), controls=[(28, 20), (46, 20)], end=(46, 8))

   # Rotate in local coordinates, then apply the placement offset
   placed = fp.g.Bezier(
       start=(0, 0),
       controls=[(6, 8)],
       end=(12, 0),
       origin=(12, -11),
       transform=fp.rotate(degrees=90),
   )

   # Snap samples from off-grid coordinates to the export grid
   on_grid = fp.g.Bezier(
       start=(28.00027, -9.00032),
       controls=[(37.00011, 1.00038)],
       end=(46.00033, -9.00026),
       on_grid=True,
   )

   examples = (
       ("Quadratic", quadratic),
       ("Cubic", cubic),
       ("Rotated and placed", placed),
       ("On grid", on_grid),
   )

   # Plot the sampled coordinates in a separate figure from PhotoCAD's figure 1
   fig, ax = plt.subplots(num=2, figsize=(8, 5))
   for label, bezier in examples:
       points = bezier.curve_points
       x, y = zip(*points)
       ax.plot(x, y, "o-", markersize=2, linewidth=1, label=f"{label} ({len(points)})")
   ax.set(title="Bezier sample points", xlabel="X", ylabel="Y", aspect="equal")
   ax.legend(loc="center left", bbox_to_anchor=(1, 0.5))
   fig.tight_layout()

   # Preview the curves as layout elements
   device = fp.Device(
       name="geometry_bezier_examples",
       content=[
           fp.el.Curve(bezier, stroke_width=0.6, layer=TECH.LAYER.FWG_COR)
           for _, bezier in examples
       ],
   )
   output_file = TECH.OUTPUT.local_output_file(__file__)

   library += device
   with plt.ion():
       fp.export_gds(library, file=output_file)
       fp.plot(library)
   plt.show()

.. image:: ../image/geo_bezier_points.png
   :alt: Sample points for the quadratic, cubic, placed, and grid-aligned Bezier curves
   :align: center
   :width: 640px

.. image:: ../image/geo_bezier_basic.png
   :alt: Layout preview of the four Bezier examples as fixed-width elements
   :align: center
   :width: 640px
