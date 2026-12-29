Circuit Simulation Models
==============================

This section shows how to simulate an eight-channel cascaded Mach–Zehnder (CMZ) wavelength demultiplexer in PhotoCAD. [#cmz]_ The first three examples define the wavelength splitters used in the circuit. The fourth connects the splitters and uses their simulation models to calculate the transmission spectra of all eight channels.

The four scripts are available in ``gpdk/examples/circuits/demux_1490/``.

Working Principle
------------------------

The CMZ demultiplexer separates eight wavelengths carried by a single input waveguide. The first stage sends the odd-numbered channels to one branch and the even-numbered channels to the other. The second stage divides each group of four into two pairs. The last stage separates each pair so that each output carries one wavelength channel.

.. image:: image/cmz_structure.png

A first-order splitter is a Mach–Zehnder interferometer (MZI). The first directional coupler splits the light between two waveguides of different lengths. The two waves reach the second coupler with a phase difference that varies with wavelength. As they interfere, the fraction of power at each output changes with wavelength.

The order of a splitter is the number of delay sections between successive couplers. The CMZ circuit starts with one third-order splitter (D3), followed by two second-order splitters (D2A and D2B) and four first-order splitters (D1A to D1D). The examples start with a first-order splitter and build up to the complete circuit.

.. image:: image/cmz_splitters.png

Calculating the Arm Length Difference
-----------------------------------------

The arm length difference in the first delay section sets the basic wavelength response of each splitter. The scripts calculate it as the sum of two terms.

.. math::

   \Delta L = \Delta L_{\mathrm{FSR}} + \Delta L_{\mathrm{shift}}

.. math::

   \Delta L_{\mathrm{base}} = \frac{\lambda_0^2}{2\,\mathrm{FSR}\,n_g},
   \qquad
   \Delta L_{\mathrm{FS}} = \frac{\lambda_0}{n_{\mathrm{eff}}}

Here, :math:`\lambda_0` is the centre wavelength, FSR is the design free spectral range, and :math:`n_g` and :math:`n_{\mathrm{eff}}` are the group and effective indices of the waveguide.

Divide :math:`\Delta L_{\mathrm{base}}` by ``L_FSR_coeff`` to set the spacing between transmission peaks. Multiply :math:`\Delta L_{\mathrm{FS}}` by ``L_shift_coeff`` to shift the peaks. For example, D2A and D2B use the same spacing but different offsets to separate different wavelength groups. The table gives the settings in ``example_demux_4.py``.

+----------+-------------+---------------+------------------------------------+---------------------------------------+
| Splitter | L_FSR_coeff | L_shift_coeff | :math:`\Delta L_{\mathrm{FSR}}`    | :math:`\Delta L_{\mathrm{shift}}`     |
+==========+=============+===============+====================================+=======================================+
| D3       | 1           | 0             | :math:`\Delta L_{\mathrm{base}}`   | 0                                     |
+----------+-------------+---------------+------------------------------------+---------------------------------------+
| D2A      | 2           | 0             | :math:`\Delta L_{\mathrm{base}}/2` | 0                                     |
+----------+-------------+---------------+------------------------------------+---------------------------------------+
| D2B      | 2           | 0.75          | :math:`\Delta L_{\mathrm{base}}/2` | :math:`0.75\,\Delta L_{\mathrm{FS}}`  |
+----------+-------------+---------------+------------------------------------+---------------------------------------+
| D1A      | 4           | 0             | :math:`\Delta L_{\mathrm{base}}/4` | 0                                     |
+----------+-------------+---------------+------------------------------------+---------------------------------------+
| D1B      | 4           | 0.25          | :math:`\Delta L_{\mathrm{base}}/4` | :math:`0.25\,\Delta L_{\mathrm{FS}}`  |
+----------+-------------+---------------+------------------------------------+---------------------------------------+
| D1C      | 4           | 0.125         | :math:`\Delta L_{\mathrm{base}}/4` | :math:`0.125\,\Delta L_{\mathrm{FS}}` |
+----------+-------------+---------------+------------------------------------+---------------------------------------+
| D1D      | 4           | 0.375         | :math:`\Delta L_{\mathrm{base}}/4` | :math:`0.375\,\Delta L_{\mathrm{FS}}` |
+----------+-------------+---------------+------------------------------------+---------------------------------------+

The three splitter classes calculate the delay lengths in the same way. In the following excerpt from ``example_demux_1st.py``, ``FSR`` is the design free spectral range. The script converts the centre wavelength and FSR from nm to m before calculating the lengths in µm.

.. code-block:: python

    base_length = 50  # um
    delta_L_base = (lambda_center**2 / 2 / FSR / ng) * 1e6
    delta_L_FS = (lambda_center / neff) * 1e6
    delta_L_FSR = delta_L_base / L_FSR_coeff
    delta_L_shift = delta_L_FS * L_shift_coeff
    delta_L = delta_L_FSR + delta_L_shift

Example 1: DEMUX_1
--------------------------

In ``example_demux_1st.py``, two 50/50 directional couplers are connected by the two waveguides shown below. The main block uses the settings of D1B in the table.

.. code-block:: python

    device = fp.create_links(
        waveguide_linker=fp.partial(
            fp.WaveguideBetween,
            straight_type=TECH.WG.FWG.C.WIRE,
            bend_factory=TECH.WG.FWG.C.WIRE.BEND_CIRCULAR,
        ),
        specs=[
            fp.LinkBetween(
                DC1["op_2"],
                DC2["op_1"],
                target_length=base_length,
            ),
            fp.LinkBetween(DC1["op_3"], DC2["op_0"], target_length=base_length + delta_L),
        ],
    )
    insts += device

.. image:: image/demux_1_layout.png

In ``sim_model()``, ``self.get()`` retrieves the two couplers by their layout instance names. The ``models`` dictionary assigns a simulation model to each coupler. The straight sections and bends along both arms use their own gpdk models.

.. code-block:: python

    def sim_model(self, left_coupling: float = 0.5, right_coupling: float = 0.5):
        left_dc = self.get("DC1", pdk.DC_050)
        right_dc = self.get("DC2", pdk.DC_050)
        models = {
            left_dc: left_dc.sim_model(coupling_te=left_coupling, coupling_tm=left_coupling),
            right_dc: right_dc.sim_model(coupling_te=right_coupling, coupling_tm=right_coupling),
        }
        return fp.sim.CircuitModel(self, self.netlist(), models)

``fp.sim.CircuitModel()`` uses the port connections in ``self.netlist()`` to combine these models into a single model for the splitter. The main program calls ``demux1.sim_model()`` to obtain this model and ``simulate_scatter()`` to calculate its scattering matrix at 1,000 wavelengths from 1475 to 1505 nm.

.. code-block:: python

    demux1 = DEMUX_1(L_FSR_coeff=4, L_shift_coeff=0.25)
    model = demux1.sim_model(left_coupling=0.5, right_coupling=0.5)

    wl = np.linspace(1.475, 1.505, 1000) * 1e-6  # wl0 is in m, instead of um
    smatrix = model.simulate_scatter(wl)  # type: ignore

Run ``example_demux_1st.py`` to view the layout and the transmission spectrum. The script plots ``smatrix[op_1, op_3]`` as power transmission in dB. The peaks mark wavelengths that pass from ``op_3`` to ``op_1`` with the least loss.

.. image:: image/demux_1_spectrum.png

Example 2: DEMUX_2
------------------------

The second-order splitter in ``example_demux_2st.py`` uses three directional couplers with splitting ratios of 50/50, 71/29 and 92/8. The middle coupler connects the two pairs of arms. The first pair has a length difference of :math:`\Delta L`. In the second pair, the longer arm is on the opposite side and the length difference is :math:`2\Delta L`.

The following two entries in ``specs`` define the additional waveguides between ``DC2`` and ``DC3``.

.. code-block:: python

    fp.LinkBetween(DC2["op_2"], DC3["op_1"], target_length=base_length + 2 * delta_L),
    fp.LinkBetween(DC2["op_3"], DC3["op_0"], target_length=base_length),

The main block uses the settings of D2B. The additional parameter ``mid_coupling`` sets the coupling ratio of ``DC2``. Run the script to compare the transmission from ``op_3`` and ``op_4`` to ``op_1``.

.. code-block:: python

    model = demux2.sim_model(left_coupling=0.5, mid_coupling=0.29, right_coupling=0.08)

.. image:: image/demux_2_layout.png

.. image:: image/demux_2_spectrum.png

Compare the two curves at the same wavelength. Where one curve reaches a peak, the other is near a minimum. The two port pairs therefore transmit different groups of wavelengths.

Example 3: DEMUX_3
------------------------

The third-order splitter in ``example_demux_3st.py`` uses four directional couplers with splitting ratios of 50/50, 80/20, 80/20 and 96/4. The first two pairs of arms follow the same length expressions as the second-order splitter. The last pair introduces an additional phase shift of :math:`\pi` at the centre wavelength.

The script converts this phase shift to a length, ``Lpi``, equal to half the guided wavelength. The third pair of arms therefore has a length difference of ``2 * delta_L + Lpi``.

.. code-block:: python

    Lpi = (lambda_center / (2 * neff)) * 1e6

.. code-block:: python

    (DC1["op_2"] >> DC2["op_1"], base_length),
    (DC1["op_3"] >> DC2["op_0"], base_length + delta_L),
    (DC2["op_2"] >> DC3["op_1"], base_length + 2 * delta_L),
    (DC2["op_3"] >> DC3["op_0"], base_length),
    (DC3["op_2"] >> DC4["op_1"], base_length + 2 * delta_L + Lpi),
    (DC3["op_3"] >> DC4["op_0"], base_length),

The default values of ``DEMUX_3()`` correspond to D3. The model sets the coupling ratios of the two middle couplers separately using ``mid_coupling`` and ``mid2_coupling``.

.. code-block:: python

    model = demux3.sim_model(left_coupling=0.5, mid_coupling=0.20, mid2_coupling=0.20, right_coupling=0.04)

.. image:: image/demux_3_layout.png

.. image:: image/demux_3_spectrum.png

Run ``example_demux_3st.py`` and compare the two spectra over the same wavelength range as in Example 2. D3 has more closely spaced passbands, allowing the first stage of the CMZ circuit to separate alternating channels.

Example 4: CMZ
---------------------

In ``example_demux_4.py``, the ``CMZ`` class places the seven splitters according to the table above. The two outputs of D3 connect to D2A and D2B. D2A feeds D1A and D1B, while D2B feeds D1C and D1D.

.. code-block:: python

    fp.LinkBetween(start=demux_3st["op_4"], end=demux_2stA["op_2"]),
    fp.LinkBetween(start=demux_3st["op_3"], end=demux_2stB["op_1"]),
    fp.LinkBetween(start=demux_2stA["op_4"], end=demux_1stA["op_2"]),
    fp.LinkBetween(start=demux_2stA["op_3"], end=demux_1stB["op_1"]),
    fp.LinkBetween(start=demux_2stB["op_4"], end=demux_1stC["op_2"]),
    fp.LinkBetween(start=demux_2stB["op_3"], end=demux_1stD["op_1"]),

The circuit exposes the two input ports of D3 as ``In1`` and ``In2``. Each first-order splitter contributes two output ports. For example, ``op_4`` and ``op_3`` of D1A become ``Out_lambda1`` and ``Out_lambda2``. The other three splitters follow the same order.

.. image:: image/cmz_layout.png

Each splitter has two input ports. Only one input of each of the two second-order and four first-order splitters connects to the preceding stage. This leaves six input ports unconnected in the layout.

In this example, ``simpre_netlist()`` calls ``self.interconnect()`` to obtain the netlists and connects the six ports in pairs in the optical netlist. These three connections affect the simulation only. They add no waveguides to the layout.

.. code-block:: python

    optical_netlist += D2A[fp.IOwnedPort, "op_1"] >> D2B[fp.IOwnedPort, "op_2"]
    optical_netlist += D1A[fp.IOwnedPort, "op_1"] >> D1B[fp.IOwnedPort, "op_2"]
    optical_netlist += D1C[fp.IOwnedPort, "op_1"] >> D1D[fp.IOwnedPort, "op_2"]

    return optical_netlist, electrical_netlist

Each splitter already has a ``sim_model()`` method. The top-level ``models`` dictionary therefore assigns a model to each splitter in the same way that ``DEMUX_1`` assigned a model to each coupler. The final call to ``fp.sim.CircuitModel`` uses the updated netlist from ``self.simpre_netlist()``.

.. code-block:: python

    models = {
        D3: D3.sim_model(left_coupling=0.5, mid_coupling=0.20, mid2_coupling=0.20, right_coupling=0.04),
        D2A: D2A.sim_model(left_coupling=0.5, mid_coupling=0.29, right_coupling=0.08),
        D2B: D2B.sim_model(left_coupling=0.5, mid_coupling=0.29, right_coupling=0.08),
        D1A: D1A.sim_model(left_coupling=0.5, right_coupling=0.5),
        D1B: D1B.sim_model(left_coupling=0.5, right_coupling=0.5),
        D1C: D1C.sim_model(left_coupling=0.5, right_coupling=0.5),
        D1D: D1D.sim_model(left_coupling=0.5, right_coupling=0.5),
    }
    return fp.sim.CircuitModel(self, self.simpre_netlist(), models)

Run ``example_demux_4.py`` to export the layout and plot the eight transmission spectra. The script pairs ``In2`` with ``Out_lambda1`` through ``Out_lambda8`` in that order.

.. image:: image/cmz_spectrum.png

Compare the eight curves at the centre of a passband. The curve with the highest transmission identifies the channel selected at that wavelength. The other curves show how much light leaks into the neighbouring channels.


.. [#cmz] Horst, F., Green, W. M., Assefa, S., Shank, S. M., Vlasov, Y. A., & Offrein, B. J. (2013). Cascaded Mach-Zehnder wavelength filters in silicon photonics for low loss and flat pass-band WDM (de-)multiplexing. Optics express, 21(10), 11652–11658.