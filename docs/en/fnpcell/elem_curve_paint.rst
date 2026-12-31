.. _api_elem_curve_paint:

CurvePaint
==========

``fp.el.CurvePaint`` provides factory methods that define how layout
elements are generated along a geometric curve. A curve paint can create a
continuous strip, place repeated patterns, use a custom sampler, combine
multiple paints, or build paints from a layer profile.

The function definitions are available in
``fnpcell`` > ``element`` > ``curve_paint.pyi``.

Factory Methods
---------------

``ContinuousLayer``
^^^^^^^^^^^^^^^^^^^^^^^

Draws a continuous strip along a curve on the specified layer. The width
and offset can vary along the curve.

.. code-block:: text

    ContinuousLayer(
        *,
        layer,
        width,
        offset=0,
        extension=(0, 0),
        final_offset=None,
        final_width=None,
        taper_function=TaperLinear(),
        line_cap=(None, None),
    )

``layer`` and ``width`` are required. ``offset`` positions the strip
relative to the curve, while ``final_offset`` and ``final_width``
define optional end values. ``extension`` adds straight lengths at the two
ends. ``taper_function`` controls the transition, and ``line_cap`` defines
the start and end cap shapes.

``PeriodicSampling``
^^^^^^^^^^^^^^^^^^^^^^^^

Places a repeated element or pattern factory along a curve at a specified
period. By default, each pattern is rotated to follow the curve direction.

.. code-block:: text

    PeriodicSampling(
        *,
        pattern=None,
        pattern_factory=None,
        period,
        reserved_ends=(0, 0),
        offset=0,
        final_offset=None,
        taper_function=TaperLinear(),
        rotate=True,
    )

``period`` is required. Supply exactly one of ``pattern`` and ``pattern_factory``
to define the repeated element. ``reserved_ends`` leaves unpainted lengths at
the start and end. ``offset``, ``final_offset``, and ``taper_function``
control the placement offset along the curve. ``rotate`` controls whether
each pattern follows the local curve direction.

``Sampling``
^^^^^^^^^^^^^^^^

Uses a custom curve sampler to determine the positions and elements placed
along a curve.

.. code-block:: text

    Sampling(
        *,
        sampler,
        offset=0,
        final_offset=None,
        taper_function=TaperLinear(),
        rotate=True,
    )

``sampler`` is required and provides the sampled positions and elements.
``offset``, ``final_offset``, and ``taper_function`` control the
placement offset, while ``rotate`` controls alignment with the curve.

``Composite``
^^^^^^^^^^^^^^^^^

Combines multiple curve paints so that they can be applied to the same curve
together.

.. code-block:: text

    Composite(paints, /)

``paints`` is an iterable containing the curve paints to combine.

``from_profile``
^^^^^^^^^^^^^^^^^^^^

Creates a composite curve paint from layer, offset, width, and extension
profiles. An optional final profile can define a taper along the curve.

.. code-block:: text

    from_profile(
        profile,
        *,
        taper_function=TaperLinear(),
        final_profile=None,
    )

Each entry in ``profile`` specifies a layer, the offsets and widths of the
strips on that layer, and the extensions at both ends.
Use ``final_profile`` to set the values at the end of the curve and
``taper_function`` to control the transition between the two profiles.

Basic Usage
-----------

The first example paints a continuous ``M1_DRW`` strip along an arc. The
second example places rectangular ``N_DRW`` patterns periodically along
another arc. The next examples use ``pattern_factory`` and ``Sampling`` for
custom patterns, ``Composite`` to combine paints, and ``from_profile`` to
taper a strip. The final two examples compare ``line_cap`` shapes on
straight strips.

.. code-block:: python

    import fnpcell.all as fp
    from gpdk.technology import get_technology


    class CurvePaintExamples(fp.PCell):
        def build(self):
            insts, elems, ports = super().build()
            TECH = get_technology()

            arc = fp.g.Arc(radius=10, initial_degrees=0, final_degrees=120)
            line = fp.g.Line(length=18, anchor=fp.Anchor.CENTER)

            # Tapered strip along an arc
            continuous_paint = fp.el.CurvePaint.ContinuousLayer(
                layer=TECH.LAYER.M1_DRW,
                width=2,
                final_width=5,
                taper_function=fp.TaperFunction.LINEAR,
            )
            continuous = continuous_paint(arc)
            elems += continuous

            # Repeated rectangles along an arc
            pattern = fp.el.Rect(
                width=1.5,
                height=3,
                center=(0, 0),
                layer=TECH.LAYER.N_DRW,
            )
            periodic_paint = fp.el.CurvePaint.PeriodicSampling(
                pattern=pattern,
                period=4,
                reserved_ends=(2, 3),
                rotate=False,
            )
            periodic = periodic_paint(arc.translated(27, 0))
            elems += periodic

            # Patterns sized by distance along the arc, with a changing offset
            def make_pattern(curve, position):
                return fp.el.Rect(
                    width=1 + position / curve.curve_length,
                    height=3,
                    center=(0, 0),
                    layer=TECH.LAYER.N_DRW,
                )

            variable_paint = fp.el.CurvePaint.PeriodicSampling(
                pattern_factory=make_pattern,
                period=4,
                offset=-1,
                final_offset=1,
                taper_function=fp.TaperFunction.LINEAR,
            )
            variable = variable_paint(arc.translated(0, -16))
            elems += variable

            # Custom sampling at three unevenly spaced distances
            def sample_pattern(curve):
                for fraction in (0.15, 0.45, 0.85):
                    yield fraction * curve.curve_length, pattern

            sampled_paint = fp.el.CurvePaint.Sampling(
                sampler=sample_pattern,
                offset=0,
                final_offset=2,
                taper_function=fp.TaperFunction.LINEAR,
                rotate=True,
            )
            sampled = sampled_paint(arc.translated(27, -16))
            elems += sampled

            # Combine repeated patterns with a strip that extends past the line ends
            extended_paint = fp.el.CurvePaint.ContinuousLayer(
                layer=TECH.LAYER.M1_DRW,
                width=2,
                offset=-3,
                final_offset=-4,
                extension=(1, 2),
            )
            composite_paint = fp.el.CurvePaint.Composite(
                [extended_paint, periodic_paint]
            )
            composite = composite_paint(line.translated(4, -24))
            elems += composite

            # Taper the strip from the initial profile to the final profile
            profile = [(TECH.LAYER.FWG_COR, [(0, [2])], (0, 0))]
            final_profile = [(TECH.LAYER.FWG_COR, [(1, [5])], (0, 0))]
            profile_paint = fp.el.CurvePaint.from_profile(
                profile,
                final_profile=final_profile,
                taper_function=fp.TaperFunction.LINEAR,
            )
            profiled = profile_paint(line.translated(31, -24))
            elems += profiled

            # Round caps
            round_paint = fp.el.CurvePaint.ContinuousLayer(
                layer=TECH.LAYER.FWG_COR,
                width=5,
                line_cap=(fp.el.LineCapRound(), fp.el.LineCapRound()),
            )
            round_caps = round_paint(line.translated(4, -35))
            elems += round_caps

            # Triangular caps
            triangular_paint = fp.el.CurvePaint.ContinuousLayer(
                layer=TECH.LAYER.FWG_COR,
                width=5,
                line_cap=(
                    fp.el.LineCapTriangle(ratio=0.6),
                    fp.el.LineCapTriangle(ratio=0.6),
                ),
            )
            triangular_caps = triangular_paint(line.translated(31, -35))
            elems += triangular_caps

            return insts, elems, ports


    fp.plot(CurvePaintExamples())

.. image:: image/elem_curve_paint_basic.png
   :alt: Continuous, sampled, and combined paints with separate round and triangular caps
   :align: center
   :width: 640px
