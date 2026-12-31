EllipticalRing
==============

``fp.g.EllipticalRing`` creates a complete elliptical ring or a ring sector.
The :doc:`EllipticalRing element <../elem_elliptical_ring>` uses this
geometry to draw on a layer. GPDK's grating coupler uses that element for
its grating teeth. The class definition is in ``fnpcell`` > ``geometry`` >
``elliptical_ring.pyi``.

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
     - ``float`` or a pair of floats
     - ``(10, 6)``
     - Positive outer radii along the local X and Y axes. A single value sets both radii.
   * - ``inner_radius``
     - ``float`` or a pair of floats
     - ``(6, 3)``
     - Inner radii along the local X and Y axes. A single value sets both radii.
       Defaults to ``(0, 0)``.
   * - ``initial_radians``
     - ``float``, pair, or ``None``
     - ``math.pi / 3``
     - Start angle in radians. Defaults to zero if neither start angle is set.
   * - ``initial_degrees``
     - ``float``, pair, or ``None``
     - ``(20, 40)``
     - Start angle in degrees.
   * - ``final_radians``
     - ``float``, pair, or ``None``
     - ``-math.pi / 2``
     - End angle in radians. Defaults to ``2 * math.pi`` if neither end angle is set.
   * - ``final_degrees``
     - ``float``, pair, or ``None``
     - ``(160, 140)``
     - End angle in degrees.
   * - ``angle_step``
     - ``float`` or ``None``
     - ``math.radians(30)``
     - Positive target angular step in radians. Use ``None`` for default sampling.
   * - ``origin``
     - Coordinate pair or ``None``
     - ``(26, 0)``
     - Center offset applied after ``transform``. Defaults to ``(0, 0)``.
   * - ``transform``
     - ``Affine2D``
     - ``fp.rotate(degrees=15)``
     - Transform applied in local ring coordinates. Defaults to the identity transform.

For a ring, both inner radii must be positive and smaller than the
corresponding outer radii. Set ``inner_radius=0`` for a filled ellipse or
sector. Each angle is an ellipse parameter, as in
:doc:`EllipticalArc <elliptical_arc>`. A single angle
applies to both boundaries, and a pair gives the angles in ``(outer, inner)``
order. Radians take precedence when both units are supplied for the same
endpoint. Omitting both endpoints gives a full sweep.

Basic Usage
-----------

The first example creates a complete elliptical ring with default sampling.
The second sets a pair of angles for each endpoint in degrees. The third
uses single radii and decreasing angles in radians for a clockwise circular
ring sector. The last repeats the first ring with a larger ``angle_step``
and uses ``transform`` and ``origin`` to rotate and place it.

The first figure marks the sampled vertices of each closed boundary from
``polygon.rings()``. A complete ring has an outer contour and a separate
hole. A ring sector has one closed contour. In the second figure,
``EllipticalRingPattern`` converts the rings to polygons on ``FWG_COR``.
For a complete ring, a line joins the outer contour to the hole in
the polygon outline.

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

   # Complete elliptical ring with default sampling
   ring_complete = fp.g.EllipticalRing(
       outer_radius=(10, 6),
       inner_radius=(6, 3),
   )

   # Separate degree angles for the outer and inner boundaries
   ring_degrees = fp.g.EllipticalRing(
       outer_radius=(10, 6),
       inner_radius=(6, 3),
       initial_degrees=(20, 40),
       final_degrees=(160, 140),
       origin=(26, 0),
   )

   # Clockwise circular ring sector with angles in radians
   ring_radians = fp.g.EllipticalRing(
       outer_radius=8,
       inner_radius=4,
       initial_radians=math.pi / 3,
       final_radians=-math.pi / 2,
       origin=(0, -17),
   )

   # Rotate and place a complete ring with coarser sampling
   ring_coarse = fp.g.EllipticalRing(
       outer_radius=(10, 6),
       inner_radius=(6, 3),
       angle_step=math.radians(30),
       origin=(26, -17),
       transform=fp.rotate(degrees=15),
   )

   examples = (
       ("Complete elliptical ring", ring_complete),
       ("Separate angles in degrees", ring_degrees),
       ("Clockwise sector in radians", ring_radians),
       ("Rotated, 30-degree step", ring_coarse),
   )

   # Plot the contour and any holes as separate closed boundaries
   fig, ax = plt.subplots(num=2, figsize=(8, 5))
   for index, (label, ring) in enumerate(examples):
       for boundary_index, boundary in enumerate(ring.polygon.rings()):
           x, y = zip(*boundary)
           ax.plot(
               x, y, "o-", color=f"C{index}", markersize=2, linewidth=1,
               label=label if boundary_index == 0 else None,
           )
   ax.set(title="EllipticalRing boundary points", xlabel="X", ylabel="Y", aspect="equal")
   ax.legend(loc="center left", bbox_to_anchor=(1, 0.5))
   fig.tight_layout()


   class EllipticalRingPattern(fp.PCell):
       rings: Sequence[fp.IShape] = fp.SequenceParam()
       layer: fp.ILayer = fp.LayerParam()

       def build(self):
           insts, elems, ports = super().build()
           for ring in self.rings:
               elems += fp.el.Polygon(ring, layer=self.layer)
           return insts, elems, ports


   # Convert the four shapes to polygons on FWG_COR
   device = EllipticalRingPattern(
       name="elliptical_ring_examples",
       rings=[ring for _, ring in examples],
       layer=TECH.LAYER.FWG_COR,
   )
   output_file = TECH.OUTPUT.local_output_file(__file__)

   library += device
   with plt.ion():
       fp.export_gds(library, file=output_file)
       fp.plot(library)
   plt.show()

.. image:: ../image/geo_elliptical_ring_points.png
   :alt: Sampled boundaries of two complete elliptical rings and two ring sectors
   :align: center
   :width: 640px

.. image:: ../image/geo_elliptical_ring_basic.png
   :alt: Layout preview of the filled ring regions with holes visible in the complete rings
   :align: center
   :width: 640px
