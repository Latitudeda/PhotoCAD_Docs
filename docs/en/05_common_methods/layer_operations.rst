Layer Operations
================

Use ``with_layer()`` to copy an element to another layer without changing
its outline or position. Use ``layers_excluded()`` to omit elements on
selected layers from a new reference to the device. The original device
stays intact.

Basic Usage
-----------

``TwoLayerPad`` starts with a 12 µm square on M1. The call to
``buffered(-2)`` moves each edge inward by 2 µm. The result is still
on M1, so use ``with_layer(L.M2_DRW)`` to put the smaller square on M2.

In ``PadViews``, call ``layers_excluded()`` twice on the same pad.
Exclude M2 to see M1 alone, then exclude M1 to see M2 alone.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk.technology import get_technology

   TECH = get_technology()
   L = TECH.LAYER


   class TwoLayerPad(fp.PCell):
       def build(self):
           insts, elems, ports = super().build()
           # Place a smaller M2 square inside the M1 pad.
           base = fp.el.Rect(width=12, height=12, center=(0, 0), layer=L.M1_DRW)
           inset = base.buffered(-2).with_layer(L.M2_DRW)
           elems += base
           elems += inset
           return insts, elems, ports


   class PadViews(fp.PCell):
       def build(self):
           insts, elems, ports = super().build()
           pad = TwoLayerPad()

           # Exclude one layer at a time from the original pad.
           m1_only = pad.layers_excluded(layers=[L.M2_DRW])
           m2_only = pad.layers_excluded(layers=[L.M1_DRW])

           insts += pad
           insts += m1_only.translated(18, 0)
           insts += m2_only.translated(36, 0)
           return insts, elems, ports


   result = PadViews()

   library = fp.Library()
   library += result
   output_file = TECH.OUTPUT.local_output_file(__file__)
   fp.export_gds(library, file=output_file)
   fp.plot(library)

.. image:: image/pad_layers.png
   :width: 680px
   :align: center
   :alt: The two-layer pad, the 12 µm M1 square and the 8 µm M2 square.

The original pad on the left retains both layers. The center shows
the 12 µm M1 square, and the right shows the 8 µm M2 square.

Filtering Port Annotations
--------------------------

By default, ``layers_excluded()`` omits elements on the specified layers
and keeps port annotations. Set ``affect_ports=True`` to apply the same layer
filter to port and pin annotations. In this GPDK example, ``PINREC_FWG``
contains the port icons and ``PINREC_TEXT`` contains the port names.

The middle two rows exclude the same layers. Compare the small icon
at the right end of the waveguide. It disappears in the third row,
while ``op_1`` remains visible. The last row excludes both annotation
layers and keeps the waveguide core.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk import all as pdk
   from gpdk.technology import get_technology

   TECH = get_technology()
   L = TECH.LAYER


   class PortViews(fp.PCell):
       def build(self):
           insts, elems, ports = super().build()
           s = pdk.Straight(length=40, waveguide_type=TECH.WG.FWG.C.WIRE)

           layers = [L.PINREC_FWG, L.FWG_COR]
           core_removed = s.layers_excluded(layers=layers)
           no_arrows = s.layers_excluded(layers=layers, affect_ports=True)
           no_marks = s.layers_excluded(
               layers=[L.PINREC_FWG, L.PINREC_TEXT], affect_ports=True,
           )
           print([port.name for port in no_marks.ports])

           insts += s
           insts += core_removed.translated(0, -8)
           insts += no_arrows.translated(0, -16)
           insts += no_marks.translated(0, -24)
           return insts, elems, ports


   result = PortViews()

   library = fp.Library()
   library += result
   file = TECH.OUTPUT.local_output_folder(__file__).resolve() / "port_layers.gds"
   fp.export_gds(library, file=file)
   fp.plot(fp.import_from_gds(file=file))

.. image:: image/port_layers.png
   :width: 680px
   :align: center
   :alt: Original straight, core removed, core and icons removed, and both annotations removed with the core retained.

The script reads the exported GDS file back to show the annotations.
The filtered device keeps both ports. Inside ``PortViews.build()``,
``no_marks["op_1"]`` still gives access to the output port.
