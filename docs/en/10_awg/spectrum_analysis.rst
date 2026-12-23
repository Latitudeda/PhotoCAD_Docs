Spectrum Analysis
=================

Use the processed workbook from :doc:`single_run` to compare the 16
outputs. Start with the insertion loss at each peak, then check whether
adjacent peaks are separated by the design spacing of 0.8 nm.

Read the channel metrics
------------------------

The workbook ``AWG_process_data_*.xlsx`` contains one sheet per metric.
The example below uses the sheet names as written in the file. Each row
in the first four sheets listed here describes one output channel.

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Sheet
     - Quantity
   * - ``中心波长``
     - Wavelength at the channel peak (µm)
   * - ``插损``
     - Insertion loss at the peak (dB)
   * - ``3dB带宽``
     - Passband width at 3 dB below the peak (nm)
   * - ``串扰``
     - Crosstalk reported for the channel (dB)
   * - ``通道间隔``
     - Spacing between neighboring channel centers (nm)

For 16 channels there are 15 spacings. The script reads just the channel
or interval rows, leaving out the summary values. It converts the center
wavelengths to nm before checking their differences against the spacing
sheet.

Compare the outputs
-------------------

Run :doc:`single_run` first. Save the following block as
``spectrum_analysis.py`` beside ``single_run.py`` and run it. The script
reads the last completed run and saves ``awg_metrics.png`` in its folder.

.. code-block:: python

   from pathlib import Path

   import matplotlib.pyplot as plt
   import numpy as np
   from openpyxl import load_workbook

   root = Path(__file__).resolve().parent / "local"
   output = root / (root / "last_run.txt").read_text().strip()
   file, = output.glob("AWG_process_data_*.xlsx")
   book = load_workbook(file, read_only=True, data_only=True)


   def column(sheet, count):
       rows = book[sheet].iter_rows(min_row=2, max_row=count + 1, values_only=True)
       return np.array([row[1] for row in rows], dtype=float)


   # Skip the summary rows at the end of each sheet
   loss = column("插损", 16)
   centers = 1000 * column("中心波长", 16)
   spacing = column("通道间隔", 15)
   bandwidth = column("3dB带宽", 16)
   crosstalk = column("串扰", 16)
   book.close()

   np.testing.assert_allclose(np.diff(centers), spacing)
   print(f"Mean spacing = {spacing.mean():.4f} nm")
   print(f"Loss spread = {np.ptp(loss):.3f} dB")
   print(f"Channel 8 bandwidth = {bandwidth[7]:.3f} nm")
   print(f"Channel 8 crosstalk = {crosstalk[7]:.2f} dB")

   channels = np.arange(1, 17)
   fig, (top, bottom) = plt.subplots(2, 1, figsize=(9, 5), sharex=True)
   top.bar(channels, loss, color="#315eab", width=0.72)
   top.set(ylabel="Insertion loss (dB)", ylim=(0, 5.2))
   top.set_title("Loss by output channel", loc="left")
   bottom.axhline(0.8, color="#b04a13", ls="--", label="Target  0.8 nm")
   bottom.plot(channels[:-1] + 0.5, spacing, "o-", color="#00776d")
   bottom.set(xlabel="Output channel", ylabel="Spacing (nm)", ylim=(0.78, 0.85))
   bottom.set_title("Spacing between adjacent peaks", loc="left")
   bottom.legend(loc="upper left", frameon=False)
   bottom.set_xticks(channels)
   for ax in (top, bottom):
       ax.grid(axis="y", alpha=0.2)
       ax.set_axisbelow(True)
   fig.tight_layout()
   fig.savefig(output / "awg_metrics.png", dpi=160)
   plt.show()

.. figure:: image/awg_metrics.png
   :width: 680px
   :align: center
   :alt: Insertion loss is higher at the edges of the array. Spacing between adjacent channel peaks varies between 0.792 and 0.828 nm.

   Each bar shows the insertion loss of one channel. Each green point
   lies between the two channels used to calculate the spacing.

.. code-block:: text

   Mean spacing = 0.7968 nm
   Loss spread = 3.178 dB
   Channel 8 bandwidth = 0.468 nm
   Channel 8 crosstalk = -37.00 dB

Interpret the results
---------------------

Channel 1 has the largest insertion loss (4.603 dB) and channel 9 has
the smallest (1.424 dB). The script subtracts the unrounded values to
obtain the loss spread. This is the ``Unbalance`` entry in the loss sheet.

The two central peaks are at 1549.604 and 1550.396 nm, a separation of
0.792 nm. The larger spacings between channels 6 and 7 and between
channels 11 and 12 are 0.828 nm. The difference between these two spacing
values is 0.036 nm, exactly one wavelength step. To check how much the
sampling affects the result, increase ``SampleNumberOfWavelength`` while
keeping ``BandwidthOfSpetrum`` fixed.

The next example uses :doc:`s_parameter_export` to check the peak of
channel 8 against the transmission from ``In_0`` to ``Out_7``.
