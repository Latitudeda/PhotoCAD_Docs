.. _api_elem_circle:

Circle
======

``fp.el.Circle`` creates a circular layout element or a circular sector on a
specified technology layer.

The function definition is available in
``fnpcell`` > ``element`` > ``circle.pyi``.

Parameters
----------

.. list-table::
   :widths: 18 24 27 41
   :header-rows: 1

   * - Parameter
     - Type
     - Example
     - Description
   * - ``radius``
     - ``float``
     - ``8``
     - Radius of the circle in layout units.
   * - ``initial_radians``
     - ``Optional[float]``
     - ``0``
     - Initial angle of the circular sector in radians.
   * - ``initial_degrees``
     - ``Optional[float]``
     - ``20``
     - Initial angle of the circular sector in degrees.
   * - ``final_radians``
     - ``Optional[float]``
     - ``2.4``
     - Final angle of the circular sector in radians.
   * - ``final_degrees``
     - ``Optional[float]``
     - ``160``
     - Final angle of the circular sector in degrees.
   * - ``angle_step``
     - ``Optional[float]``
     - ``math.radians(30)``
     - Angular sampling interval in radians, even when the sector angles
       are in degrees. Use ``None`` (the default) for automatic sampling.
   * - ``origin``
     - ``Optional[Point2D]``
     - ``(0, 0)``
     - Center coordinate of the circle.
   * - ``transform``
     - ``Affine2D``
     - ``fp.translate(0, 1)``
     - Applies a geometric transform when the element is created.
   * - ``layer``
     - ``ILayer``
     - ``TECH.LAYER.M1_DRW``
     - Technology layer where the circle is drawn.

When no initial or final angle is specified, the element is a full circle.
The angular limits can be supplied in either radians or degrees. Radians take
precedence when both units are supplied for the same endpoint.

Basic Usage
-----------

The top row shows two sectors. ``circle_degrees`` uses angles in degrees
and shifts the center up by 1 µm with ``transform``. ``circle_radians``
uses angles in radians and sets the center with ``origin``.

The bottom row compares two circles with the same 8 µm radius.
``circle_auto`` uses automatic sampling. For ``circle_coarse``,
``math.radians(30)`` converts a 30° step to radians. The larger step
produces fewer vertices and longer straight edges.

.. code-block:: python

    import math

    import fnpcell.all as fp
    from gpdk.technology import get_technology


    class CircleExamples(fp.PCell):
        def build(self):
            insts, elems, ports = super().build()
            TECH = get_technology()

            # Degree angles and translation
            circle_degrees = fp.el.Circle(
                radius=8,
                initial_degrees=20,
                final_degrees=160,
                transform=fp.translate(0, 1),
                layer=TECH.LAYER.M1_DRW,
            )
            elems += circle_degrees

            # Sector angles in radians
            circle_radians = fp.el.Circle(
                radius=6,
                origin=(18, -1),
                initial_radians=0,
                final_radians=2.4,
                layer=TECH.LAYER.N_DRW,
            )
            elems += circle_radians

            # Compare two sampling intervals at the same radius.
            circle_auto = fp.el.Circle(
                radius=8,
                origin=(0, -17),
                layer=TECH.LAYER.M1_DRW,
            )
            elems += circle_auto

            circle_coarse = fp.el.Circle(
                radius=8,
                angle_step=math.radians(30),
                origin=(18, -17),
                layer=TECH.LAYER.M1_DRW,
            )
            elems += circle_coarse

            return insts, elems, ports


    fp.plot(CircleExamples())

.. image:: image/elem_circle_basic.png
   :alt: Two sectors above two circles of equal radius, with automatic sampling on the left and a 30° step on the right.
   :align: center
   :width: 520px

The guide adds orange dots to show the sampled vertices of ``circle_coarse``.
