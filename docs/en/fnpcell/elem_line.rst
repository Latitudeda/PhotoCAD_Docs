Line and LineBetween
====================

``fp.el.Line`` creates a straight stroked element from a length and an
anchor. ``fp.el.LineBetween`` creates the same type of element directly
between two coordinates.

Both function definitions are in ``fnpcell`` > ``element`` > ``line.pyi``.

Line Parameters
---------------

.. list-table::
   :header-rows: 1
   :widths: 20 25 25 45

   * - Parameter
     - Type
     - Example
     - Description
   * - ``length``
     - ``float``
     - ``24``
     - Length of the straight centerline.
   * - ``step``
     - ``None`` or ``float``
     - ``1``
     - Sampling distance along the centerline. ``None`` selects an automatic
       value.
   * - ``anchor``
     - ``Anchor``
     - ``fp.Anchor.CENTER``
     - Places the start, center, or end of the line at ``origin``.
   * - ``stroke_width``
     - ``float``
     - ``2``
     - Width at the start of the line.
   * - ``final_stroke_width``
     - ``None`` or ``float``
     - ``5``
     - Width at the end of the line. ``None`` keeps ``stroke_width``.
   * - ``stroke_offset``
     - ``float``
     - ``-1``
     - Offset from the centerline at the start.
   * - ``final_stroke_offset``
     - ``None`` or ``float``
     - ``1``
     - Offset from the centerline at the end. ``None`` keeps
       ``stroke_offset``.
   * - ``taper_function``
     - ``ITaperCallable``
     - ``fp.TaperFunction.LINEAR``
     - Controls the width and offset interpolation from start to end.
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
     - ``(-15, 8)``
     - Placement coordinate interpreted according to ``anchor``.
   * - ``transform``
     - ``Affine2D``
     - ``fp.rotate(degrees=5)``
     - Geometric transform applied when the element is created.
   * - ``layer``
     - ``ILayer``
     - ``TECH.LAYER.FWG_COR``
     - Technology layer where the line is drawn.

LineBetween Parameters
----------------------

.. list-table::
   :header-rows: 1
   :widths: 20 25 25 45

   * - Parameter
     - Type
     - Example
     - Description
   * - ``start``
     - point
     - ``(-12, -8)``
     - Start coordinate of the centerline.
   * - ``end``
     - point
     - ``(12, -4)``
     - End coordinate of the centerline.
   * - ``step``
     - ``None`` or ``float``
     - ``1``
     - Sampling distance along the centerline. ``None`` selects an automatic
       value.
   * - ``stroke_width``
     - ``float``
     - ``3``
     - Width at the start of the line.
   * - ``final_stroke_width``
     - ``None`` or ``float``
     - ``1.5``
     - Width at the end of the line. ``None`` keeps ``stroke_width``.
   * - ``stroke_offset``
     - ``float``
     - ``0``
     - Offset from the centerline at the start.
   * - ``final_stroke_offset``
     - ``None`` or ``float``
     - ``0.5``
     - Offset from the centerline at the end. ``None`` keeps
       ``stroke_offset``.
   * - ``taper_function``
     - ``ITaperCallable``
     - ``fp.TaperFunction.LINEAR``
     - Controls the width and offset interpolation from start to end.
   * - ``extension``
     - pair of ``float``
     - ``(1, 1)``
     - Straight extension lengths added at the start and end.
   * - ``line_cap``
     - pair of optional ``ILineCap``
     - ``(fp.el.LineCapRound(), fp.el.LineCapRound())``
     - Optional cap shapes at the start and end.
   * - ``origin``
     - ``None`` or point
     - ``(12, 0)``
     - Coordinate offset applied to both ``start`` and ``end``.
   * - ``transform``
     - ``Affine2D``
     - ``fp.rotate(degrees=-5)``
     - Geometric transform applied when the element is created.
   * - ``layer``
     - ``ILayer``
     - ``TECH.LAYER.M1_DRW``
     - Technology layer where the line is drawn.

Basic Usage
-----------

The examples cover taper, offset, sampling, and placement using ``Line`` and
``LineBetween``. The last two use fixed-width horizontal lines so the round
and triangular ``line_cap`` shapes can be compared directly.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk.technology import get_technology


   class LineExamples(fp.PCell):
       def build(self):
           insts, elems, ports = super().build()
           TECH = get_technology()

           # Width taper on a line defined by length and anchor
           tapered_line = fp.el.Line(
               length=24,
               step=1,
               anchor=fp.Anchor.CENTER,
               stroke_width=2,
               final_stroke_width=5,
               taper_function=fp.TaperFunction.LINEAR,
               origin=(-15, 8),
               layer=TECH.LAYER.FWG_COR,
           )
           elems += tapered_line

           # Offset and rotate a line
           offset_line = fp.el.Line(
               length=24,
               anchor=fp.Anchor.CENTER,
               stroke_width=3,
               stroke_offset=-1,
               final_stroke_offset=1,
               origin=(-15, 0),
               transform=fp.rotate(degrees=5),
               layer=TECH.LAYER.FWG_COR,
           )
           elems += offset_line

           # Sample and taper a line defined by its endpoints
           tapered_between = fp.el.LineBetween(
               start=(0, 8),
               end=(24, 8),
               step=1,
               stroke_width=2,
               final_stroke_width=5,
               taper_function=fp.TaperFunction.LINEAR,
               layer=TECH.LAYER.M1_DRW,
           )
           elems += tapered_between

           # Offset a line defined by its endpoints
           offset_between = fp.el.LineBetween(
               start=(0, 0),
               end=(24, 0),
               stroke_width=3,
               stroke_offset=-1,
               final_stroke_offset=1,
               layer=TECH.LAYER.M1_DRW,
           )
           elems += offset_between

           # Place and extend a line defined by its endpoints
           connected_line = fp.el.LineBetween(
               start=(-12, -8),
               end=(12, -4),
               stroke_width=3,
               extension=(1, 1),
               origin=(12, 0),
               transform=fp.rotate(degrees=-5),
               layer=TECH.LAYER.M1_DRW,
           )
           elems += connected_line

           # Round caps on an extended line
           round_caps = fp.el.Line(
               length=17,
               anchor=fp.Anchor.CENTER,
               stroke_width=5,
               extension=(1.5, 1.5),
               line_cap=(fp.el.LineCapRound(), fp.el.LineCapRound()),
               origin=(0, -16),
               layer=TECH.LAYER.N_DRW,
           )
           elems += round_caps

           # Triangular caps
           triangular_caps = fp.el.LineBetween(
               start=(-10, -24),
               end=(10, -24),
               stroke_width=5,
               line_cap=(
                   fp.el.LineCapTriangle(ratio=0.6),
                   fp.el.LineCapTriangle(ratio=0.6),
               ),
               layer=TECH.LAYER.N_DRW,
           )
           elems += triangular_caps

           return insts, elems, ports


   fp.plot(LineExamples())

.. image:: image/elem_line.png
   :alt: Line and LineBetween with separate round and triangular cap examples
   :align: center
