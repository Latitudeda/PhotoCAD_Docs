Common used transformation
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Transformation functions are useful when one needs to move or mirror the instance(PCells) to other places. These functions can be used for the PCells multiple times and combine them together.

1. translated_
2. scaled_
3. rotated_
4. mirrored_
5. place_


translated
---------------

* Usage: insts.translated()
* parameters: `tx`, `ty`
* ``Straight().translated(10, 10)``: Translates the cell by 10 units along the x-axis and 10 units along the y-axis. The translation is applied as an offset to the cell's existing coordinates. (Place a prototype at the origin for comparison.)
* The origin of the cell can be defined in the PCell.

.. image:: image/trans_1.png

scaled
---------------

* Usage: insts.scaled()
* parameters: `sx`, `sy`, `origin`, `inplace`
* ``Straight().scaled(3)``: Scales the cell by a factor of 2 along both axes.

.. code-block:: python

    Straight().scaled(3).translated(0, 10)

.. image:: image/scaled_1.png

* ``Straight().scaled(3, 2)``: Scales the cell by a factor of 3 along the x-axis and 2 along the y-axis.

.. code-block:: python

    Straight().scaled(3, 2).translated(0, 10)

.. image:: image/scaled_2.png

* ``origin``: Specifies the scaling center.

.. code-block:: python

    Straight().scaled(3, 2, origin=(10, 0)).translated(0, 10)

.. image:: image/scaled_3.png

* ``inplace``: Controls the transformation origin.

.. code-block:: python

    Straight().translated(0, 10).scaled(2, inplace=True) # Straight().translated(0, 10).scaled(2, inplace=False)
    # Apply translated() before scaled() to make the positional difference between the two scaling modes visible.

.. image:: image/scaled_4.png

**inplace=False** (default): Scales the device relative to the origin (0, 0), so its center moves from (0, 10) to (0, 20).

**inplace=True**: Scales the device relative to its own position, so its center remains at (0, 10).

rotated
---------------

* Usage: insts.rotated()
* parameters: `degrees`, `radians`, `origin`, `inplace`
* ``Straight().rotated(degrees=90)``: Rotates the cell by 90 degrees around the origin.

.. image:: image/rotated_1.png

* ``Straight().rotated(radians=math.pi/4)``: Rotates the cell by approximately 45 degrees around the origin.

.. image:: image/rotated_2.png

* Either ``degrees`` or ``radians`` must be provided. If both are specified, ``radians`` takes precedence.
* ``origin`` specifies the rotation center: ``Straight().rotated(degrees=90, origin=(10, 5))``

.. image:: image/rotated_3.png

* ``inplace``: Controls the transformation origin.

.. code-block:: python

    Straight().translated(0, 10).rotated(degrees=90, inplace=True) # Straight().translated(0, 10).rotated(degrees=90, inplace=False)
    # Apply translated() before rotated() to make the positional difference between the two scaling modes visible.

.. image:: image/rotated_4.png

**inplace=False** (default): Rotates the device around the origin (0, 0), so the straight waveguide moves from (0, 10) to (-10, 0) after a 90° rotation.

**inplace=True**: Rotates the device relative to its own position, so the straight waveguide rotates 90° in place at (0, 10), keeping its center unchanged.

mirrored
---------------

* Usage: insts.*_mirrored()
* Parameters: `x` for ``h_mirrored()``, `y` for ``v_mirrored()``, `origin` for ``c_mirrored()``，`inplace` for all three methods.
* ``Mzm().h_mirrored(x = 150)``: Mirrors the cell with regard to the ``x = 150``.

.. image:: image/mirrored_1.png

* ``Mzm().v_mirrored()``: Mirrors the cell with regard to the ``y = 0``.

.. image:: image/mirrored_2.png

* ``Mzm().c_mirrored(origin=(100, 50))``: Mirrors the cell with regard to the origin (100, 50).

.. image:: image/mirrored_3.png

* ``inplace``: Controls the transformation origin.

.. code-block:: python

    Mzm().translated(200, 200).h_mirrored(inplace=True) # Mzm().translated(200, 200).h_mirrored(inplace=False)
    # Apply translated() before h_mirrored() to make the positional difference between the two scaling modes visible.

.. image:: image/mirrored_4.png

**inplace=False** (default): Mirrors the device with regard to the ``x = 0`` (h_mirrored) / ``y = 0`` (v_mirrored) / ``(0, 0)`` (c_mirrored), so the device moves from (200, 200) to (-200, 200) after the mirror operation.

**inplace=True**: Mirrors the device relative to its own position, so the device remains at (200, 200) and is flipped about its central axis.

place
---------------

This function positions a device by aligning its port with a specified coordinate or another device's port. It automatically translates and rotates the device when required, simplifying device placement and port-to-port connections. Let's say there are two devices(``device_A(bend)``, ``device_B(straight)``) and we wish to move the ``device_A`` to a specific place where related to the position of ``device_B``.

* **Placement at coordinates:** When ``at`` is a coordinate tuple or ``Point2D``, the specified port is translated to the target position.

.. code-block:: python

    new_device_A = fp.place(device_A, "port_A", at=(20, 0))
    # This places port ``port_A`` at coordinate ``(x, y)`` while preserving the device orientation.

.. image:: image/place_1.png

* **Placement by origin:** When ``alignment`` is omitted, the device origin is placed at the specified coordinates.

.. code-block:: python

    new_device_A = fp.place(device_A, at=(20, 0))
    # This places the origin of device_A at coordinate (x, y).

.. image:: image/place_2.png

* **Port alignment:** When ``at`` is another device's port, aligns the specified port with another device's port.

.. code-block:: python

    new_device_A = fp.place(device_A, "port_A", at=device_B["port_B"])
    # This connects port ``port_A`` and port ``port_B``.

.. image:: image/place_3.png

* **Placement at port coordinates:** When ``at`` is the position of another device's port, the specified port is moved to the same coordinates while preserving the device orientation.

.. code-block:: python

    new_device_A = fp.place(device_A, "port_A", at=device_B["port_B"].position)
    # This places ``port_A`` at the position of ``port_B`` but remaining the port orientation.

.. image:: image/place_4.png

* **Placement with transformations:**

.. code-block:: python

    new_device_A = fp.place(device_A, "port_A", at=device_B["port_B"]).translated(20, 10)
    # ``port_A`` will first be aligned to ``port_B`` and move to ``(x, y)`` related to ``port_B``.

.. image:: image/place_5.png

.. code-block:: python

    new_device_A = fp.place(device_A, "port_A", at=device_B["port_B"].rotated(degrees=-90))
    # ``port_A`` will be connected to  ``port_B`` with an angle difference of 90 degrees.

.. image:: image/place_6.png

.. _alignment:

* **Placement using alignment:** The ``place()`` function supports nine alignment points through ``fp.Alignment``, allowing a device to be positioned by its corners, edges, or center without manually calculating offsets.

    The available alignment points are ``TOP_LEFT``, ``TOP_CENTER``, ``TOP_RIGHT``, ``MIDDLE_LEFT``, ``MIDDLE_CENTER``, ``MIDDLE_RIGHT``, ``BOTTOM_LEFT``, ``BOTTOM_CENTER``, and ``BOTTOM_RIGHT``.

.. code-block:: python

    mzm = pdk.Mzm()
    mzm_1 = fp.place(mzm, fp.Alignment.TOP_LEFT, at=(0, 0))
    # Places the top left corner of the device at (0, 0).

.. image:: image/place_7.png

Connected
-------------

The ``fp.Connected`` function combines multiple devices by defining connections between their ports. It uses the ``joints`` parameter to specify which ports are connected and the ``ports`` parameter to define the external ports of the resulting device. This function returns a cell reference (``ICellRef``), allowing the connected devices to be treated as a single cell.

* **Name:** The ``name`` parameter specifies the name of the resulting cell.

* **Joint connections:** The ``joints`` parameter defines the port connections between devices. Each connection is specified using the ``<=`` operator, with the two ports on either side representing a connection pair.

* **External ports:** The ``ports`` parameter specifies which ports of the connected devices are exposed as the external ports of the resulting cell. The ``with_name()`` method can be used to assign new names to these ports.

.. code-block:: python

        swg2mwg_0 = pdk.SWG2MWGTransition(name="0", swg_type=TECH.WG.SWG.C.WIRE, mwg_type=TECH.WG.MWG.C.WIRE)
        swg2mwg_1 = pdk.SWG2MWGTransition(name="1", swg_type=TECH.WG.SWG.C.WIRE, mwg_type=TECH.WG.MWG.C.WIRE)
        swg2mwg_spacing = fp.distance_between(swg2mwg_0["op_0"].position, swg2mwg_1["op_1"].position)
        sbend_pair = pdk.SBendCircularPair(left_spacing=90, right_spacing=swg2mwg_spacing, bend_degrees=30, waveguide_type=TECH.WG.MWG.C.WIRE)
        mwg_gc_0 = pdk.GratingCoupler(name="0", waveguide_type=TECH.WG.MWG.C.WIRE)
        mwg_gc_1 = pdk.GratingCoupler(name="1", waveguide_type=TECH.WG.MWG.C.WIRE)
        s_0 = pdk.Straight(name="0", length=10, waveguide_type=TECH.WG.SWG.C.WIRE)
        s_1 = pdk.Straight(name="1", length=10, waveguide_type=TECH.WG.SWG.C.WIRE)

        connected = fp.Connected(
            name="Connected",
            joints=[
                swg2mwg_0["op_1"] <= sbend_pair["op_3"],
                swg2mwg_1["op_1"] <= sbend_pair["op_2"],
                sbend_pair["op_0"] <= mwg_gc_0["op_0"],
                sbend_pair["op_1"] <= mwg_gc_1["op_0"],
                s_0["op_0"] <= swg2mwg_0["op_0"],
                s_1["op_0"] <= swg2mwg_1["op_0"],
            ],
            ports=[
                s_0["op_1"].with_name("op_0"),
                s_0["op_1"].with_name("op_1"),
            ],
        )
        insts += connected

In this example, the waveguide transitions，sbends, grating couplers and straight waveguides are combined by defining their port connections in ``joints``. The remaining ports of the straight waveguides are exposed as the external ports of the resulting cell through ``ports``.

.. image:: image/connected_1.png