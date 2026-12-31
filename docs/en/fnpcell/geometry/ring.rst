Ring
====

``fp.g.Ring`` creates a circular ring or an annular sector. With an inner
radius of zero, it creates a disk or a filled sector. GPDK's
``example_awg.py`` uses the :doc:`Ring element <../elem_ring>` to draw
filled sectors in the coupling regions.
The class definition is in ``fnpcell`` > ``geometry`` > ``ring.pyi``.

Parameters
----------

.. list-table::
   :header-rows: 1
   :widths: 20 20 25 35

   * - Parameter
     - Type
     - Example
     - Description
   * - ``outer_radius``
     - ``float``
     - ``8``
     - Positive outer radius in layout units.
   * - ``inner_radius``
     - ``float``
     - ``4``
     - Radius of the opening. Must be nonnegative and smaller than
       ``outer_radius``. Defaults to ``0``.
   * - ``initial_radians``
     - ``float``, pair, or ``None``
     - ``math.pi / 2``
     - Start angle in radians. Defaults to zero if neither start angle is set.
   * - ``initial_degrees``
     - ``float``, pair, or ``None``
     - ``(60, 30)``
     - Start angle in degrees.
   * - ``final_radians``
     - ``float``, pair, or ``None``
     - ``-math.pi / 2``
     - End angle in radians. Defaults to ``2 * math.pi`` if neither end angle is set.
   * - ``final_degrees``
     - ``float``, pair, or ``None``
     - ``(120, 150)``
     - End angle in degrees.
   * - ``angle_step``
     - ``float`` or ``None``
     - ``math.radians(30)``
     - Positive angular sampling step in radians. Use ``None`` for automatic sampling.
   * - ``origin``
     - Coordinate pair or ``None``
     - ``(0, -24)``
     - Center offset applied after ``transform``. Defaults to ``(0, 0)``.
   * - ``transform``
     - ``Affine2D``
     - ``fp.translate(21, 4)``
     - Transform applied in local ring coordinates. Defaults to the identity transform.

A single angle applies to both arcs. A pair specifies the angles in
``(outer, inner)`` order. Radians take precedence if both units are supplied
for the same endpoint. The start and end angles must differ. Omit both
for a full circle.

Use ``arc_points`` to read the sampled points of the outer arc in local
coordinates, before applying ``transform`` and ``origin``.

Basic Usage
-----------

The first example creates a complete ring. The second omits ``inner_radius``
and translates a filled semicircle with ``transform``. The third follows
GPDK's ``example_elliptical_rings.py``, with the outer arc running from
60° to 120° and the inner arc from 30° to 150°. The last uses decreasing
angles in radians for a clockwise sweep and sets a coarser ``angle_step``.

The first figure uses ``polygon.rings()`` to plot the boundaries after
placement. It draws the outer and inner circles of the complete ring
separately. In the second figure, ``RingPattern`` converts the rings to
polygons on ``FWG_COR``. The short line on the left of the ring joins
the outer and inner boundaries in the polygon outline.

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

   # Complete ring with automatic sampling
   complete_ring = fp.g.Ring(outer_radius=8, inner_radius=4)

   # Omit the inner radius for a filled semicircle
   filled_sector = fp.g.Ring(
       outer_radius=8,
       initial_degrees=180,
       final_degrees=360,
       transform=fp.translate(21, 4),
   )

   # Set the outer and inner angles separately at each end
   paired_angles = fp.g.Ring(
       outer_radius=8,
       inner_radius=4,
       initial_degrees=(60, 30),
       final_degrees=(120, 150),
       origin=(0, -24),
   )

   # Sweep clockwise in radians with a coarser sampling step
   clockwise_sector = fp.g.Ring(
       outer_radius=8,
       inner_radius=4,
       initial_radians=math.pi / 2,
       final_radians=-math.pi / 2,
       angle_step=math.radians(30),
       origin=(17, -20),
   )

   examples = (
       ("Complete ring", complete_ring),
       ("Filled semicircle", filled_sector),
       ("Separate arc angles", paired_angles),
       ("Clockwise, 30° step", clockwise_sector),
   )

   # Plot each closed boundary separately, including the hole in the full ring
   fig, ax = plt.subplots(num=2, figsize=(8, 5.5))
   for index, (label, ring) in enumerate(examples):
       for boundary_index, boundary in enumerate(ring.polygon.rings()):
           x, y = zip(*boundary)
           ax.plot(
               x, y, "o-", color=f"C{index}", markersize=2, linewidth=1,
               label=label if boundary_index == 0 else None,
           )
   ax.set(title="Ring boundary points", xlabel="X", ylabel="Y", aspect="equal")
   ax.legend(loc="center left", bbox_to_anchor=(1, 0.5))
   fig.tight_layout()


   class RingPattern(fp.PCell):
       rings: Sequence[fp.IShape] = fp.SequenceParam()
       layer: fp.ILayer = fp.LayerParam()

       def build(self):
           insts, elems, ports = super().build()
           for ring in self.rings:
               elems += fp.el.Polygon(ring, layer=self.layer)
           return insts, elems, ports


   # Convert the four shapes to polygons on FWG_COR
   device = RingPattern(
       name="geometry_ring_examples",
       rings=[ring for _, ring in examples],
       layer=TECH.LAYER.FWG_COR,
   )
   output_file = TECH.OUTPUT.local_output_file(__file__)

   library += device
   with plt.ion():
       fp.export_gds(library, file=output_file)
       fp.plot(library)
   plt.show()

.. image:: ../image/geo_ring_points.png
   :alt: Separate inner and outer circles, a filled sector outline, and two annular sector outlines
   :align: center
   :width: 640px

.. image:: ../image/geo_ring_basic.png
   :alt: Layout of a complete ring, a filled semicircle, and two annular sectors on the same layer
   :align: center
   :width: 640px
