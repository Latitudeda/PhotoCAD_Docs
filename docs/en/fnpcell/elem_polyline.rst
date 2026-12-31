Polyline
========

``fp.el.Polyline`` creates a stroked path through a sequence of points. Its
width and offset may vary from the first point to the last, and optional end
orientations and cap shapes can control both ends.

The class definition is in ``fnpcell`` > ``element`` > ``polyline.pyi``.

Parameters
----------

.. list-table::
   :header-rows: 1
   :widths: 20 25 25 45

   * - Parameter
     - Type
     - Example
     - Description
   * - ``raw_polyline_points``
     - sequence of points
     - ``[(0, 0), (10, 0), (16, 6)]``
     - Ordered centerline vertices.
   * - ``stroke_width``
     - ``float``
     - ``2``
     - Width at the start of the polyline.
   * - ``final_stroke_width``
     - ``None`` or ``float``
     - ``5``
     - Width at the end. ``None`` keeps ``stroke_width``.
   * - ``stroke_offset``
     - ``float``
     - ``-0.5``
     - Offset from the centerline at the start.
   * - ``final_stroke_offset``
     - ``None`` or ``float``
     - ``0.8``
     - Offset from the centerline at the end. ``None`` keeps
       ``stroke_offset``.
   * - ``taper_function``
     - ``ITaperCallable``
     - ``fp.TaperFunction.LINEAR``
     - Controls width and offset interpolation along the path.
   * - ``raw_end_orientations``
     - ``None`` or pair of ``float``
     - ``(math.pi, -math.pi / 4)``
     - Optional outward tangent orientations at the start and end, in radians.
   * - ``extension``
     - pair of ``float``
     - ``(2, 2)``
     - Straight extension lengths added at the start and end.
   * - ``line_cap``
     - pair of optional ``ILineCap``
     - ``(fp.el.LineCapRound(), fp.el.LineCapRound())``
     - Optional cap shapes at the start and end.
   * - ``origin``
     - ``None`` or point
     - ``(-15, -3)``
     - Coordinate offset applied to the point sequence.
   * - ``transform``
     - ``Affine2D``
     - ``fp.rotate(degrees=8)``
     - Geometric transform applied when the element is created.
   * - ``layer``
     - ``ILayer``
     - ``TECH.LAYER.FWG_COR``
     - Technology layer where the polyline is drawn.

``miter_limit`` is deprecated. Omit it in new code.

Basic Usage
-----------

The first example exercises ``raw_end_orientations`` and ``extension``, with
a start angle of ``math.pi`` to point the extension outward. The next two
show a rotated polyline and a taper in width and offset. The last two use
straight point sequences so the round and triangular ``line_cap`` shapes can
be inspected directly.

.. code-block:: python

   import math

   import fnpcell.all as fp
   from gpdk.technology import get_technology


   class PolylineExamples(fp.PCell):
       def build(self):
           insts, elems, ports = super().build()
           TECH = get_technology()

           # End extensions
           extended_polyline = fp.el.Polyline(
               raw_polyline_points=[(0, 0), (10, 0), (16, 6), (22, 2)],
               stroke_width=3,
               raw_end_orientations=(math.pi, -math.pi / 4),
               extension=(2, 2),
               origin=(-15, -3),
               layer=TECH.LAYER.FWG_COR,
           )
           elems += extended_polyline

           # Rotate a constant-width polyline
           constant_polyline = fp.el.Polyline(
               raw_polyline_points=[(-8, -8), (0, -3), (8, -8)],
               stroke_width=2,
               origin=(25, 0),
               transform=fp.rotate(degrees=8),
               layer=TECH.LAYER.M1_DRW,
           )
           elems += constant_polyline

           # Taper the width and offset along a polyline
           tapered_polyline = fp.el.Polyline(
               raw_polyline_points=[(12, -15), (21, -12), (30, -15)],
               stroke_width=2,
               final_stroke_width=4,
               stroke_offset=-0.5,
               final_stroke_offset=0.8,
               taper_function=fp.TaperFunction.LINEAR,
               layer=TECH.LAYER.FWG_COR,
           )
           elems += tapered_polyline

           # Round caps
           round_caps = fp.el.Polyline(
               raw_polyline_points=[(-15, -17), (3, -17)],
               stroke_width=5,
               line_cap=(fp.el.LineCapRound(), fp.el.LineCapRound()),
               layer=TECH.LAYER.N_DRW,
           )
           elems += round_caps

           # Triangular caps
           triangular_caps = fp.el.Polyline(
               raw_polyline_points=[(-15, -25), (3, -25)],
               stroke_width=5,
               line_cap=(
                   fp.el.LineCapTriangle(ratio=0.6),
                   fp.el.LineCapTriangle(ratio=0.6),
               ),
               layer=TECH.LAYER.N_DRW,
           )
           elems += triangular_caps

           return insts, elems, ports


   fp.plot(PolylineExamples())

.. image:: image/elem_polyline.png
   :alt: Bent polylines above separate straight examples with round and triangular caps
   :align: center
