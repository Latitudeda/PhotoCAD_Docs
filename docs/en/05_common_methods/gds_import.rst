GDS Import
==========

An imported layout can show port names even when the device has no
ports to connect to. The following examples use the same 1 × 2 MMI
to show how to import its layout, connect a waveguide to an input
port and reuse the MMI as a component.

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Interface
     - When to use it
   * - ``fp.import_from_gds()``
     - Read a cell directly from a GDS file.
   * - ``fp.import_from_json()``
     - Load the layout with the port definitions in a matching JSON file.
   * - ``fp.JsonCell``
     - Define a reusable PCell backed by the GDS and JSON files.

Save the following code as ``prepare.py`` and run it once. It writes
``Mmi1x2.gds`` and ``Mmi1x2_ports.json`` to the ``local`` folder.
Save each subsequent example as a separate script alongside
``prepare.py``. Each script reads the same files, exports its own GDS
and opens the PhotoCAD Layout View.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk import all as pdk
   from gpdk.technology import get_technology

   TECH = get_technology()
   folder = TECH.OUTPUT.local_output_folder(__file__)
   mmi = pdk.Mmi1x2()
   library = fp.Library()
   library += mmi
   fp.export_jsons(
       library, output_folder=folder,
       json_filename_template="{cellname}_ports.json", json_indent=4,
   )
   print(mmi.cell.name)

Import from GDS
---------------

Use ``cell_name`` to select a cell by its GDS name. If the file has
a single top-level cell, omit ``cell_name`` to import that cell.
For files with several top-level cells, specify which one to load.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk.technology import get_technology

   TECH = get_technology()
   folder = TECH.OUTPUT.local_output_folder(__file__).resolve()

   result = fp.import_from_gds(
       file=folder / "Mmi1x2.gds",
       cell_name="Mmi1x2",
   )
   print([port.name for port in result.ports])

   library = fp.Library()
   library += result
   fp.export_gds(library, file=TECH.OUTPUT.local_output_file(__file__))
   fp.plot(library)

.. image:: image/gds_import_direct.png
   :width: 680px
   :align: center
   :alt: Imported MMI with an input label on the left and two output labels on the right.

The labels ``op_0``, ``op_1`` and ``op_2`` are visible in the layout,
but the script prints ``[]``. The labels are GDS text. To define
ports directly, pass them in ``ports``. If a matching JSON file is
available, use the next example.

Import from JSON
----------------

``fp.import_from_json()`` reads the layout from the GDS file and the
port definitions from the JSON file. It returns a cell reference
you can use directly without defining a class for the imported MMI.
The example passes that reference to ``MmiWithInput`` to add a straight
waveguide at the input.

**Complete JSON file for this example**

The following block shows the entire ``Mmi1x2_ports.json`` file generated
by ``prepare.py``. It contains only ``ports`` because the script supplies
the GDS path, the file has a single top-level cell, and the GDS layers
already match the GPDK.

Each entry describes one optical port. Use ``name`` to access it in Python.
``position`` gives its local ``[x, y]`` coordinates in µm, and
``waveguide_type`` identifies the waveguide definition in the GPDK.

.. code-block:: json

   {
       "ports": [
           {
               "name": "op_0",
               "position": [0.0, 0.0],
               "degrees": 180.0,
               "waveguide_type": "TECH.WG.FWG.C.WIRE"
           },
           {
               "name": "op_1",
               "position": [35.0, -1.0],
               "degrees": 0.0,
               "waveguide_type": "TECH.WG.FWG.C.WIRE"
           },
           {
               "name": "op_2",
               "position": [35.0, 1.0],
               "degrees": 0.0,
               "waveguide_type": "TECH.WG.FWG.C.WIRE"
           }
       ]
   }

The ``degrees`` field sets the port direction. The input ``op_0`` faces
left (180°). Both outputs face right (0°), with ``op_1`` below the
centerline and ``op_2`` above it.

Pass the JSON file to ``json_file`` and the GDS file to ``library_file``.
The script now prints ``['op_0', 'op_1', 'op_2']``.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk import all as pdk
   from gpdk.technology import get_technology

   TECH = get_technology()
   folder = TECH.OUTPUT.local_output_folder(__file__).resolve()


   class MmiWithInput(fp.PCell):
       mmi: fp.IDevice = fp.DeviceParam()
       input_length: float = fp.PositiveFloatParam()

       def build(self):
           insts, elems, ports = super().build()
           # Extend the input from the imported port.
           lead = fp.place(pdk.Straight(length=self.input_length), "op_1", at=self.mmi["op_0"])
           insts += self.mmi, lead
           return insts, elems, ports


   mmi = fp.import_from_json(
       json_file=folder / "Mmi1x2_ports.json",
       library_file=folder / "Mmi1x2.gds",
   )
   print([port.name for port in mmi.ports])

   result = MmiWithInput(name="mmi_with_input", mmi=mmi, input_length=15)

   library = fp.Library()
   library += result
   fp.export_gds(library, file=TECH.OUTPUT.local_output_file(__file__))
   fp.plot(library)

.. image:: image/gds_import_with_json.png
   :width: 680px
   :align: center
   :alt: A straight waveguide extends 15 µm to the left of the imported MMI.

``fp.place()`` aligns the end of the straight waveguide with
``self.mmi["op_0"]``, the input on the left.

**Using your own GDS file**

Check the port positions and directions against your cell before
connecting waveguides. The coordinates above apply only to this MMI.
Depending on your file, you can add the following fields alongside
``ports`` at the top level of the JSON object.

.. list-table::
   :header-rows: 1
   :widths: 22 78

   * - Field
     - When to include it
   * - ``cell_name``
     - Select a specific cell, for example ``"cell_name": "Mmi1x2"``, when the GDS contains multiple top-level cells or you need a subcell.
   * - ``layers``
     - Map GDS layer/datatype pairs to the active technology when the layer assignments differ. For example, ``"layers": {"1/0": "TECH.LAYER.FWG_COR"}`` maps layer 1, datatype 0 to the GPDK waveguide core.
   * - ``library_path``
     - Store the GDS path in JSON, for example ``"library_path": "Mmi1x2.gds"`` for a file beside the JSON file. Pass ``library_file=None`` to use this path. An explicit ``library_file`` takes precedence.

For an example that uses ``cell_name``, ``layers`` and ``ports`` together,
see ``gpdk/components/edge_coupler_1550/json_file/edge_coupler_1550.json``.
In ``edge_coupler_1550.py``, the ``Edge_Coupler_1550`` class pairs this
JSON file with the GDS file using ``fp.JsonCell``.

JsonCell
--------

To give the same pair of files a reusable component name, define
``json_path`` and ``library_path`` once in a subclass of ``fp.JsonCell``. Each call to
``FixedMMI()`` then provides an instance with the same three ports.

In ``MmiPair``, the first MMI splits the input into two straight waveguides.
Set ``arm_length`` once to change both lengths. Mirror the second MMI
horizontally to face the first one.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk import all as pdk
   from gpdk.technology import get_technology

   TECH = get_technology()
   folder = TECH.OUTPUT.local_output_folder(__file__).resolve()


   class FixedMMI(fp.JsonCell[fp.IOwnedPort], locked=True, black_box=True):
       json_path: fp.StrPath = folder / "Mmi1x2_ports.json"
       library_path: fp.StrPath = folder / "Mmi1x2.gds"


   class MmiPair(fp.PCell):
       arm_length: float = fp.PositiveFloatParam()

       def build(self):
           insts, elems, ports = super().build()
           splitter = FixedMMI()
           arm = pdk.Straight(length=self.arm_length)
           lower = fp.place(arm, "op_0", at=splitter["op_1"])
           upper = fp.place(arm, "op_0", at=splitter["op_2"])

           # Align the mirrored MMI with the lower arm.
           combiner = fp.place(FixedMMI().h_mirrored(), "op_1", at=lower["op_1"])
           insts += splitter, lower, upper, combiner
           ports += splitter["op_0"].with_name("in")
           ports += combiner["op_0"].with_name("out")
           return insts, elems, ports


   result = MmiPair(arm_length=25)
   library = fp.Library()
   library += result
   fp.export_gds(library, file=TECH.OUTPUT.local_output_file(__file__))
   fp.plot(library)

.. image:: image/gds_import_json_cell.png
   :width: 680px
   :align: center
   :alt: Two mirrored MMI instances connected by two parallel 25 µm waveguides.

Both arms have the same length and the two MMIs have the same port
spacing. Aligning ``op_1`` of the second MMI with the lower arm also
aligns ``op_2`` with the upper arm. The two outer ports are exposed
as ``in`` and ``out``.
