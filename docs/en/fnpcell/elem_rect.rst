.. _api_elem_rect:

Rect
====

``fp.el.Rect`` creates a rectangular layout element on a specified technology
layer.

The function definition is available in
``fnpcell`` > ``element`` > ``rect.pyi``.

Parameters
----------

.. list-table::
   :widths: 18 24 27 41
   :header-rows: 1

   * - Parameter
     - Type
     - Example
     - Description
   * - ``width``
     - ``float``
     - ``10``
     - Rectangle width in layout units.
   * - ``height``
     - ``float``
     - ``8``
     - Rectangle height in layout units.
   * - ``corner_radius``
     - ``Union[float, Sequence[float]]``
     - ``(0, 1, 2, 3)``
     - Radius of the rectangle corner. A single number rounds all corners.
       A sequence can be used to control different corners.
   * - ``bottom_left``
     - ``Optional[Point2D]``
     - ``(8, -3)``
     - Places the rectangle by its bottom-left coordinate.
   * - ``center``
     - ``Optional[Point2D]``
     - ``(0, 0)``
     - Places the rectangle by its center coordinate.
   * - ``transform``
     - ``Affine2D``
     - ``fp.translate(0, 1)``
     - Applies a geometric transform when the element is created.
   * - ``layer``
     - ``ILayer``
     - ``TECH.LAYER.FWG_COR``
     - Technology layer where the rectangle is drawn.

Specify ``center`` or ``bottom_left`` to place the rectangle. The legacy
``origin`` argument is deprecated. Use ``center`` for the same placement.

Basic Usage
-----------

The examples demonstrate center and bottom-left placement. The last
rectangle is shifted with ``transform`` and carries a custom property.

.. code-block:: python

    import fnpcell.all as fp
    from gpdk.technology import get_technology


    class RectExamples(fp.PCell):
        def build(self):
            insts, elems, ports = super().build()
            TECH = get_technology()

            # Center placement with a uniform corner radius
            rect_center = fp.el.Rect(
                width=10,
                height=8,
                corner_radius=2,
                center=(0, 0),
                layer=TECH.LAYER.FWG_COR,
            )
            elems += rect_center

            # Bottom-left placement with individual corner radii
            rect_bottom_left = fp.el.Rect(
                width=8,
                height=6,
                corner_radius=(0, 1, 2, 3),
                bottom_left=(8, -3),
                layer=TECH.LAYER.M1_DRW,
            )
            elems += rect_bottom_left

            # Translation and element metadata
            rect_translated = fp.el.Rect(
                width=6,
                height=4,
                center=(20, 0),
                transform=fp.translate(0, 2),
                layer=TECH.LAYER.N_DRW,
                properties=[fp.Property("example", ("translated_rect",))],
            )
            elems += rect_translated

            return insts, elems, ports


    fp.plot(RectExamples())

.. image:: image/elem_rect_basic.png
   :align: center
   :width: 520px
