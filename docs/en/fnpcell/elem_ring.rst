Ring
====

``fp.el.Ring`` creates a filled circular ring or annular sector. The outer
radius defines the outside boundary and the inner radius defines the opening.

The function definition is in ``fnpcell`` > ``element`` > ``ring.pyi``.

Parameters
----------

.. list-table::
   :header-rows: 1
   :widths: 20 25 25 45

   * - Parameter
     - Type
     - Example
     - Description
   * - ``outer_radius``
     - ``float``
     - ``8``
     - Radius of the outer circular boundary.
   * - ``inner_radius``
     - ``float``
     - ``4``
     - Radius of the inner circular boundary. Use zero for a filled sector.
   * - ``initial_radians``
     - ``None``, ``float``, or sequence of ``float``
     - ``math.pi / 6``
     - Initial angle in radians.
   * - ``initial_degrees``
     - ``None``, ``float``, or sequence of ``float``
     - ``30``
     - Initial angle in degrees.
   * - ``final_radians``
     - ``None``, ``float``, or sequence of ``float``
     - ``3 * math.pi / 2``
     - Final angle in radians.
   * - ``final_degrees``
     - ``None``, ``float``, or sequence of ``float``
     - ``300``
     - Final angle in degrees.
   * - ``angle_step``
     - ``None`` or ``float``
     - ``math.radians(2)``
     - Angular sampling step in radians. ``None`` selects an automatic value.
   * - ``origin``
     - ``None`` or point
     - ``(-11, 0)``
     - Center coordinate of the ring.
   * - ``transform``
     - ``Affine2D``
     - ``fp.rotate(degrees=15)``
     - Geometric transform applied when the element is created.
   * - ``layer``
     - ``ILayer``
     - ``TECH.LAYER.FWG_COR``
     - Technology layer where the element is drawn.

Each angle accepts a single value for both boundaries or an ``(outer, inner)``
pair. Radians take precedence when both units are supplied for the same
endpoint.

Basic Usage
-----------

Use either degrees or radians to delimit an annular sector. The last example
omits the angle parameters for a complete ring and shows angular sampling
with ``angle_step`` and placement with ``transform``.

.. code-block:: python

   import math

   import fnpcell.all as fp
   from gpdk.technology import get_technology


   class RingExamples(fp.PCell):
       def build(self):
           insts, elems, ports = super().build()
           TECH = get_technology()

           # Sector angles in degrees
           ring_degrees = fp.el.Ring(
               outer_radius=8,
               inner_radius=4,
               initial_degrees=30,
               final_degrees=300,
               origin=(-11, 0),
               layer=TECH.LAYER.FWG_COR,
           )
           elems += ring_degrees

           # Sector angles in radians
           ring_radians = fp.el.Ring(
               outer_radius=7,
               inner_radius=3,
               initial_radians=math.pi / 6,
               final_radians=3 * math.pi / 2,
               origin=(11, 0),
               layer=TECH.LAYER.M1_DRW,
           )
           elems += ring_radians

           # Complete ring with an explicit angular sampling step and translation
           ring_complete = fp.el.Ring(
               outer_radius=7,
               inner_radius=4,
               angle_step=math.radians(2),
               transform=fp.translate(0, -17),
               layer=TECH.LAYER.FWG_COR,
           )
           elems += ring_complete

           return insts, elems, ports


   fp.plot(RingExamples())

.. image:: image/elem_ring.png
   :alt: Two ring sectors and a complete ring
   :align: center
