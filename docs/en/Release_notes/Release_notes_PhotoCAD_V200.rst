PhotoCAD V2.0.0
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Added
------------------------------

#. **Automatic routing** through ``auto_links`` supports automatic path planning and obstacle avoidance. Contact technical support for documentation and examples.

#. **Custom via placement** in metal routes is now available through ``fp.ViaWaypoint``. You can specify a custom ``Vias`` cell and its position along the route. See ``gpdk/examples/example_linked_elec3.py``.

#. **Groove placement in metal lines** can now be controlled with the ``reserved_ends`` and ``reserved_corner`` parameters of ``Cracked``. Use them to keep the ends and corners of a metal line free of grooves. See ``gpdk/examples/example_linked_elec2.py``.

#. **Acute corner trimming** is available through ``stub``. See ``gpdk/examples/example_stub.py``.

#. **PDK consistency checks** can now raise an exception when a design mixes PDKs. Set ``warnings=Exception`` in ``register_technology()`` to identify the statement that caused the conflict.

#. **Miter control** is available through the new ``miter_limit`` parameter of ``buffered()``. Setting ``miter_limit > distance`` can prevent spikes from forming when you buffer a shape repeatedly.

#. **Geometry Engine 2** speeds up Boolean operations and other geometry calculations. Set ``ENGINE = 2`` in ``gpdk/technology/geometry.py`` to enable it. Set ``ENGINE = 1`` to use the original engine.

   .. note::

      The two engines round coordinates differently when snapping to the grid. Corner positions may differ by 1 nm. Use an XOR comparison to check the layouts when switching engines.

Fixed
------------------------------

#. ``Label`` now outputs a ``polygon_set`` by default. To output a cell, set ``TECH.LABEL.GLYPH_AS_CELL = True``.

#. Applying ``buffered()`` to a ring drawn with ``EllipticalArc`` no longer fills the centre of the ring.

#. Fixed an issue in Geometry Engine 2 that caused spikes to appear after repeated calls to ``buffered()``.
