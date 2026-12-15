Arc
===

``fp.g.Arc`` creates a circular centerline from a radius and an angular range.
GPDK's ``BendCircular`` passes this centerline to a waveguide type, and
``example_phase_shifter.py`` passes it to a phase-shifter template.
The class definition is in ``fnpcell`` > ``geometry`` > ``arc.pyi``.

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
     - Nonzero radius in layout units. Use a positive radius for a standard arc.
   * - ``initial_radians``
     - ``float`` or ``None``
     - ``math.pi / 6``
     - Start angle in radians. Defaults to zero if neither start angle is set.
   * - ``initial_degrees``
     - ``float`` or ``None``
     - ``0``
     - Start angle in degrees.
   * - ``final_radians``
     - ``float`` or ``None``
     - ``-math.pi / 2``
     - End angle in radians. Defaults to ``2 * math.pi`` if neither end angle is set.
   * - ``final_degrees``
     - ``float`` or ``None``
     - ``120``
     - End angle in degrees.
   * - ``angle_step``
     - ``float`` or ``None``
     - ``math.radians(30)``
     - Positive angular sampling step in radians. Use ``math.radians()`` to
       convert a degree step, or ``None`` for automatic sampling.
   * - ``origin``
     - Coordinate pair or ``None``
     - ``(23, 5)``
     - Center of the arc before any translation from ``transform``. Defaults to ``(0, 0)``.
   * - ``transform``
     - ``Affine2D``
     - ``fp.rotate(degrees=90)``
     - Transform applied in local arc coordinates before placement at ``origin``. Defaults to the identity transform.
   * - ``on_grid``
     - ``bool``
     - ``True``
     - Snaps samples to the export grid before adding tangent helper points. Defaults to ``False``.

Radians take precedence if both units are supplied for the same endpoint.
Increasing angles sweep counterclockwise, and decreasing angles sweep
clockwise. Omitting both endpoints gives a full circle.

Basic Usage
-----------

The first two examples set the angular range in degrees and radians. The
third sets ``angle_step`` with ``math.radians(30)``. The last uses ``origin``,
``transform``, and ``on_grid`` to place and sample the arc. The first plot
marks each point from ``curve_points``. The second shows the layout preview
generated with ``fp.el.Curve`` and ``fp.plot``.

Save the example as a Python script and run it to export a GDS file in the
``local`` folder next to the script.

.. code-block:: python

   import math

   import fnpcell.all as fp
   import matplotlib.pyplot as plt
   from gpdk.technology import get_technology

   TECH = get_technology()
   library = fp.Library()

   # Counterclockwise sweep in degrees with automatic sampling
   arc_degrees = fp.g.Arc(radius=8, final_degrees=120)

   # Clockwise sweep in radians
   arc_radians = fp.g.Arc(
       radius=6,
       initial_radians=math.pi / 6,
       final_radians=-math.pi / 2,
       origin=(23, 5),
   )

   # Same sweep as the first arc, with a 30-degree sampling step
   arc_coarse = fp.g.Arc(
       radius=8,
       initial_degrees=0,
       final_degrees=120,
       angle_step=math.radians(30),
       origin=(0, -15),
   )

   # Rotate the arc and snap its samples to the export grid
   arc_on_grid = fp.g.Arc(
       radius=6.00033,
       final_degrees=90,
       origin=(24.00033, -15.00027),
       transform=fp.rotate(degrees=90),
       on_grid=True,
   )

   examples = (
       ("Degrees, automatic step", arc_degrees),
       ("Radians, clockwise", arc_radians),
       ("30-degree step", arc_coarse),
       ("Rotated, on grid", arc_on_grid),
   )

   # Plot the sampled coordinates in a separate figure from PhotoCAD's figure 1
   fig, ax = plt.subplots(num=2, figsize=(8, 5))
   for label, arc in examples:
       points = arc.curve_points
       x, y = zip(*points)
       ax.plot(x, y, "o-", markersize=3, linewidth=1, label=f"{label} ({len(points)})")
   ax.set(title="Arc sample points", xlabel="X", ylabel="Y", aspect="equal")
   ax.legend(loc="center left", bbox_to_anchor=(1, 0.5))
   fig.tight_layout()

   # Preview the arcs as layout elements
   device = fp.Device(
       name="geometry_arc_examples",
       content=[
           fp.el.Curve(arc, stroke_width=0.6, layer=TECH.LAYER.FWG_COR)
           for _, arc in examples
       ],
   )
   output_file = TECH.OUTPUT.local_output_file(__file__)

   library += device
   with plt.ion():
       fp.export_gds(library, file=output_file)
       fp.plot(library)
   plt.show()

.. image:: ../image/geo_arc_points.png
   :alt: Arc sample points drawn directly, with a marker for each returned coordinate
   :align: center
   :width: 640px

.. image:: ../image/geo_arc_basic.png
   :alt: Arc centerlines illustrating angle units, coarser sampling, and grid-aligned placement
   :align: center
   :width: 640px
