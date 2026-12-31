CosineBend
==========

``fp.g.CosineBend`` creates a bend centerline with cosine curvature
transitions. GPDK's ``curvature_util.py`` uses it to compare the curvature of
bends with different ``p`` values. The class definition is in ``fnpcell`` >
``geometry`` > ``cosine_bend.pyi``.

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
     - Minimum bend radius. Use a positive value in layout units.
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
     - Controls how much of the bend uses cosine transitions. Values range from
       ``0`` for the circular limit to ``1`` for a bend made entirely of cosine transitions.
   * - ``l_max``
     - ``float`` or ``None``
     - ``3``
     - Maximum length of the cosine transition in each half of the bend, in layout units.
   * - ``angle_step``
     - ``float`` or ``None``
     - ``math.radians(15)``
     - Positive angular step in radians. Use ``None`` for default sampling.
       Larger steps can also shift the sampled endpoint.
   * - ``origin``
     - Coordinate pair or ``None``
     - ``(22, 0)``
     - Placement offset applied after ``transform``. Defaults to ``(0, 0)``.
   * - ``transform``
     - ``Affine2D``
     - ``fp.rotate(degrees=90)``
     - Transform applied in local bend coordinates. Defaults to the identity transform.

Supply a nonzero turning angle. Radians take precedence when both units are
given. The angle is normalized to a turn within 180 degrees. Positive turns
go counterclockwise and negative turns go clockwise. Use either ``p`` or
``l_max`` to set the cosine transitions. Omitting both gives the same bend as
``p=1``.

Basic Usage
-----------

The first example creates a 90-degree bend with default transitions and
sampling. The second sets ``p=0.5``. The third sets ``l_max`` and uses a
negative angle in radians for a clockwise bend. The fourth repeats the
first bend's radius and angle with a larger ``angle_step``. The last uses
``transform`` to rotate the bend and ``origin`` to place it.

The first figure marks the points returned by ``curve_points``. The second
shows how ``CosineBendPattern`` draws the same bends with ``fp.el.Curve``.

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
   bend_default = fp.g.CosineBend(radius_min=8, degrees=90)

   # Cosine transitions with a circular middle section
   bend_with_p = fp.g.CosineBend(
       radius_min=8,
       degrees=90,
       p=0.5,
       origin=(22, 0),
   )

   # Limit the transition length on a clockwise bend
   bend_with_limit = fp.g.CosineBend(
       radius_min=8,
       radians=-math.pi / 2,
       l_max=3,
       origin=(44, 12),
   )

   # Same radius and angle as the first bend, with coarser sampling
   bend_coarse = fp.g.CosineBend(
       radius_min=8,
       degrees=90,
       angle_step=math.radians(15),
       origin=(0, -23),
   )

   # Rotate the bend in local coordinates, then place it
   rotated_bend = fp.g.CosineBend(
       radius_min=8,
       degrees=90,
       origin=(39.00027, -23.00032),
       transform=fp.rotate(degrees=90),
   )

   examples = (
       ("Default 90-degree bend", bend_default),
       ("p = 0.5", bend_with_p),
       ("Clockwise, l_max = 3", bend_with_limit),
       ("15-degree step", bend_coarse),
       ("Rotated and placed", rotated_bend),
   )

   # Plot the sampled coordinates in a separate figure from PhotoCAD's figure 1
   fig, ax = plt.subplots(num=2, figsize=(9, 5))
   for label, bend in examples:
       points = bend.curve_points
       x, y = zip(*points)
       ax.plot(x, y, "o-", markersize=2, linewidth=1, label=f"{label} ({len(points)})")
   ax.set(title="CosineBend sample points", xlabel="X", ylabel="Y", aspect="equal")
   ax.legend(loc="center left", bbox_to_anchor=(1, 0.5))
   fig.tight_layout()


   class CosineBendPattern(fp.PCell):
       bends: Sequence[fp.ICurve] = fp.SequenceParam()
       stroke_width: float = fp.PositiveFloatParam(default=0.6)

       def build(self):
           insts, elems, ports = super().build()
           for bend in self.bends:
               elems += fp.el.Curve(bend, stroke_width=self.stroke_width, layer=TECH.LAYER.FWG_COR)
           return insts, elems, ports


   # Preview the bends as layout elements
   device = CosineBendPattern(
       name="geometry_cosine_bend_examples",
       bends=[bend for _, bend in examples],
   )
   output_file = TECH.OUTPUT.local_output_file(__file__)

   library += device
   with plt.ion():
       fp.export_gds(library, file=output_file)
       fp.plot(library)
   plt.show()

.. image:: ../image/geo_cosine_bend_points.png
   :alt: Sample points for the five cosine bends with different transitions, sampling, and placement
   :align: center
   :width: 640px

.. image:: ../image/geo_cosine_bend_basic.png
   :alt: Layout preview of the five cosine bends as fixed-width elements
   :align: center
   :width: 640px
