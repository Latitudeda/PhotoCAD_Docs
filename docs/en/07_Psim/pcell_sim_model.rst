PCell Simulation Models
================================

A PCell defines the layout and ports of a component. Its simulation model describes how light travels between those ports. In gpdk, you can pass component parameters to a built-in PSim model or import S-parameters from a file.

PSim Model Configuration
-----------------------------------

Registering a Simulation Model
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

To use a built-in PSim model, add ``@fp.simulation(psim="psim_model")`` above the PCell class and define the ``psim_model`` property inside the class. The name in the decorator must match the property name.

In ``gpdk/components/straight/straight.py``, the decorator above ``Straight`` specifies where PhotoCAD can find the model configuration.

.. code-block:: python

    @fp.simulation(psim="psim_model")
    class Straight(fp.IWaveguideLike, fp.PCell[fp.IOwnedPort]):

Within ``Straight``, ``psim_model`` is defined alongside ``build()``. The two methods use the same waveguide length. The layout uses it to draw the straight section, and the simulation model uses it to calculate propagation along that section.

.. code-block:: python

    @cached_property
    def psim_model(self) -> Tuple[type, Mapping[str, str], Mapping[str, Any]]:
        import psim

        TECH = get_technology()
        parameters = self.waveguide_type.extra_property(TECH.SIMULATION.WG.PARAMETERS)

        return (
            psim.Waveguide,
            {},
            dict(
                length=self.length,
                wl0=parameters.wl * 1e-6,
                loss_te=parameters.loss,
                neff_te=parameters.neff,
                ng_te=parameters.ng,
                loss_tm=parameters.loss,
                neff_tm=parameters.neff,
                ng_tm=parameters.ng,
            ),
        )

Read the three return values in order. ``psim.Waveguide`` selects the built-in waveguide model. The empty dictionary keeps the layout port names. The last dictionary supplies the parameters for this waveguide instance.

Defining Model Parameters
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The PCell and the simulation model share ``self.length``. When you create a longer waveguide, both the layout and the model use the new length. The remaining values come from the entry for the selected waveguide type in ``gpdk/technology/simulation.py``.

+--------------------------+--------------------------+-----------------------------------------------------+
| Model parameter          | Source                   | Description                                         |
+==========================+==========================+=====================================================+
| ``length``               | ``self.length``          | Waveguide length as defined in the layout.          |
+--------------------------+--------------------------+-----------------------------------------------------+
| ``wl0``                  | ``parameters.wl * 1e-6`` | Reference wavelength converted from µm to m.        |
+--------------------------+--------------------------+-----------------------------------------------------+
| ``neff_te``, ``neff_tm`` | ``parameters.neff``      | Effective index at the reference wavelength.        |
+--------------------------+--------------------------+-----------------------------------------------------+
| ``ng_te``, ``ng_tm``     | ``parameters.ng``        | Group index used to describe wavelength dependence. |
+--------------------------+--------------------------+-----------------------------------------------------+
| ``loss_te``, ``loss_tm`` | ``parameters.loss``      | Propagation loss for each polarization.             |
+--------------------------+--------------------------+-----------------------------------------------------+

In addition to the default parameters defined in ``psim_model``, users can specify model parameters directly when calling ``sim_model()``.

.. code-block:: python

    dc = pdk.DC_050()
    model = dc.sim_model(coupling_te=0.45, coupling_tm=0.5)

The specified parameters override the default values for the current simulation without modifying the PCell layout or the default model configuration.

Mapping Model Ports
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

When the model and the PCell use the same names for corresponding ports, return an empty dictionary as in ``Straight``. If the numbering differs, use the **PSim port name as the key** and the **PCell port name as the value**.

In ``gpdk/components/directional_coupler/directional_coupler_bend.py``, ``DirectionalCouplerBend`` maps the four ports of ``psim.DirectionalCoupler`` as follows.

.. code-block:: python

    @cached_property
    def psim_model(self) -> Tuple[type, Mapping[str, str], Mapping[str, Any]]:
        import psim

        return (
            psim.DirectionalCoupler,
            {"op_0": "op_1", "op_1": "op_2", "op_2": "op_3", "op_3": "op_0"},
            dict(
                coupling_te=0.5,
                coupling_tm=0.5,
            ),
        )

For example, the first entry connects PSim port ``op_0`` to layout port ``op_1``. When connecting this PCell to another component, use the layout port name ``dc["op_1"]``.

.. image:: image/psim_port.png

Running the Simulation
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Run ``straight.py``. Its main block creates a ``Straight`` instance with ``TECH.WG.FWG.C.EXPANDED``. Calling ``wg.sim_model()`` obtains the model configured by ``wg.psim_model``. The example then evaluates the scattering matrix at 1,000 wavelengths.

.. code-block:: python

    wg = Straight(waveguide_type=TECH.WG.FWG.C.EXPANDED)
    model = wg.sim_model()
    wl = np.linspace(1.53, 1.57, 1000)
    smatrix = model.simulate_scatter(wl)

The plot labelled ``op_0<-op_1`` shows power transmission from ``op_1`` to ``op_0``. In the plotting code, ``p2r()`` combines the magnitude and phase into a complex field coefficient. Squaring its absolute value gives the power transmission.

.. image:: image/straight.png

Importing S-Parameter Files
-----------------------------------

If you already have S-parameters for a component, use ``fp.sim.import_from_dat()`` to read them. In gpdk, the model definition and data file for the linear taper are stored together in ``gpdk/components/taper/`` as ``taper_linear.py`` and ``TaperLinear.dat``.

S-Parameter File Format
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The first two lines declare the taper ports. Each data block identifies a pair of ports and modes, followed by the number of rows and columns. The following excerpts show the port declarations and the beginning of the block for transmission from ``op_1`` to ``op_0``.

.. code-block:: text

    ["op_0","LEFT"]
    ["op_1","RIGHT"]

.. code-block:: text

    ("op_0","TE",1,"op_1",1,"transmission")
    (36,3)
    1.915606760383e+14 9.332540000000e-01 -1.652219342302e+00
    1.916824012319e+14 9.332540000000e-01 -1.560440708578e+00

Each of the 36 rows contains frequency in Hz, linear field magnitude and phase in radians. The file contains four TE blocks for the two transmission and two reflection terms. A mode mapping tells the reader how to interpret the mode numbers in the file.

Importing S-Parameters
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

In ``taper_linear.py``, ``TaperLinearSimModel`` inherits from ``fp.sim.SimModel``. Its ``simulate_scatter()`` method calls ``fp.sim.import_from_dat()`` to read the file and return the scattering matrix at the requested wavelengths.

.. code-block:: python

    class TaperLinearSimModel(fp.sim.SimModel):
        def simulate_scatter(self, wavelengths: Sequence[float]) -> fp.IScatterMatrix:
            def mode_mapper(mode: int) -> fp.WaveguideMode:
                if mode == 1:
                    return fp.WaveguideMode.TE
                elif mode == 2:
                    return fp.WaveguideMode.TM
                raise ValueError(f"Invalid mode: {mode}")

            S = fp.sim.import_from_dat(Path(__file__).parent / "TaperLinear.dat", mode_mapper=mode_mapper, wavelengths=wavelengths)
            return S

+--------------------+---------------------------------------------------------------+
| Argument           | Description                                                   |
+====================+===============================================================+
| ``file``           | Path to the DAT file.                                         |
+--------------------+---------------------------------------------------------------+
| ``mode_mapper``    | Maps a file mode number to a PhotoCAD waveguide mode.         |
+--------------------+---------------------------------------------------------------+
| ``wavelengths``    | Wavelengths at which to evaluate the file data.               |
+--------------------+---------------------------------------------------------------+

Check the mode numbers in your file before reusing ``mode_mapper``. In this example, mode 1 maps to TE and mode 2 maps to TM. The supplied file contains only mode 1, so a TM simulation would require additional data.

Applying the Model to a PCell
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The ``data_sim_model()`` method belongs to the ``TaperLinear`` PCell. It returns an instance of the file-based model defined in the same module.

.. code-block:: python

    def data_sim_model(self) -> ISimModel:
        return TaperLinearSimModel()

The two calls select different models for the same taper. ``taper.sim_model()`` uses the registered PSim model. ``taper.data_sim_model()`` uses ``TaperLinear.dat``. Changing the taper length alone leaves the sampled data unchanged.

Running the Simulation
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Run ``taper_linear.py``. The main block exports several taper layouts, then creates a default ``TaperLinear`` instance for the simulation. It selects the file-based model and plots power transmission from ``op_1`` to ``op_0``.

.. code-block:: python

    taper = TaperLinear()
    model = taper.data_sim_model()
    wl = np.linspace(1.53, 1.57, 1000)
    smatrix = model.simulate_scatter(wl)

The transmission block shown above has a constant field magnitude of 0.933254. Its power transmission is approximately 0.871, so the curve is horizontal. The original script plots power only. The phase varies across the file samples and cannot be verified from this plot.

.. image:: image/taper.png
