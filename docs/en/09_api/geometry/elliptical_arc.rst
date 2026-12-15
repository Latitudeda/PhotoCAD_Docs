EllipticalArc
=============

``fp.g.EllipticalArc`` creates a centerline with separate radii along the
local X and Y axes. A single radius creates a circular arc. GPDK's
``SBendCircular`` joins two circular arcs made this way to form an S-bend.
The :ref:`EllipticalArc element <api_elem_elliptical_arc>` uses this geometry
to draw a stroked arc on a layer. The class definition is in ``fnpcell`` >
``geometry`` > ``elliptical_arc.pyi``.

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
     - ``float`` or a pair of floats
     - ``(12, 7)``
     - Nonzero radii in layout units. A pair gives the local X and Y radii.
       A single value is used for both axes.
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
     - Positive target angular step in radians. Use ``None`` for default sampling.
   * - ``origin``
     - Coordinate pair or ``None``
     - ``(28, 5)``
     - Center offset applied after ``transform``. Defaults to ``(0, 0)``.
   * - ``transform``
     - ``Affine2D``
     - ``fp.rotate(degrees=90)``
     - Transform applied in local ellipse coordinates. Defaults to the identity transform.
   * - ``on_grid``
     - ``bool``
     - ``True``
     - Snaps samples to the export grid before adding tangent helper points. Defaults to ``False``.

The angles are ellipse parameters. In local coordinates, angle ``t`` in
radians gives ``(rx * cos(t), ry * sin(t))``. Radians take precedence when
both units are supplied for the same endpoint. With positive radii,
increasing angles sweep counterclockwise and decreasing angles sweep
clockwise in local coordinates. Omitting both endpoints gives a full ellipse.

Basic Usage
-----------

The first example sets the two radii and an angular range in degrees. The
second uses a single radius and decreasing radian angles for a clockwise
circular arc. The third repeats the first arc's radii and angles with a
larger ``angle_step``. The last uses ``origin``, ``transform``, and ``on_grid``
to rotate, place, and snap the arc.

The first figure marks the points returned by ``curve_points``. The second
shows the layout preview generated with ``fp.el.Curve`` and ``fp.plot``.

Save the example as a Python script and run it to export a GDS file in the
``local`` folder next to the script.

.. code-block:: python

   import math

   import fnpcell.all as fp
   import matplotlib.pyplot as plt
   from gpdk.technology import get_technology

   TECH = get_technology()
   library = fp.Library()

   # Elliptical arc in degrees with default sampling
   arc_degrees = fp.g.EllipticalArc(
       radius=(12, 7),
       initial_degrees=20,
       final_degrees=150,
   )

   # Clockwise circular arc with a single radius and angles in radians
   arc_radians = fp.g.EllipticalArc(
       radius=8,
       initial_radians=math.pi / 6,
       final_radians=-math.pi / 2,
       origin=(28, 5),
   )

   # Same radii and angles as the first arc, with coarser sampling
   arc_coarse = fp.g.EllipticalArc(
       radius=(12, 7),
       initial_degrees=20,
       final_degrees=150,
       angle_step=math.radians(30),
       origin=(0, -15),
   )

   # Rotate the ellipse and snap the samples to the export grid
   arc_on_grid = fp.g.EllipticalArc(
       radius=(8.00033, 5.00033),
       final_degrees=90,
       origin=(24.00033, -15.00027),
       transform=fp.rotate(degrees=90),
       on_grid=True,
   )

   examples = (
       ("Elliptical arc in degrees", arc_degrees),
       ("Circular arc in radians", arc_radians),
       ("30-degree step", arc_coarse),
       ("Rotated, on grid", arc_on_grid),
   )

   # Plot the sampled coordinates in a separate figure from PhotoCAD's figure 1
   fig, ax = plt.subplots(num=2, figsize=(8, 5))
   for label, arc in examples:
       points = arc.curve_points
       x, y = zip(*points)
       ax.plot(x, y, "o-", markersize=2, linewidth=1, label=f"{label} ({len(points)})")
   ax.set(title="EllipticalArc sample points", xlabel="X", ylabel="Y", aspect="equal")
   ax.legend(loc="center left", bbox_to_anchor=(1, 0.5))
   fig.tight_layout()

   # Export and preview the arcs as layout elements
   device = fp.Device(
       name="geometry_elliptical_arc_examples",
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

.. image:: ../image/geo_elliptical_arc_points.png
   :alt: Sample points for elliptical and circular arcs with different sampling and placement
   :align: center
   :width: 640px

.. image:: ../image/geo_elliptical_arc_basic.png
   :alt: Layout preview of the four arc examples as fixed-width elements
   :align: center
   :width: 640px
