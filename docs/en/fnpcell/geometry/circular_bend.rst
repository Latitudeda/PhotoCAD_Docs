CircularBend
============

``fp.g.CircularBend`` creates a circular centerline from a radius and a
turning angle. In local coordinates, the bend starts at ``(0, 0)`` and
heads along the positive X axis. Its ``origin`` places the bend's start,
while :doc:`Arc <arc>` uses ``origin`` to place the circle's center. GPDK's
``SMOOTH_CIRCULAR`` uses ``CircularBend`` to round corners in a polyline.
The class definition is in ``fnpcell`` > ``geometry`` > ``circular_bend.pyi``.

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
     - Positive bend radius in layout units.
   * - ``radians``
     - ``float`` or ``None``
     - ``-math.pi / 2``
     - Turning angle in radians.
   * - ``degrees``
     - ``float`` or ``None``
     - ``90``
     - Turning angle in degrees.
   * - ``angle_step``
     - ``float`` or ``None``
     - ``math.radians(30)``
     - Positive target angular step in radians. Use ``None`` for default sampling.
   * - ``origin``
     - Coordinate pair or ``None``
     - ``(20, 8)``
     - Placement offset for the bend's start. Defaults to ``(0, 0)``.
   * - ``transform``
     - ``Affine2D``
     - ``fp.rotate(degrees=90)``
     - Transform applied in local bend coordinates. Defaults to the identity transform.

Supply a nonzero turning angle. A nonzero ``radians`` value takes precedence
over ``degrees``. Positive angles turn counterclockwise, and negative angles
turn clockwise.

Basic Usage
-----------

The first example creates a 90-degree bend with default sampling. The
second uses a negative angle in radians for a clockwise bend. The third
repeats the first bend's radius and angle with a larger ``angle_step``.
The last rotates the bend with ``transform`` and places it with ``origin``.

The first figure marks the points returned by ``curve_points``. The second
shows how ``CircularBendPattern`` draws the same bends with ``fp.el.Curve``.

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

   # Counterclockwise bend in degrees with default sampling
   bend_degrees = fp.g.CircularBend(radius=8, degrees=90)

   # Clockwise bend in radians
   bend_radians = fp.g.CircularBend(
       radius=8,
       radians=-math.pi / 2,
       origin=(20, 8),
   )

   # Same radius and angle as the first bend, with coarser sampling
   bend_coarse = fp.g.CircularBend(
       radius=8,
       degrees=90,
       angle_step=math.radians(30),
       origin=(0, -15),
   )

   # Rotate the bend in local coordinates, then place it
   rotated_bend = fp.g.CircularBend(
       radius=8.00033,
       degrees=90,
       origin=(24.00033, -15.00027),
       transform=fp.rotate(degrees=90),
   )

   examples = (
       ("Degrees, default step", bend_degrees),
       ("Radians, clockwise", bend_radians),
       ("30-degree step", bend_coarse),
       ("Rotated and placed", rotated_bend),
   )

   # Plot the sampled coordinates in a separate figure from PhotoCAD's figure 1
   fig, ax = plt.subplots(num=2, figsize=(8, 5))
   for label, bend in examples:
       points = bend.curve_points
       x, y = zip(*points)
       ax.plot(x, y, "o-", markersize=2, linewidth=1, label=f"{label} ({len(points)})")
   ax.set(title="CircularBend sample points", xlabel="X", ylabel="Y", aspect="equal")
   ax.legend(loc="center left", bbox_to_anchor=(1, 0.5))
   fig.tight_layout()


   class CircularBendPattern(fp.PCell):
       bends: Sequence[fp.ICurve] = fp.SequenceParam()
       stroke_width: float = fp.PositiveFloatParam(default=0.6)

       def build(self):
           insts, elems, ports = super().build()
           for bend in self.bends:
               elems += fp.el.Curve(bend, stroke_width=self.stroke_width, layer=TECH.LAYER.FWG_COR)
           return insts, elems, ports


   # Export and preview the bends as layout elements
   device = CircularBendPattern(
       name="geometry_circular_bend_examples",
       bends=[bend for _, bend in examples],
   )
   output_file = TECH.OUTPUT.local_output_file(__file__)

   library += device
   with plt.ion():
       fp.export_gds(library, file=output_file)
       fp.plot(library)
   plt.show()

.. image:: ../image/geo_circular_bend_points.png
   :alt: Sample points for the four circular bends with different angles, sampling, and placement
   :align: center
   :width: 640px

.. image:: ../image/geo_circular_bend_basic.png
   :alt: Layout preview of the four circular bends as fixed-width elements
   :align: center
   :width: 640px
