EulerBend
=========

``fp.g.EulerBend`` creates a bend centerline with Euler spiral transitions.
Depending on the transition settings, the two spirals can meet directly or
join a circular section. GPDK's ``BendEuler`` passes this centerline to a
waveguide type. The class definition is in ``fnpcell`` > ``geometry`` >
``euler_bend.pyi``.

Parameters
----------

.. list-table::
   :header-rows: 1
   :widths: 20 20 25 35

   * - Parameter
     - Type
     - Example
     - Description
   * - ``radius_min``
     - ``float``
     - ``8``
     - Positive minimum bend radius in layout units. An angular limit can
       make the actual minimum radius larger.
   * - ``degrees``
     - ``float`` or ``None``
     - ``90``
     - Turning angle in degrees.
   * - ``radians``
     - ``float`` or ``None``
     - ``-math.pi / 2``
     - Turning angle in radians.
   * - ``p``
     - ``float`` or ``None``
     - ``0.5``
     - Controls how much of the turn uses Euler transitions. The range is
       ``0`` for a circular bend through ``1`` for a bend made entirely of Euler transitions.
   * - ``l_max``
     - ``float`` or ``None``
     - ``3``
     - Maximum length of the Euler transition in each half of the bend, in layout units.
   * - ``degrees_max``
     - ``float`` or ``None``
     - ``30``
     - Maximum turn of the Euler transition in each half of the bend, in degrees.
   * - ``radians_max``
     - ``float`` or ``None``
     - ``math.pi / 3``
     - Maximum turn of the Euler transition in each half of the bend, in radians.
   * - ``angle_step``
     - ``float`` or ``None``
     - ``math.radians(15)``
     - Positive angular sampling step in radians. Use ``None`` for default sampling.
   * - ``origin``
     - Coordinate pair or ``None``
     - ``(23, 0)``
     - Placement offset applied after ``transform``. Defaults to ``(0, 0)``.
   * - ``transform``
     - ``Affine2D``
     - ``fp.rotate(degrees=90)``
     - Transform applied in local bend coordinates. Defaults to the identity transform.

The turning angle is normalized to within 180 degrees and must be nonzero
after normalization. Positive turns go counterclockwise and negative turns
go clockwise. Use radians or degrees to specify the turn. When both are
given, radians take precedence. This also applies to the angular limit.

Use ``p``, ``l_max``, or one of the angular limit parameters to set the
transition. With none of them set, the bend uses ``p=1``. Use
``actual_radius_min`` and ``radius_eff`` to read the resulting minimum and
effective radii, respectively.

Basic Usage
-----------

The first example creates a 90-degree bend with default transitions. The
next two set ``p=0.5`` and use ``l_max`` on a clockwise bend, respectively.
Two separate examples then set the angular limit in degrees and radians.
In the radian example, the 60-degree limit exceeds half of the 90-degree
turn, so the actual minimum radius increases from ``8`` to about ``9.24``.
The last two examples show coarser sampling and a rotated bend at a new
location.

The first figure marks the points returned by ``curve_points``. The second
shows how ``EulerBendPattern`` draws the same bends with ``fp.el.Curve``.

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

   # 90-degree bend with default transitions and sampling
   bend_default = fp.g.EulerBend(radius_min=8, degrees=90)

   # Euler transitions with a circular middle section
   bend_with_p = fp.g.EulerBend(
       radius_min=8,
       degrees=90,
       p=0.5,
       origin=(23, 0),
   )

   # Limit the transition length on a clockwise bend
   bend_length_limit = fp.g.EulerBend(
       radius_min=8,
       radians=-math.pi / 2,
       l_max=3,
       origin=(45, 13),
   )

   # Set a 30-degree transition limit in each half of the bend
   bend_degrees_limit = fp.g.EulerBend(
       radius_min=8,
       degrees=90,
       degrees_max=30,
       origin=(66, 0),
   )

   # Set a radian limit greater than half the turn
   bend_radians_limit = fp.g.EulerBend(
       radius_min=8,
       degrees=90,
       radians_max=math.pi / 3,
       origin=(0, -24),
   )
   print(f"Actual minimum radius: {bend_radians_limit.actual_radius_min:.4f}")

   # Same radius and angle as the first bend, with coarser sampling
   bend_coarse = fp.g.EulerBend(
       radius_min=8,
       degrees=90,
       angle_step=math.radians(15),
       origin=(24, -24),
   )

   # Rotate the bend in local coordinates, then place it
   rotated_bend = fp.g.EulerBend(
       radius_min=8,
       degrees=90,
       origin=(64.00027, -24.00032),
       transform=fp.rotate(degrees=90),
   )

   examples = (
       ("Default 90-degree bend", bend_default),
       ("p = 0.5", bend_with_p),
       ("Clockwise, l_max = 3", bend_length_limit),
       ("degrees_max = 30", bend_degrees_limit),
       ("radians_max = pi / 3", bend_radians_limit),
       ("15-degree step", bend_coarse),
       ("Rotated and placed", rotated_bend),
   )

   # Plot the sampled coordinates in a separate figure from PhotoCAD's figure 1
   fig, ax = plt.subplots(num=2, figsize=(10, 5))
   for label, bend in examples:
       points = bend.curve_points
       x, y = zip(*points)
       ax.plot(x, y, "o-", markersize=2, linewidth=1, label=f"{label} ({len(points)})")
   ax.set(title="EulerBend sample points", xlabel="X", ylabel="Y", aspect="equal")
   ax.legend(loc="center left", bbox_to_anchor=(1, 0.5))
   fig.tight_layout()


   class EulerBendPattern(fp.PCell):
       bends: Sequence[fp.ICurve] = fp.SequenceParam()
       stroke_width: float = fp.PositiveFloatParam(default=0.6)

       def build(self):
           insts, elems, ports = super().build()
           for bend in self.bends:
               elems += fp.el.Curve(bend, stroke_width=self.stroke_width, layer=TECH.LAYER.FWG_COR)
           return insts, elems, ports


   # Export and preview the bends as layout elements
   device = EulerBendPattern(
       name="geometry_euler_bend_examples",
       bends=[bend for _, bend in examples],
   )
   output_file = TECH.OUTPUT.local_output_file(__file__)

   library += device
   with plt.ion():
       fp.export_gds(library, file=output_file)
       fp.plot(library)
   plt.show()

.. image:: ../image/geo_euler_bend_points.png
   :alt: Sample points for seven Euler bends with different transitions, sampling, and placement
   :align: center
   :width: 640px

.. image:: ../image/geo_euler_bend_basic.png
   :alt: Layout preview of the seven Euler bends as fixed-width elements
   :align: center
   :width: 640px
