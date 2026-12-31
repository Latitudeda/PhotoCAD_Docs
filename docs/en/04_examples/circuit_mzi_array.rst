MZI Array
=============

In this section, we use two examples, ``example_array_mzi.py`` and ``example_array_mzi2.py`` from ``gpdk/examples`` directory, to introduce the construction of a Mach-Zehnder interferometer (MZI) using basic photonic components, and the generation of an MZI array based on this basic unit.

Two approaches to array generation are demonstrated: placing individual MZI instances using nested ``for`` loops and using the ``new_array()`` function. The advantages of using ``new_array()`` are demonstrated by comparing the implementation workflows and execution times of the two approaches.

Single MZI Design
--------------------------

A single MZI is constructed using two ``DirectionalCouplerBend``, one ``PnPhaseShifter``, and one ``Straight`` waveguide.

Use ``fp.Linked()`` to connect the four components into an MZI. The lower optical path uses the straight waveguide, and the upper path incorporates the PN phase shifter. The four remaining ports of the directional couplers are exposed as the external ports of the MZI.

.. code-block:: python

        dc1 = pdk.DirectionalCouplerBend(coupler_length=10, coupler_spacing=1.2, bend_radius=10, waveguide_type=TECH.WG.FWG.C.WIRE)
        dc2 = pdk.DirectionalCouplerBend(coupler_length=10, coupler_spacing=1.2, bend_radius=10, waveguide_type=TECH.WG.FWG.C.WIRE)
        om = pdk.PnPhaseShifter(wg_length=80, waveguide_type=TECH.WG.FWG.C.WIRE)
        wg = pdk.Straight(length=40, waveguide_type=TECH.WG.FWG.C.WIRE)

        dc1 = dc1.translated(-100, 0)
        dc2 = dc2.translated(100, 0)
        om = om.translated(-40, 50)
        wg = wg.translated(-20, -50)

        mzi = fp.Linked(
            waveguide_linker=fp.partial(
                fp.WaveguideBetween,
                straight_type=TECH.WG.FWG.C.EXPANDED,
                bend_factory=TECH.WG.FWG.C.WIRE.BEND_EULER,
            ),
            links=[
                dc1["op_2"] >> wg["op_0"],
                wg["op_1"] >> dc2["op_1"],
                dc1["op_3"] >> om["op_0"],
                om["op_1"] >> dc2["op_0"],
            ],
            ports=[
                dc1["op_0"].with_name("op_0"),
                dc1["op_1"].with_name("op_1"),
                dc2["op_2"].with_name("op_2"),
                dc2["op_3"].with_name("op_3"),
            ],
        )

.. image:: image/mzi.png

MZI Array Generation
--------------------------

The array contains 6 rows and 7 columns. The horizontal and vertical spacing are defined by ``period_x`` and ``period_y``, respectively. The two approaches below generate the same staggered arrangement, in which alternate rows are shifted horizontally by half the horizontal spacing and vertically by half the row spacing.

Array Generation Methods
~~~~~~~~~~~~~~~~~~~~~~~~~~~

The nested ``for`` loops calculate the position of each instance using ``translated()`` and registers each instance under a string name:

.. code-block:: python

    for i in range(rows):
        for j in range(cols):
            if (i % 2) == 0:
                mzi_array = mzi.translated(period_x * j, period_y / 2 * math.sqrt(3) * i)
            else:
                mzi_array = mzi.translated(period_x * j + period_x / 2, period_y / 2 * math.sqrt(3) * i)
            insts += mzi_array, f"{i},{j}"

``new_array()`` generates the whole grid as array nodes. Two arrays implement the staggered pattern in only two function calls. One covers even rows and the other covers odd rows shifted by half a period. The grid is represented by two array nodes, which can be translated or named independently.

.. code-block:: python

    array_even = mzi.new_array(cols=cols, rows=rows // 2, col_width=period_x, row_height=period_y * math.sqrt(3))
    array_odd = mzi.new_array(cols=cols, rows=(rows + 1) // 2, col_width=period_x, row_height=period_y * math.sqrt(3)).translated(
        period_x / 2, period_y / 2 * math.sqrt(3))

    insts += array_even, "array_even"
    insts += array_odd, "array_odd"

Array Interconnection
~~~~~~~~~~~~~~~~~~~~~~~

The nested ``for`` loops retrieve instances by string name through a mapping dictionary. Because the index and the geometry diverge on staggered rows, every boundary condition has to be spelled out manually in ``if/else``:

.. code-block:: python

    mapping = cast(Mapping[str, fp.ICellRef], insts)
    for i in range(rows):
        for j in range(cols):
            it = mapping[f"{i},{j}"]
            n = i % 2
            if n == 0:
                if i == 0:
                    if j != cols - 1:
                        insts += fp.LinkBetween(start=it["op_2"], end=mapping[f"{i},{j + 1}"]["op_1"])
                if i != rows - 1:
                    insts += fp.LinkBetween(start=it["op_3"], end=mapping[f"{i + 1},{j}"]["op_1"])
                    if j != 0:
                        insts += fp.LinkBetween(start=it["op_0"], end=mapping[f"{i + 1},{j - 1}"]["op_2"])
                else:
                    if j != cols - 1:
                        insts += fp.LinkBetween(start=it["op_3"], end=mapping[f"{i},{j + 1}"]["op_0"])
            else:
                if i != rows - 1:
                    insts += fp.LinkBetween(start=it["op_0"], end=mapping[f"{i + 1},{j}"]["op_2"])
                    if j != cols - 1:
                        insts += fp.LinkBetween(start=it["op_3"], end=mapping[f"{i + 1},{j + 1}"]["op_1"])
                if i == rows - 1:
                    if j != cols - 1:
                        insts += fp.LinkBetween(start=it["op_3"], end=mapping[f"{i},{j + 1}"]["op_0"])

With array nodes, ports are accessed structurally via ``array.get(i, j)`` to reference the cell at row `i`, column `j`. No name dictionary or index bookkeeping is needed.

.. code-block:: python

    n = (rows + 1) // 2
    for j in range(cols):
        for i in range(n):
            if i == 0 and j != cols - 1:
                insts += fp.LinkBetween(start=array_even.get(i, j)["op_2"], end=array_even.get(i, j + 1)["op_1"])
            if i != n - 1:
                insts += fp.LinkBetween(start=array_odd.get(i, j)["op_0"], end=array_even.get(i + 1, j)["op_2"])
                if j != 0:
                    insts += fp.LinkBetween(start=array_odd.get(i, j - 1)["op_2"], end=array_even.get(i, j)["op_0"])
                if j != cols - 1:
                    insts += fp.LinkBetween(start=array_odd.get(i, j)["op_3"], end=array_even.get(i + 1, j + 1)["op_1"])
            elif j != cols - 1:
                insts += fp.LinkBetween(start=array_odd.get(i, j)["op_2"], end=array_even.get(i, j + 1)["op_0"])
                insts += fp.LinkBetween(start=array_odd.get(i, j)["op_3"], end=array_odd.get(i, j + 1)["op_0"])
            insts += fp.LinkBetween(start=array_odd.get(i, j)["op_1"], end=array_even.get(i, j)["op_3"])

The image below shows the complete staggered array, which is identical for both approaches.

.. image:: image/mzi_array.png

Performance Comparison
~~~~~~~~~~~~~~~~~~~~~~~~

To evaluate the performance of the two array generation methods, the GDS export time and the resulting GDS file size are measured.

.. code-block:: python

    if __name__ == "__main__":
        TECH = get_technology()
        output_file = TECH.OUTPUT.local_output_file(__file__)
        library = fp.Library()
        # =============================================================
        device = MziArray()
        library += device
        # =============================================================
        t1 = time.perf_counter()
        fp.export_gds(library, file=output_file)
        t2 = time.perf_counter()

        print(f"Export gds: {t2 - t1:.6f} s")

The results are summarized in the table below:

+-------+-------------------+-------------------+-------------------+
| Array | Nested for loops  | ``new_array()``   | GDS size          |
+=======+===================+===================+===================+
| 6x7   | 0.15 s            | 0.12 s            | 3.99 MB / 1.14 MB |
+-------+-------------------+-------------------+-------------------+
| 12x13 | 0.66 s            | 0.49 s            | 17.1 MB / 4.29 MB |
+-------+-------------------+-------------------+-------------------+
| 20x21 | 1.56 s            | 1.21 s            | 42.4 MB / 10.4 MB |
+-------+-------------------+-------------------+-------------------+

The performance improvement mainly comes from GDS hierarchy optimization. In the nested ``for`` loops, each named instance is an independent intermediate cell, resulting in repeated routing geometries. In contrast, ``new_array()`` keeps one or two array nodes with the routing shared at the top level, which shrinks the file by roughly 4x and speeds up flattening and export accordingly. And the benefits of ``new_array()`` become more significant as the design scale and complexity increase.

Parameters of ``new_array()``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``new_array()`` has the following parameters:

.. code-block:: python

    def new_array(self, *, cols: int, col_width: float, rows: int, row_height: float,
                  reposition_origin: Optional[Alignment] = None,
                  transform: Affine2D = None) -> IArrayRepetition

* ``cols`` / ``rows``: Number of columns and rows in the grid.
* ``col_width`` / ``row_height``: Horizontal and vertical pitch between adjacent cells.
* ``transform``: Affine transformation applied to the whole array. A translation can be passed here, or applied afterwards by calling ``translated()`` on the result.
* ``reposition_origin``: Aligns the specified anchor point of the array's bounding box with the origin. If set to ``None`` (default), the array origin remains unchanged.

The table shows the nine ``fp.Alignment`` anchors at their respective positions on the array's bounding box.

+----------+-----------------+-------------------+------------------+
| Position | Left            | Center            | Right            |
+==========+=================+===================+==================+
| Top      | ``TOP_LEFT``    | ``TOP_CENTER``    | ``TOP_RIGHT``    |
+----------+-----------------+-------------------+------------------+
| Middle   | ``MIDDLE_LEFT`` | ``MIDDLE_CENTER`` | ``MIDDLE_RIGHT`` |
+----------+-----------------+-------------------+------------------+
| Bottom   | ``BOTTOM_LEFT`` | ``BOTTOM_CENTER`` | ``BOTTOM_RIGHT`` |
+----------+-----------------+-------------------+------------------+

For example, to place the center of the array at the origin:

.. code-block:: python

        array_even = mzi.new_array(cols=cols, rows=rows // 2, col_width=period_x, row_height=period_y * math.sqrt(3), reposition_origin=fp.Alignment.MIDDLE_CENTER)
        array_odd = mzi.new_array(cols=cols, rows=(rows + 1) // 2, col_width=period_x, row_height=period_y * math.sqrt(3), reposition_origin=fp.Alignment.MIDDLE_CENTER).translated(
            period_x / 2, period_y / 2 * math.sqrt(3))

The image below compares the results of leaving ``reposition_origin`` versus setting it to ``BOTTOM_LEFT`` and ``MIDDLE_CENTER``. The red circle represents the origin.

.. image:: image/mzi_reposition.png
