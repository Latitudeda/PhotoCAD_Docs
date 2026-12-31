Curve
=====

``fp.el.Curve`` turns an existing geometric curve into a stroked layout
element. The supplied ``raw_curve`` defines the centerline, while the
remaining parameters control width, offset, end treatment, placement, and
layer.

The class definition is in ``fnpcell`` > ``element`` > ``curve.pyi``.

Parameters
----------

.. list-table::
   :header-rows: 1
   :widths: 20 25 25 45

   * - Parameter
     - Type
     - Example
     - Description
   * - ``raw_curve``
     - ``ICurve``
     - ``fp.g.Bezier(...)``
     - Geometric centerline to convert into a layout element.
   * - ``stroke_width``
     - ``float``
     - ``2``
     - Width at the start of the curve.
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
     - ``1``
     - Offset from the centerline at the end. ``None`` keeps
       ``stroke_offset``.
   * - ``taper_function``
     - ``ITaperCallable``
     - ``fp.TaperFunction.LINEAR``
     - Controls width and offset interpolation along the curve.
   * - ``extension``
     - pair of ``float``
     - ``(2, 3)``
     - Straight extension lengths added at the start and end.
   * - ``line_cap``
     - pair of optional ``ILineCap``
     - ``(fp.el.LineCapRound(), fp.el.LineCapRound())``
     - Optional cap shapes at the start and end.
   * - ``origin``
     - ``None`` or point
     - ``(0, 0)``
     - Coordinate offset applied to the geometric curve.
   * - ``transform``
     - ``Affine2D``
     - ``fp.rotate(degrees=8)``
     - Geometric transform applied when the element is created.
   * - ``layer``
     - ``ILayer``
     - ``TECH.LAYER.FWG_COR``
     - Technology layer where the stroked curve is drawn.

``miter_limit`` is deprecated. Omit it in new code.

Basic Usage
-----------

Create a geometric centerline first, then pass it to ``fp.el.Curve``. The
Bezier examples cover taper, offset, placement, and end extensions. The last
two examples use straight centerlines so the round and triangular
``line_cap`` shapes can be compared directly.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk.technology import get_technology


   class CurveExamples(fp.PCell):
       def build(self):
           insts, elems, ports = super().build()
           TECH = get_technology()

           # Tapered Bezier curve
           raw_curve = fp.g.Bezier(
               start=(-12, 0),
               controls=[(-6, 10), (6, -10)],
               end=(12, 0),
           )

           curve = fp.el.Curve(
               raw_curve,
               stroke_width=2,
               final_stroke_width=5,
               taper_function=fp.TaperFunction.LINEAR,
               layer=TECH.LAYER.FWG_COR,
           )
           elems += curve

           # Stroke offset from the centerline
           offset_curve = fp.el.Curve(
               raw_curve,
               stroke_width=3,
               stroke_offset=-0.5,
               final_stroke_offset=1,
               origin=(30, 0),
               layer=TECH.LAYER.FWG_COR,
           )
           elems += offset_curve

           # End extensions with a rotation
           extended_curve = fp.el.Curve(
               raw_curve,
               stroke_width=3,
               extension=(2, 3),
               origin=(30, -16),
               transform=fp.rotate(degrees=8),
               layer=TECH.LAYER.FWG_COR,
           )
           elems += extended_curve

           # Round caps
           round_caps = fp.el.Curve(
               fp.g.Line(
                   length=18,
                   anchor=fp.Anchor.CENTER,
                   origin=(0, -10),
               ),
               stroke_width=4,
               line_cap=(fp.el.LineCapRound(), fp.el.LineCapRound()),
               layer=TECH.LAYER.M1_DRW,
           )
           elems += round_caps

           # Triangular caps
           triangular_caps = fp.el.Curve(
               fp.g.Line(
                   length=18,
                   anchor=fp.Anchor.CENTER,
                   origin=(0, -17),
               ),
               stroke_width=4,
               line_cap=(
                   fp.el.LineCapTriangle(ratio=0.6),
                   fp.el.LineCapTriangle(ratio=0.6),
               ),
               layer=TECH.LAYER.M1_DRW,
           )
           elems += triangular_caps

           return insts, elems, ports


   fp.plot(CurveExamples())

.. image:: image/elem_curve.png
   :alt: Bezier curve examples and separate straight lines with round and triangular caps
   :align: center
