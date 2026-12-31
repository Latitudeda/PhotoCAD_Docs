Text
====

``fp.el.Text`` creates a non-polygon text annotation on a technology layer.
It stores the string as text rather than converting the characters into font
outlines.

The class definition is in ``fnpcell`` > ``element`` > ``text.pyi``.

Parameters
----------

.. list-table::
   :header-rows: 1
   :widths: 20 25 25 45

   * - Parameter
     - Type
     - Example
     - Description
   * - ``content``
     - ``str``
     - ``"INPUT"``
     - Text string stored by the element.
   * - ``anchor``
     - ``Alignment``
     - ``fp.Alignment.MIDDLE_CENTER``
     - Alignment point used to place the text.
   * - ``at``
     - ``None``, point, ``IPositioned``, or ``IRay``
     - ``(0, 4)``
     - Target position for the selected anchor.
   * - ``transform``
     - ``Affine2D``
     - ``fp.rotate(degrees=10)``
     - Geometric transform applied when the element is created.
   * - ``layer``
     - ``ILayer``
     - ``TECH.LAYER.TEXT_NOTE``
     - Technology layer assigned to the text element.

Basic Usage
-----------

Use ``anchor`` and ``at`` to place text relative to a known point, or use
``transform`` to shift it. The explicit axis limits keep the text visible in
the preview. Use ``fp.el.Label`` for polygon lettering.

.. code-block:: python

   import fnpcell.all as fp
   import matplotlib.pyplot as plt
   from gpdk.technology import get_technology


   class TextExamples(fp.PCell):
       def build(self):
           insts, elems, ports = super().build()
           TECH = get_technology()

           # Shift an annotation above the origin
           input_text = fp.el.Text(
               content="INPUT",
               anchor=fp.Alignment.MIDDLE_CENTER,
               transform=fp.translate(0, 4),
               layer=TECH.LAYER.TEXT_NOTE,
           )
           elems += input_text

           # Place an annotation at a specified point
           output_text = fp.el.Text(
               content="OUTPUT",
               anchor=fp.Alignment.MIDDLE_CENTER,
               at=(0, -4),
               layer=TECH.LAYER.M1_DRW,
           )
           elems += output_text

           return insts, elems, ports


   with plt.ion():
       fp.plot(TextExamples())
       layout_axes = plt.gcf().axes[0]
       layout_axes.set(xlim=(-10, 10), ylim=(-8, 8))
   plt.show()

.. image:: image/elem_text.png
   :alt: INPUT and OUTPUT text annotations in the layout preview
   :align: center
