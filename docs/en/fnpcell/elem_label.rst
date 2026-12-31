Label
=====

``fp.el.Label`` converts a text string into font-based layout geometry. It is
useful when lettering must be represented by polygons on a technology layer.

The class definition is in ``fnpcell`` > ``element`` > ``label.pyi``.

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
     - ``"PHOTOCAD"``
     - Text to convert into label geometry.
   * - ``highlight``
     - ``bool``
     - ``True``
     - Selects the font's highlighted rendering when supported.
   * - ``anchor``
     - ``Anchor`` or ``Alignment``
     - ``fp.Alignment.MIDDLE_CENTER``
     - Alignment point used to place the generated label.
   * - ``at``
     - ``None``, point, ``IPositioned``, or ``IRay``
     - ``(0, 0)``
     - Target position for the selected anchor.
   * - ``font``
     - ``None`` or ``IFont``
     - ``FONT``
     - Pass the font module's ``FONT`` object to define the glyph shapes.
   * - ``font_size``
     - ``None`` or ``float``
     - ``8``
     - Font size in layout units.
   * - ``transform``
     - ``Affine2D``
     - ``fp.rotate(degrees=5)``
     - Geometric transform applied when the element is created.
   * - ``glyph_as_cell``
     - ``bool`` or ``None``
     - ``True``
     - Use ``True`` to create glyph cell references. ``None`` uses the default.
   * - ``layer``
     - ``ILayer``
     - ``TECH.LAYER.TEXT_NOTE``
     - Technology layer where the label geometry is drawn.

Basic Usage
-----------

The example imports ``FONT`` from ``font_std_vented.py`` and passes it to
both labels as ``font=FONT``. The first label uses ``highlight`` and creates
glyph cell references with ``glyph_as_cell``. In
the second, ``at`` and ``anchor`` determine the placement and ``transform``
rotates the label.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk.technology import get_technology
   from gpdk.technology.fonts.font_std_vented import FONT


   class LabelExamples(fp.PCell):
       def build(self):
           insts, elems, ports = super().build()
           TECH = get_technology()

           # Highlighted GPDK font with glyph cell references
           label = fp.el.Label(
               content="PHOTOCAD",
               highlight=True,
               font=FONT,
               font_size=8,
               layer=TECH.LAYER.TEXT_NOTE,
               glyph_as_cell=True,
           )
           elems += label

           # Placement and rotation
           secondary = fp.el.Label(
               content="LABEL",
               anchor=fp.Alignment.MIDDLE_CENTER,
               at=(0, -12),
               font=FONT,
               font_size=6,
               transform=fp.rotate(degrees=5),
               layer=TECH.LAYER.M1_DRW,
           )
           elems += secondary

           return insts, elems, ports


   fp.plot(LabelExamples())

.. image:: image/elem_label.png
   :alt: Label examples using a GPDK font
   :align: center

Choosing a Font
---------------

Look in ``gpdk/technology/fonts/`` under ``site-packages`` in your Python
environment. To try Bombardier, replace the font import in the example
above with the following line. Both labels will use the new font.

.. code-block:: python

   from gpdk.technology.fonts.font_bombardier import FONT

If your PDK does not include this font, copy ``font_bombardier.py``
from that folder into the same directory as your layout script.
Import ``FONT`` from the local copy instead:

.. code-block:: python

   from font_bombardier import FONT

Keep ``font=FONT`` in the ``fp.el.Label()`` calls. Use your own PDK's
technology and layer definitions for the layout.
