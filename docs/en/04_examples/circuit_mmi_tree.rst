MMI Tree
=======================

An MMI Tree is a cascaded structure composed of multiple 1×2 MMI splitters. Each MMI splits one input signal into two output signals, forming a tree-like optical routing network. In this example, five stages of MMI splitters are arranged and connected automatically to create a circuit with one input port and 32 output ports.

.. code-block:: python

    from typing_extensions import List

    import fnpcell.all as fp
    from gpdk import all as pdk
    from gpdk.technology import get_technology


    class MMITree(fp.PCell):
        def build(self):
            insts, elems, ports = super().build()
            TECH = get_technology()

            x_spacing = 50
            end_y_spacing = 50
            order = 5
            mmi = pdk.Mmi1x2()
            num_per_col: List[int] = []
            v_spacing: List[int] = []

            for i in range(order):
                num_per_col.append(2**i)
                v_spacing.append(end_y_spacing * (2 ** (order - i - 1)))

            for i in range(order):
                for j in range(num_per_col[i]):
                    x = i * x_spacing
                    y = (-(num_per_col[i] - 1) * v_spacing[i] / 2) + j * v_spacing[i]
                    mmi = fp.place(mmi, "op_0", at=(x, y))
                    insts += mmi, f"{i},{j}"

            for i in range(order):
                for j in range(num_per_col[i]):
                    if i < order - 1:
                        link1 = fp.LinkBetween(start=insts[f"{i},{j}"]["op_1"], end=insts[f"{i+1},{2*j}"]["op_0"], bend_factory=TECH.WG.FWG.C.WIRE.BEND_CIRCULAR)
                        insts += link1
                        link2 = fp.LinkBetween(start=insts[f"{i},{j}"]["op_2"], end=insts[f"{i+1},{2*j+1}"]["op_0"], bend_factory=TECH.WG.FWG.C.WIRE.BEND_CIRCULAR)
                        insts += link2

            ports += insts["0,0"]["op_0"].with_name("op_0")
            for i in range(num_per_col[-1]):
                ports += insts[f"{order - 1},{i}"]["op_1"].with_name(f"op_{2*i+1}")
                ports += insts[f"{order - 1},{i}"]["op_2"].with_name(f"op_{2*i+2}")

            return insts, elems, ports


    if __name__ == "__main__":
        import gpdk.components.all as components
        from gpdk.examples.circuits.example_mmi_tree import MMITree

        TECH = get_technology()
        output_file = TECH.OUTPUT.local_output_file(__file__)
        library = fp.Library()
        # =============================================================
        mmitree = MMITree()
        library += mmitree
        # =============================================================
        fp.export_gds(library, file=output_file)
        # fp.export_schematic(mmitree, tech=TECH, components=components, file=output_file.with_suffix(".design.json"))
        # fp.plot(library)

The generated GDS file contains the complete MMI Tree layout, including the MMI components and connecting waveguides. The resulting GDS layout is shown in the figure below.

.. image:: image/mmi_tree.png

Component Arrangement
--------------------------

The following parameters control the overall arrangement of the MMI Tree:

    * ``x_spacing``: Horizontal distance between adjacent columns of MMI components.
    * ``end_y_spacing``: Vertical spacing between adjacent output branches at the final stage.
    * ``order``: Number of cascaded stages in the MMI Tree.

The number of MMI components in each column doubles from the previous column. Two lists, ``num_per_col`` and ``v_spacing``, are used to calculate the number of components and their vertical spacing:

.. code-block:: python

        num_per_col: List[int] = []
        v_spacing: List[int] = []

        for i in range(order):
            num_per_col.append(2**i)
            v_spacing.append(end_y_spacing * (2**(order - i - 1)))

For ``order = 5``, the number of MMI components in each column is 1, 2, 4, 8, and 16, respectively. The vertical spacing decreases progressively towards the final stage, allowing the output branches to be distributed evenly.

Place MMI components
---------------------

The MMI components are placed column by column using nested loops:

.. code-block:: python

        for i in range(order):
            for j in range(num_per_col[i]):
                x = i * x_spacing
                y = (-(num_per_col[i] - 1) * v_spacing[i] / 2) + j * v_spacing[i]
                mmi_inst = fp.place(mmi, "op_0", at=(x, y))
                insts += mmi_inst, f"{i},{j}"

The position of each MMI is calculated based on its column index `i` and component index `j`.

    * The x-coordinate is determined by the column index and horizontal spacing.
    * The y-coordinate distributes the components symmetrically around the horizontal centerline of each column.

The ``fp.place()`` function positions each MMI by aligning its input port ``op_0`` with the specified coordinate. Each instance is then added to ``insts`` with a unique name in the format column,row, making it easier to retrieve individual components for subsequent routing.

Connect adjacent MMI stages
-------------------------------

After placing all MMI components, ``fp.LinkBetween()`` is used to connect the output ports of each MMI to the input ports of the corresponding MMIs in the next column.

.. code-block:: python

        for i in range(order):
            for j in range(num_per_col[i]):
                if i < order - 1:
                    link1 = fp.LinkBetween(
                        start=insts[f"{i},{j}"]["op_1"],
                        end=insts[f"{i+1},{2*j}"]["op_0"],
                        bend_factory=TECH.WG.FWG.C.WIRE.BEND_CIRCULAR
                    )
                    insts += link1

                    link2 = fp.LinkBetween(
                        start=insts[f"{i},{j}"]["op_2"],
                        end=insts[f"{i+1},{2*j+1}"]["op_0"],
                        bend_factory=TECH.WG.FWG.C.WIRE.BEND_CIRCULAR
                    )
                    insts += link2

Each MMI has two output ports, ``op_1`` and ``op_2``. These ports are connected to the input ports of two separate MMIs in the next column:

    * ``op_1`` connects to the MMI indexed by ``2*j``.
    * ``op_2`` connects to the MMI indexed by ``2*j+1``.

The ``bend_factory`` parameter specifies the circular bend factory used to generate the connecting waveguides.

The condition ``i < order - 1`` ensures that routing is performed only between adjacent columns, without attempting to connect components beyond the final stage.

Define external ports
-------------------------------

Finally, the external ports of the MMI Tree are defined:

.. code-block:: python

        ports += insts["0,0"]["op_0"].with_name("op_0")

        for i in range(num_per_col[-1]):
            ports += insts[f"{order - 1},{i}"]["op_1"].with_name(f"op_{2*i+1}")
            ports += insts[f"{order - 1},{i}"]["op_2"].with_name(f"op_{2*i+2}")

The input port of the first MMI is assigned the name ``op_0``. The two output ports of each MMI in the final column are exposed as external ports and named sequentially from ``op_1`` to ``op_32``.

Therefore, the five-stage MMI Tree contains one input port and 32 output ports.

Boolean Operations
--------------------

The MMITree class can be called to generate the layout and add it to the library. Boolean operations can then be applied to the layout polygons to generate additional layer geometry.

.. code-block:: python

        mmitree = MMITree()
        library += mmitree
        cor = mmitree.polygon_set(layer=TECH.LAYER.FWG_COR)
        cld = mmitree.polygon_set(layer=TECH.LAYER.FWG_CLD)
        tre = fp.el.PolygonSet.boolean_sub(cld, cor, layer=TECH.LAYER.FWG_TRE)
        library += fp.Device(content=[tre.translated(300, 0)], ports=[])
        # =============================================================
        fp.export_gds(library, file=output_file)

In this example, the polygons on the ``FWG_COR`` and ``FWG_CLD`` layers are extracted using ``polygon_set()``. The trench layer (``FWG_TRE``) is generated by subtracting the core polygons from the cladding polygons using ``fp.el.PolygonSet.boolean_sub()``. The resulting geometry is translated and added to the library as a separate device for comparison. Finally, ``fp.export_gds()`` exports the layout, and ``fp.plot()`` displays the result.

The resulting plot shows the original MMI Tree layout on the left and the layout after Boolean subtraction on the right. Both views include all layer information and are partially enlarged.

.. image:: image/mmi_boolean.png