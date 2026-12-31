RegularPolygon
==============

``fp.el.RegularPolygon`` creates a polygon whose sides have equal lengths and
whose vertices are equally spaced around its center.

The function definition is in ``fnpcell`` > ``element`` >
``regular_polygon.pyi``.

Parameters
----------

.. list-table::
   :header-rows: 1
   :widths: 20 25 25 45

   * - Parameter
     - Type
     - Example
     - Description
   * - ``sides``
     - ``int``
     - ``6``
     - Number of polygon sides.
   * - ``side_length``
     - ``float``
     - ``5``
     - Length of every side in layout units.
   * - ``origin``
     - ``None`` or point
     - ``(-8, 0)``
     - Center coordinate of the polygon.
   * - ``transform``
     - ``Affine2D``
     - ``fp.rotate(degrees=30)``
     - Geometric transform applied when the element is created.
   * - ``layer``
     - ``ILayer``
     - ``TECH.LAYER.FWG_COR``
     - Technology layer where the polygon is drawn.

Basic Usage
-----------

Changing ``sides`` changes the polygon family while ``side_length`` controls
its scale. The hexagon uses ``transform`` for placement, and the triangle
uses ``origin``.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk.technology import get_technology


   class RegularPolygonExamples(fp.PCell):
       def build(self):
           insts, elems, ports = super().build()
           TECH = get_technology()

           # Six sides with translation
           hexagon = fp.el.RegularPolygon(
               sides=6,
               side_length=5,
               transform=fp.translate(-8, 0),
               layer=TECH.LAYER.FWG_COR,
           )
           elems += hexagon

           # Three sides with a longer side length
           triangle = fp.el.RegularPolygon(
               sides=3,
               side_length=8,
               origin=(9, 0),
               layer=TECH.LAYER.M1_DRW,
           )
           elems += triangle

           return insts, elems, ports


   fp.plot(RegularPolygonExamples())

.. image:: image/elem_regular_polygon.png
   :alt: Six-sided and three-sided RegularPolygon examples
   :align: center
