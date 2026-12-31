.. _api_elem_elliptical_arc:

EllipticalArc
=============

``fp.el.EllipticalArc`` creates a stroked elliptical arc on a specified
technology layer. Its horizontal and vertical radii can be set independently,
and the stroke can remain constant or taper along the arc.

The function definition is available in
``fnpcell`` > ``element`` > ``elliptical_arc.pyi``.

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
     - ``Union[float, Sequence[float]]``
     - ``(12, 7)``
     - Horizontal and vertical centerline radii. A single value creates a circular arc.
   * - ``initial_radians``
     - ``Optional[float]``
     - ``0``
     - Initial angle in radians.
   * - ``initial_degrees``
     - ``Optional[float]``
     - ``20``
     - Initial angle in degrees.
   * - ``final_radians``
     - ``Optional[float]``
     - ``2.4``
     - Final angle in radians.
   * - ``final_degrees``
     - ``Optional[float]``
     - ``220``
     - Final angle in degrees.
   * - ``angle_step``
     - ``Optional[float]``
     - ``0.04``
     - Angular sampling step in radians.
   * - ``stroke_width``
     - ``float``
     - ``1.5``
     - Width at the start of the arc.
   * - ``final_stroke_width``
     - ``Optional[float]``
     - ``3``
     - Width at the end of the arc.
   * - ``stroke_offset``
     - ``float``
     - ``0.25``
     - Offset from the elliptical centerline at the start of the arc.
   * - ``final_stroke_offset``
     - ``Optional[float]``
     - ``1``
     - Offset from the elliptical centerline at the end of the arc.
   * - ``taper_function``
     - ``ITaperCallable``
     - ``fp.TaperFunction.LINEAR``
     - Controls how the width and offset change from start to end.
   * - ``extension``
     - ``Tuple[float, float]``
     - ``(1, 2)``
     - Straight extension lengths at the start and end of the arc.
   * - ``line_cap``
     - ``Tuple[Optional[ILineCap], Optional[ILineCap]]``
     - ``(None, None)``
     - Optional cap shapes at the start and end of the arc.
   * - ``origin``
     - ``Optional[Point2D]``
     - ``(0, 0)``
     - Center coordinate of the ellipse.
   * - ``transform``
     - ``Affine2D``
     - ``fp.translate(0, 1)``
     - Applies a geometric transform when the element is created.
   * - ``layer``
     - ``ILayer``
     - ``TECH.LAYER.M1_DRW``
     - Technology layer where the arc is drawn.

For a two-value ``radius``, the first value is parallel to the x-axis and the
second is parallel to the y-axis. When no initial or final angle is specified,
the element follows a full ``360``-degree elliptical path. Radians take
precedence when both units are supplied for the same endpoint.

Basic Usage
-----------

The first two examples cover the radius and angle parameters, width taper,
and ``angle_step``. The third varies the stroke offset. The last shows
``extension`` and ``transform``, with ``line_cap=(None, None)`` for the
default ends.

.. code-block:: python

    import fnpcell.all as fp
    from gpdk.technology import get_technology


    class EllipticalArcExamples(fp.PCell):
        def build(self):
            insts, elems, ports = super().build()
            TECH = get_technology()

            # Separate horizontal and vertical radii with a width taper
            elliptical_degrees = fp.el.EllipticalArc(
                radius=(12, 7),
                initial_degrees=20,
                final_degrees=220,
                stroke_width=1.5,
                final_stroke_width=3,
                taper_function=fp.TaperFunction.LINEAR,
                layer=TECH.LAYER.M1_DRW,
            )
            elems += elliptical_degrees

            # Equal radii with angles in radians and an explicit sampling step
            elliptical_radians = fp.el.EllipticalArc(
                radius=7,
                initial_radians=0,
                final_radians=2.4,
                angle_step=0.04,
                stroke_width=1.2,
                origin=(26, 0),
                layer=TECH.LAYER.N_DRW,
            )
            elems += elliptical_radians

            # Offset taper at a constant stroke width
            elliptical_offset = fp.el.EllipticalArc(
                radius=(12, 7),
                initial_degrees=20,
                final_degrees=220,
                stroke_width=1.5,
                stroke_offset=0.25,
                final_stroke_offset=1,
                origin=(0, -22),
                layer=TECH.LAYER.M1_DRW,
            )
            elems += elliptical_offset

            # Straight extensions with default caps, translated upward
            elliptical_extended = fp.el.EllipticalArc(
                radius=(8, 5),
                initial_degrees=0,
                final_degrees=135,
                stroke_width=1.2,
                extension=(1, 2),
                line_cap=(None, None),
                origin=(26, -22),
                transform=fp.translate(0, 1),
                layer=TECH.LAYER.N_DRW,
            )
            elems += elliptical_extended

            return insts, elems, ports


    fp.plot(EllipticalArcExamples())

.. image:: image/elem_elliptical_arc_basic.png
   :align: center
   :width: 520px
