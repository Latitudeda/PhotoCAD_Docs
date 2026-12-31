GDS Export
==========

Use ``fp.export_gds()`` to write a device or a library to a GDS file.
You can export the same design with different layers, cell names or
port markers without editing the original device.

Parameters
----------

Pass the layout as the first argument and specify ``file`` by name.
All other arguments are optional.

.. list-table::
   :header-rows: 1
   :widths: 32 16 52

   * - Parameter
     - Default
     - Description
   * - ``content``
     - Required
     - A cell, a cell reference or a library.
   * - ``file``
     - Required
     - Output path or writable binary stream.
   * - ``layer_mapper``
     - ``None``
     - A function that maps or omits GDS layer and datatype pairs.
   * - ``max_port_depth``
     - ``None``
     - Number of hierarchy levels that include port and pin markers.
   * - ``cell_naming_table``
     - ``None``
     - A dictionary mapping cell objects to names in the GDS file.
   * - ``user_unit``
     - ``None``
     - Size of one layout unit in meters.
   * - ``db_unit``
     - ``None``
     - Size of one integer coordinate step in meters.
   * - ``auto_flatten``
     - ``True``
     - Handle off-grid transformations automatically. A dictionary can
       exclude specific component classes.
   * - ``flatten_mode``
     - ``"cells"``
     - How ``writer=2`` stores instances with complex transformations.
   * - ``writer``
     - ``None``
     - Use the configured writer or select ``1`` or ``2`` explicitly.
   * - ``fracture_parallelism``
     - ``4``
     - Parallelism setting for splitting large polygons during export.
   * - ``open_in_application``
     - ``False``
     - Request that the system open the saved file in its associated application.

Basic Usage
-----------

Save each example as a separate Python script. The examples write to
the ``local`` folder next to the script. To check what the file contains,
read it back with ``fp.import_from_gds()`` and plot the imported layout.

This example exports a 1 × 2 MMI. Setting ``max_port_depth=1`` keeps
the input and two output markers of the MMI.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk import all as pdk
   from gpdk.technology import get_technology

   TECH = get_technology()
   folder = TECH.OUTPUT.local_output_folder(__file__).resolve()
   mmi = pdk.Mmi1x2()
   library = fp.Library()
   library += mmi
   file = folder / "splitter.gds"
   fp.export_gds(library, file=file, max_port_depth=1)
   print(file)
   fp.plot(fp.import_from_gds(file=file))

.. image:: image/gds_export_basic.png
   :width: 680px
   :align: center
   :alt: An MMI with one input and two output port names.

For a single device, you can also pass ``mmi`` directly in place of
``library``. Use a library to export several top-level cells together.

Layer Mapping
-------------

The function passed to ``layer_mapper`` receives a ``(layer, datatype)``
pair. Return a new pair to change the destination, ``None`` to omit
the source layer, or the original pair to keep it.

The larger rectangle on M1 moves to M2 in the exported file. The
smaller rectangle originally on M2 is omitted. Each rule applies to
the source layer, so the new M2 rectangle remains in the file.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk.technology import get_technology

   TECH = get_technology()
   L = TECH.LAYER
   folder = TECH.OUTPUT.local_output_folder(__file__).resolve()


   class MetalPad(fp.PCell):
       def build(self):
           insts, elems, ports = super().build()
           elems += fp.el.Rect(width=14, height=12, center=(0, 0), layer=L.M1_DRW)
           elems += fp.el.Rect(width=8, height=6, center=(7, 0), layer=L.M2_DRW)
           return insts, elems, ports


   class LayerComparison(fp.PCell):
       original: fp.IDevice = fp.DeviceParam()
       mapped: fp.IDevice = fp.DeviceParam()

       def build(self):
           insts, elems, ports = super().build()
           insts += self.original
           insts += self.mapped.translated(26, 0)
           return insts, elems, ports


   def map_layer(layer):
       if layer == L.M1_DRW.value:
           return L.M2_DRW.value
       if layer == L.M2_DRW.value:
           return None
       return layer


   pad = MetalPad(name="pad")
   before = folder / "pad.gds"
   after = folder / "mapped_pad.gds"
   fp.export_gds(pad, file=before)
   fp.export_gds(pad, file=after, layer_mapper=map_layer)

   comparison = LayerComparison(
       original=fp.import_from_gds(file=before),
       mapped=fp.import_from_gds(file=after),
   )
   fp.plot(comparison)

.. image:: image/gds_export_layers.png
   :width: 680px
   :align: center
   :alt: M1 and M2 rectangles on the left and the larger rectangle on M2 on the right.

``LayerComparison`` displays the original export on the left and the mapped
export on the right.

Controlling Port Depth
----------------------

Use ``max_port_depth=1`` to show the splitter's external ports and
hide the markers where the input waveguide meets the MMI.
In ``Splitter.build()``, add the free end of the waveguide and both
MMI outputs to ``ports``. These are the three ports of the top-level
cell. Changing the export depth leaves that port list unchanged.

.. list-table::
   :header-rows: 1
   :widths: 28 72

   * - ``max_port_depth``
     - Markers written to the GDS file
   * - ``None``
     - All levels, including internal connections.
   * - ``0``
     - No port or pin markers.
   * - ``1``
     - Top-level cells only.
   * - ``2``
     - Top-level cells and their immediate children.

Export the same splitter three times. The loop writes ``ports_None.gds``,
``ports_1.gds`` and ``ports_0.gds`` to the ``local`` folder.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk import all as pdk
   from gpdk.technology import get_technology

   TECH = get_technology()
   folder = TECH.OUTPUT.local_output_folder(__file__).resolve()


   class Splitter(fp.PCell):
       input_length: float = fp.PositiveFloatParam()

       def build(self):
           insts, elems, ports = super().build()
           mmi = pdk.Mmi1x2()
           lead = pdk.Straight(length=self.input_length, waveguide_type=TECH.WG.FWG.C.WIRE)
           feed = fp.place(lead, "op_1", at=mmi["op_0"])
           insts += feed, mmi
           ports += feed["op_0"], mmi["op_1"], mmi["op_2"]
           return insts, elems, ports


   splitter = Splitter(name="splitter", input_length=12)
   for depth in (None, 1, 0):
       file = folder / f"ports_{depth}.gds"
       fp.export_gds(splitter, file=file, max_port_depth=depth)

.. image:: image/gds_export_depth.png
   :width: 680px
   :align: center
   :alt: GDS close-ups of the input and junction. Both have markers at depth None, only the input has a marker at depth 1, and neither has a marker at depth 0.

To reproduce these views in OpenLayout, open each GDS file and hide
the cladding (1/2) and port names (70/41). The cyan hatching shows
the waveguide core (``FWG_COR``, 1/1). The blue grid shows the port
markers (``PINREC_FWG``, 70/31). The small gray cross at the junction marks
the origin in OpenLayout.

With ``None``, the waveguide and MMI markers meet at x = 0 µm.
With ``1``, the markers at this junction disappear, while the input at
x = −12 µm and both outputs remain marked. With ``0``, the external
markers disappear too. The core stays the same in all three files.

Cell Naming
-----------

Use ``cell_naming_table`` to choose the names that appear in the GDS
hierarchy. Use the underlying cells as keys. Both placements of
``lead`` refer to the same cell, so one entry names both references.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk import all as pdk
   from gpdk.technology import get_technology

   TECH = get_technology()
   folder = TECH.OUTPUT.local_output_folder(__file__).resolve()


   class WaveguidePair(fp.PCell):
       lead: fp.IDevice = fp.DeviceParam()

       def build(self):
           insts, elems, ports = super().build()
           insts += self.lead
           insts += self.lead.translated(0, 10)
           return insts, elems, ports


   lead = pdk.Straight(length=12, waveguide_type=TECH.WG.FWG.C.WIRE)
   pair = WaveguidePair(name="pair", lead=lead)

   fp.export_gds(
       pair, file=folder / "pair.gds",
       cell_naming_table={pair.cell: "TOP", lead.cell: "ACCESS"},
   )
   print(pair.cell.name, lead.cell.name)

The GDS file contains a top cell named ``TOP`` with two references to
``ACCESS``. The script still prints ``pair Straight``.

Units and Precision
-------------------

With the GPDK defaults, one layout unit is 1 µm and one database
unit is 1 nm. Keep ``user_unit`` fixed when changing the coordinate
precision. A larger ``db_unit`` gives a coarser grid.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk.technology import get_technology

   TECH = get_technology()
   folder = TECH.OUTPUT.local_output_folder(__file__).resolve()


   class Pad(fp.PCell):
       def build(self):
           insts, elems, ports = super().build()
           pad = fp.el.Rect(width=12, height=8, center=(6, 4), layer=TECH.LAYER.M1_DRW)
           elems += pad
           return insts, elems, ports


   device = Pad(name="pad")

   for nm in (1, 2):
       fp.export_gds(
           device, file=folder / f"pad_{nm}nm.gds",
           user_unit=1e-6, db_unit=nm * 1e-9,
       )

The pad spans 12 µm along x in both files. Its right edge is stored
at 12,000 database units on the 1 nm grid and 6,000 on the 2 nm grid.

Exporting Rotated Instances
---------------------------

A 15° rotation can place vertices between grid points. With
``writer=2`` and ``auto_flatten=True``, use ``flatten_mode`` to choose
how the writer stores the rotated waveguide. Inspect the cell
hierarchy to see the difference.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk import all as pdk
   from gpdk.technology import get_technology

   TECH = get_technology()
   folder = TECH.OUTPUT.local_output_folder(__file__).resolve()


   class TiltedWaveguide(fp.PCell):
       angle: float = fp.FloatParam()

       def build(self):
           insts, elems, ports = super().build()
           lead = pdk.Straight(length=12, waveguide_type=TECH.WG.FWG.C.WIRE)
           insts += lead.rotated(degrees=self.angle)
           return insts, elems, ports


   device = TiltedWaveguide(name="tilted", angle=15)

   for mode in ("cells", "inline", "none"):
       fp.export_gds(
           device, file=folder / f"tilted_{mode}.gds",
           writer=2, flatten_mode=mode,
       )

.. list-table::
   :header-rows: 1
   :widths: 22 78

   * - Mode
     - Contents of the top cell ``tilted``
   * - ``"cells"``
     - A reference to a new cell that incorporates the rotation.
   * - ``"inline"``
     - The transformed geometry directly in ``tilted``.
   * - ``"none"``
     - A reference to the original straight waveguide with a 15° rotation.

To keep the original placement for all component classes, set
``auto_flatten=False``. To exclude just the straight waveguides,
use ``auto_flatten={pdk.Straight: False}``. The dictionary keys are
component classes.
