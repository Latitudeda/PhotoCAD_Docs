============================
Getting Started with PCells
============================

This guide introduces PhotoCAD PCells in two parts. The first part explains
the common structure shared by all PCells. The second part applies that
structure to a complete parametric pad example.


PCell Basic Structure
=====================

This part describes the general code structure of a PhotoCAD PCell without
binding it to a specific device.


PCell Classes and build()
-------------------------

A PCell is a parameterized unit that acts as a template for generating a
layout device. The same PCell can generate different layout instances when
different parameter values are supplied.

In PhotoCAD, a PCell is defined by a Python class that inherits from
``fp.PCell``:

.. code-block:: python

   import fnpcell.all as fp


   class CustomPCell(fp.PCell):
       """A custom PhotoCAD PCell."""

       def build(self):
           insts, elems, ports = super().build()

           # Add content to the three containers.

           return insts, elems, ports

The ``build()`` method defines how the PCell is generated.

At the beginning of ``build()``, call:

.. code-block:: python

   insts, elems, ports = super().build()

This returns three empty containers. Before ``build()`` ends, all three
containers must be returned:

.. code-block:: python

   return insts, elems, ports


insts, elems, ports
-------------------

The three containers store child device instances, directly drawn shapes,
and external ports of the current PCell, respectively.

.. image:: pcell_build_containers.png
   :align: center
   :alt: The insts, elems, and ports containers produced by PCell.build()

.. list-table::
   :header-rows: 1
   :widths: 20 42 38

   * - Container
     - Purpose
     - Examples
   * - ``insts``
     - Child device instances placed inside the current PCell
     - ``Directional Coupler ......``
   * - ``elems``
     - Shapes drawn directly by the current PCell
     - ``Rect, Label......``
   * - ``ports``
     - Ports exposed externally by the current PCell
     - ``Port, Pin``


insts: Child Device Instances
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

If the current PCell is composed of existing devices, such as ``Straight``,
``MMI``, ``GratingCoupler``, or a directional coupler instance, add those
child devices to ``insts``:

.. code-block:: python

   insts += child_device


elems: Directly Drawn Shapes
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

If the current PCell directly creates rectangles, polygons, labels, or other
shapes with ``fp.el``, add those shapes to ``elems``:

.. code-block:: python

   elems += fp.el.Rect(...)


ports: External Ports
~~~~~~~~~~~~~~~~~~~~~

Add the ports used for external connections of the current PCell to
``ports``:

.. code-block:: python

   ports += fp.Pin(...)

Although a child device has its own ports, those ports do not automatically
become ports of the current PCell. To expose a child device port as a port
of the current PCell, add it to the current PCell's ``ports``.


Adding Content to Containers with +=
------------------------------------

``insts``, ``elems``, and ``ports`` are containers. Use ``+=`` to add new
content:

.. code-block:: python

   insts += subdevice
   elems += fp.el.Rect(...)
   ports += fp.Pin(...)

Whether creating a child device, a shape, or a port, the object must be
added to its corresponding container with ``+=`` and returned with
``insts``, ``elems``, and ``ports`` at the end of ``build()`` before it
becomes part of the final PCell.

Higher-level components such as ``Straight``, ``MMI``, and
``GratingCoupler`` also use the same ``insts``, ``elems``, and ``ports``
structure. The same code structure is also used when designing links in
PhotoCAD.

A PCell is called a parameterized unit because parameters control what
``build()`` generates. This part has explained the structure shared by all
PCells. The next part introduces parameter definitions and usage through a
concrete example.


First PCell Example: Pad
========================

This part implements a single-port metal pad PCell named ``BondPadDemo``
and applies the PCell structure introduced above to a complete example.

The final example includes:

- a metal pad with adjustable width and height;
- one electrical port with an adjustable name;
- PCell instantiation and port inspection;
- GDS export using ``fp.export_gds``;
- the complete code and exercises.


Defining the BondPadDemo Class and Parameters
---------------------------------------------

First, import PhotoCAD and GPDK:

.. code-block:: python

   from fnpcell import all as fp
   from gpdk.technology import get_technology

Define the PCell class and its three parameters:

.. code-block:: python

   class BondPadDemo(fp.PCell):
       """A parametric rectangular metal pad."""

       width: float = fp.PositiveFloatParam(default=80, doc="Pad width")
       height: float = fp.PositiveFloatParam(default=60, doc="Pad height")
       port_names: fp.IPortOptions = fp.PortOptionsParam(
           count=1,
           default=["ep_0"],
       )

The parameters are:

- ``width``: the pad width, defaulting to ``80``;
- ``height``: the pad height, defaulting to ``60``;
- ``port_names``: the list of port names. ``count=1`` requires exactly one
  port name, and the default is ``ep_0``.

``width`` and ``height`` use ``PositiveFloatParam``, which requires positive
values. All three parameters are used in ``build()``.


Drawing the Pad in elems
------------------------

Inside ``build()``, obtain the three containers and create the rectangle:

.. code-block:: python

   def build(self):
       insts, elems, ports = super().build()
       TECH = get_technology()

       pad = fp.el.Rect(
           width=self.width,
           height=self.height,
           center=(0, 0),
           layer=TECH.LAYER.M1_DRW,
       )
       elems += pad

Here:

- ``self.width`` and ``self.height`` control the pad dimensions;
- ``center=(0, 0)`` places the pad at the origin of the PCell's local
  coordinate system;
- ``layer=TECH.LAYER.M1_DRW`` draws the rectangle on the M1 layer;
- ``elems += pad`` adds the rectangle to the current PCell's element
  container.

For details about ``fp.el.Rect``, see:

.. TODO: Replace TODO_FP_EL_RECT_CHAPTER with the actual document path.
See :doc:`fp.el.Rect <TODO_FP_EL_RECT_CHAPTER>`.

This example has no child devices, so ``insts`` remains empty.


Adding an Electrical Port in ports
----------------------------------

After drawing the pad, add one electrical port:

.. code-block:: python

   ports += fp.Pin(
       name=self.port_names[0],
       position=(0, 0),
       degrees=-90,
       shape=pad.shape,
       metal_line_type=TECH.METAL.M1.W20,
   )

Here:

- ``name=self.port_names[0]`` uses the port name from the PCell parameters;
- ``position=(0, 0)`` places the port at the center of the pad;
- ``degrees=-90`` sets the port orientation downward;
- ``shape=pad.shape`` uses the pad rectangle itself as the port shape;
- ``metal_line_type=TECH.METAL.M1.W20`` specifies the metal line type of the
  port.

For details about ``fp.Pin``, see:

.. TODO: Replace TODO_FP_PIN_CHAPTER with the actual document path.
See :doc:`fp.Pin <TODO_FP_PIN_CHAPTER>`.

At the end of ``build()``, return all three containers:

.. code-block:: python

   return insts, elems, ports


Instantiating and Exporting GDS
-------------------------------

After adding the port, instantiate the PCell and inspect its ports directly:

.. code-block:: python

   pad = BondPadDemo()
   print(pad.ports)

Add the PCell to an ``fp.Library`` and export it to GDS:

.. code-block:: python

   from pathlib import Path

   library = fp.Library()
   library += pad

   output_file = Path(__file__).with_name("example_pcell_bond_pad.gds")

   fp.export_gds(
       library,
       file=output_file,
       open_in_application=False,
   )

``fp.export_gds`` writes the layout data in an ``fp.Library`` to a GDSII
file. The main arguments used in this example are:

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Argument
     - Description
   * - ``library``
     - The layout library to export
   * - ``file``
     - The output GDS file path
   * - ``open_in_application``
     - Whether to open the generated GDS in a viewing application
       automatically after export

After adding the pad PCell with ``library += pad``, call
``fp.export_gds(...)`` to generate the GDS file at the specified path.


Complete Code
-------------

.. code-block:: python

   """PhotoCAD introductory example: draw a parametric metal pad with fp.el
   and add one electrical pin."""

   from pathlib import Path

   from fnpcell import all as fp
   from gpdk.technology import get_technology


   class BondPadDemo(fp.PCell):
       """A parametric rectangular metal pad."""

       width: float = fp.PositiveFloatParam(default=80, doc="Pad width")
       height: float = fp.PositiveFloatParam(default=60, doc="Pad height")
       port_names: fp.IPortOptions = fp.PortOptionsParam(
           count=1,
           default=["ep_0"],
       )

       def build(self):
           insts, elems, ports = super().build()
           TECH = get_technology()

           pad = fp.el.Rect(
               width=self.width,
               height=self.height,
               center=(0, 0),
               layer=TECH.LAYER.M1_DRW,
           )
           elems += pad

           ports += fp.Pin(
               name=self.port_names[0],
               position=(0, 0),
               degrees=-90,
               shape=pad.shape,
               metal_line_type=TECH.METAL.M1.W20,
           )

           return insts, elems, ports


   if __name__ == "__main__":
       pad = BondPadDemo(width=80, height=60)
       print(pad.ports)

       library = fp.Library()
       library += pad

       output_file = Path(__file__).with_name("example_pcell_bond_pad.gds")
       fp.export_gds(
           library,
           file=output_file,
           open_in_application=False,
       )


Example Output
--------------

By default, ``pad.ports`` prints:

.. code-block:: text

   OwnedPin(
       name='ep_0',
       position=(0.0000, 0.0000),
       degrees=-90.0000,
       metal_line_type=TECH.METAL.M1.W20,
   ) of BondPadDemo

The following file is also generated in the same directory as the script:

.. code-block:: text

   example_pcell_bond_pad.gds


Exercises
---------

1. Create a pad with dimensions ``120 x 80``.
2. Use ``BondPadDemo(port_names=["PAD"])`` to rename the port, and inspect the
   result through ``pad.ports``.
3. Open the GPDK reference implementation and compare it with this example to
   understand the complete ``BondPad`` implementation.

Relative path to the GPDK reference implementation:

.. code-block:: text

   gpdk/components/bondpad/bondpad.py
