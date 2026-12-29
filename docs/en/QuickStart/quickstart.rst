PhotoCAD Hands-on
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. note::
   **Important note: The script layout of the user manual cannot be identical to the format of the Python script, the code paragraphs in the manual are for illustrative purposes only. Please refer to the Python source code in the package for the actual code format.**

This section is for users who have installed **PhotoCAD** with Python 3.10. The screenshots below use PyCharm. For detailed documentation on **PhotoCAD**, please start from the Tutorial section.

1. After obtaining the **PhotoCAD** installation package, unzip it and follow the instructions in ``Installation Instructions.pdf``.

2. Once you have successfully installed **PhotoCAD**, open your project in PyCharm or VS Code and select the Python 3.10 interpreter in the project's virtual environment.

3. First look at the component script:

   On Windows, open the project's virtual environment folder (for example, ``.venv_demo`` for a project named ``demo``). Go to ``Lib`` > ``site-packages`` > ``gpdk`` > ``components`` > ``bend`` and open ``bend_bezier.py`` to view the Python source code for a Bézier bend.

   .. image:: image/quickstart1.png

4. Run the script and view the layout:

   Running ``bend_bezier.py`` generates ``bend_bezier.gds`` in the ``local`` folder under ``gpdk`` > ``components`` > ``bend``. If the folder already exists, the script reuses it and overwrites any GDS file of the same name. Steps 4.1 and 4.2 show two ways to run the script in PyCharm.

   4.1. Right-click in the code editor and select ``Run 'bend_bezier'``, as indicated by the red arrow below.

   .. image:: image/quickstart2.png

   Alternatively, make sure the first red arrow points to ``Current File`` or ``bend_bezier``, then click the Run button indicated by the second arrow.

   .. image:: image/quickstart3.png

   4.2. After the script runs successfully, the console displays the message shown below.

   .. image:: image/quickstart4.png

   4.3. Open the GDS file in a layout viewer such as Openlayout. By default, the script creates a single ``BendBezier`` instance with the default parameters.

   .. image:: image/quickstart5.png

5. Use the ``BendBezier`` class to create device instances.

   In ``bend_bezier.py``, ``library +=`` adds an instance to the layout library. The first line creates the default bend. The two additional examples, ``q`` and ``c``, are commented out by default.

   .. code-block:: python

      library += BendBezier()
      # library += BendBezier(name="q", start=(0, 0), controls=[(31, 30)], end=(60, 0), waveguide_type=TECH.WG.FWG.C.WIRE)
      # library += BendBezier(name="c", start=(0, 0), controls=[(0, 30), (60, 30)], end=(60, 0), waveguide_type=TECH.WG.FWG.C.WIRE, transform=fp.translate(0, 40))

   The following parameters define the quadratic Bézier bend named ``q``::

      name="q"                             Name of the bend
      start=(0, 0)                         Starting point of the curve
      controls=[(31, 30)]                  Control point that determines the shape of the curve
      end=(60, 0)                          End point of the curve
      waveguide_type=TECH.WG.FWG.C.WIRE    Waveguide type used for the bend

   The cubic Bézier bend named ``c`` uses two control points, ``(0, 30)`` and ``(60, 30)``. The parameter ``transform=fp.translate(0, 40)`` shifts this bend up by 40 µm.

   For a detailed description of the parameters, refer to the Python script shown below.

   .. image:: image/quickstart6.png

6. Try uncommenting the lines for ``q`` and ``c`` in ``bend_bezier.py`` and changing the control points. Run the script again and reload the GDS file to observe the changes in the layout.



