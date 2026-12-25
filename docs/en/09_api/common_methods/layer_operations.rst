Layer Operations
================

When shapes overlap, it can be difficult to see which outline belongs
to each layer. Use ``layer_set`` to see which layers a device contains
and ``layers_excluded()`` to inspect them separately.

Basic Usage
-----------

Start with a 12 µm square pad on M1. The call to ``buffered(-2)``
moves each edge inward by 2 µm. The result is still on M1, so
``with_layer(L.M2_DRW)`` places the smaller square on M2.

The example prints the layers in the pad with ``fp.sorted_layers()``.
Each call to ``layers_excluded()`` starts from the original pad.
To see M1 alone, pass M2 in ``layers``, and vice versa.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk.technology import get_technology

   TECH = get_technology()
   L = TECH.LAYER

   # Place a smaller M2 square inside the M1 pad.
   base = fp.el.Rect(width=12, height=12, center=(0, 0), layer=L.M1_DRW)
   inset = base.buffered(-2).with_layer(L.M2_DRW)
   pad = fp.Device(name="pad", content=[base, inset])

   # Inspect the layers and isolate each one.
   print(fp.sorted_layers(pad.layer_set))
   m1_only = pad.layers_excluded(layers=[L.M2_DRW])
   m2_only = pad.layers_excluded(layers=[L.M1_DRW])

   result = fp.Device(name="pad_layers", content=[
       pad,
       m1_only.translated(18, 0),
       m2_only.translated(36, 0),
   ])

   library = fp.Library()
   library += result
   output_file = TECH.OUTPUT.local_output_file(__file__)
   fp.export_gds(library, file=output_file)
   fp.plot(library)

.. image:: ../image/pad_layers.png
   :width: 680px
   :align: center
   :alt: The two-layer pad, the 12 µm M1 square and the 8 µm M2 square.

The original pad on the left retains both layers. The center shows
the 12 µm M1 square, and the right shows the 8 µm M2 square.
