PCell Parameter Reference
=========================

The entries follow the declaration order in ``fnpcell/lang/params.pyi``.
Each example shows a field in an ``fp.PCell`` class. In the signatures,
``...`` as a default means the argument is unset. The bounds ``min``
and ``max`` are inclusive. Use ``invalid`` to exclude specific values.

The examples use ``import fnpcell.all as fp`` and ``TECH = get_technology()``.
Import ``Sequence`` from ``typing`` and ``pi`` from ``math`` where needed.

IParam
------

This interface represents a parameter declaration. The parameter factories
below implement it and validate values when a PCell is created.

.. code-block:: python

   # Shared interface implemented by PCell parameter declarations.
   class IParam(ABC):
       def validate(self, context: object, value: Optional[Any]) -> Any: ...

**Example**

.. code-block:: python

   parameter: fp.IParam = fp.FloatParam(default=1.0)

Param
-----

Use the general parameter factory when a dedicated parameter does not match
the value you need. Here a tuple holds the two endpoints of an interval.

.. code-block:: python

   # Declare a parameter with a caller-defined type constraint.
   def Param(
       type: Optional[_Type] = None,                          # Allowed value type
       default: Any = ...,                                    # Value if omitted
       default_factory: Union[str, Callable[[], Any]] = ...,  # Method name or callable
       locked: bool = False,                                  # Block overrides
       repr: Optional[bool] = None,                           # Show in object repr
       title: Optional[str] = None,                           # Display title
       doc: Optional[str] = None,                             # Parameter description
   ) -> Any: ...

**Example**

.. code-block:: python

   interval: tuple = fp.Param(type=tuple, default=(0, 10))

BooleanParam
------------

Use a Boolean value to control whether ``build()`` includes an optional
feature. For example, put the label creation code inside ``if
self.show_label:`` so that ``False`` omits the label while keeping the pad.

.. code-block:: python

   # Enable or disable an optional feature of the PCell.
   def BooleanParam(
       default: Optional[bool] = ...,                         # Default switch state
       default_factory: Union[str, Callable[[], Any]] = ...,  # Method name or callable
       locked: bool = False,                                  # Block overrides
       repr: Optional[bool] = None,                           # Show in object repr
       title: Optional[str] = None,                           # Display title
       doc: Optional[str] = None,                             # Parameter description
   ) -> Any: ...

**Example**

.. code-block:: python

   show_label: bool = fp.BooleanParam(default=True)

CallableParam
-------------

Store a callable so a caller can supply different behavior without editing the
PCell. In this example, calling self.offset() returns the offset value.

.. code-block:: python

   # Pass a function for the PCell to call.
   def CallableParam(
       default: Optional[Callable[[], Any]] = ...,            # Value if omitted
       default_factory: Union[str, Callable[[], Any]] = ...,  # Method name or callable
       locked: bool = False,                                  # Block overrides
       repr: Optional[bool] = None,                           # Show in object repr
       title: Optional[str] = None,                           # Display title
       doc: Optional[str] = None,                             # Parameter description
   ) -> Any: ...

**Example**

.. code-block:: python

   offset: Callable[[], float] = fp.CallableParam(default=lambda: 5.0)

LayerParam
----------

Pass a layer object from ``TECH.LAYER`` to choose where an element is drawn.
When a rectangle uses ``layer=self.layer``, changing the layer from M1 to M2
keeps its dimensions and position.

.. code-block:: python

   # Choose the drawing layer independently of the element geometry.
   def LayerParam(
       default: Optional[ILayer] = ...,                       # Default drawing layer
       default_factory: Union[str, Callable[[], Any]] = ...,  # Method name or callable
       locked: bool = False,                                  # Block overrides
       repr: Optional[bool] = None,                           # Show in object repr
       title: Optional[str] = None,                           # Display title
       doc: Optional[str] = None,                             # Parameter description
   ) -> Any: ...

**Example**

.. code-block:: python

   layer: fp.ILayer = fp.LayerParam(default=TECH.LAYER.M1_DRW)

**Choosing a default layer**

A direct default such as ``TECH.LAYER.M1_DRW`` is evaluated when Python
defines the class. Use ``fp.USE_DEFAULT_FACTORY`` when the layer should
depend on another field or when you want to defer the technology lookup
until the PCell needs a default.

.. code-block:: python

   use_m2: bool = fp.BooleanParam(default=False)
   layer: fp.ILayer = fp.LayerParam(default=fp.USE_DEFAULT_FACTORY)

   def _default_layer(self):
       layers = get_technology().LAYER
       return layers.M2_DRW if self.use_m2 else layers.M1_DRW

For a PCell named ``Pad``, ``Pad()`` selects M1 and ``Pad(use_m2=True)``
selects M2. An explicit value takes precedence. For example,
``Pad(use_m2=True, layer=TECH.LAYER.M1_DRW)`` uses M1 without calling
``_default_layer()``.

WaveguideTypeParam
------------------

Choose the waveguide cross section to draw along a centerline. Calling
``self.waveguide_type(curve=line)`` applies the selected type's core and cladding layers
and widths to the same path.

.. code-block:: python

   # Select the cross section used to draw a waveguide along a curve.
   def WaveguideTypeParam(
       type: Type[IWaveguideType] = IWaveguideType,           # Allowed value type
       default: Optional[IWaveguideType] = ...,               # Default waveguide type
       default_factory: Union[str, Callable[[], Any]] = ...,  # Method name or callable
       locked: bool = False,                                  # Block overrides
       repr: Optional[bool] = None,                           # Show in object repr
       title: Optional[str] = None,                           # Display title
       doc: Optional[str] = None,                             # Parameter description
   ) -> Any: ...

**Example**

.. code-block:: python

   waveguide_type: fp.IWaveguideType = fp.WaveguideTypeParam(
       default=TECH.WG.FWG.C.WIRE,
   )

GPDK components such as ``Straight`` use ``fp.USE_DEFAULT_FACTORY``. When the
caller omits ``waveguide_type``, PhotoCAD calls ``_default_waveguide_type()`` on
the PCell. This lets the class defer the waveguide lookup until an instance
needs it.

.. code-block:: python

   waveguide_type: fp.IWaveguideType = fp.WaveguideTypeParam(
       default=fp.USE_DEFAULT_FACTORY,
   )

   def _default_waveguide_type(self):
       return get_technology().WG.FWG.C.WIRE

MetalLineTypeParam
------------------

Choose a single metal line type that defines the layer and line width along a
curve. For example, ``self.metal_line_type(curve=line)`` uses the M2 layer and a width
of 20 µm with the GPDK default shown below.

.. code-block:: python

   # Apply one metal line type along the full length of a trace.
   def MetalLineTypeParam(
       type: Type[IMetalLineType] = IMetalLineType,           # Allowed value type
       default: Optional[IMetalLineType] = ...,               # Default metal type
       default_factory: Union[str, Callable[[], Any]] = ...,  # Method name or callable
       locked: bool = False,                                  # Block overrides
       repr: Optional[bool] = None,                           # Show in object repr
       title: Optional[str] = None,                           # Display title
       doc: Optional[str] = None,                             # Parameter description
   ) -> Any: ...

**Example**

.. code-block:: python

   metal_line_type: fp.IMetalLineType = fp.MetalLineTypeParam(
       default=TECH.METAL.M2.W20,
   )

To look up the metal line type when the PCell needs a default, define
``_default_metal_line_type()`` in the same class.

.. code-block:: python

   metal_line_type: fp.IMetalLineType = fp.MetalLineTypeParam(
       default=fp.USE_DEFAULT_FACTORY,
   )

   def _default_metal_line_type(self):
       return get_technology().METAL.M2.W20

MetalLineTypeSpecParam
----------------------

Pass one metal line type for the entire route or a sequence of ``(distance,
type)`` pairs to change types along it. In ``fp.LinkBetween``, zero sets the
initial type, positive distances are measured from the start and negative
distances count back from the end.

.. code-block:: python

   # Define a uniform route or specify where its metal type changes.
   def MetalLineTypeSpecParam(
       type: Optional[Type[IMetalLineType]] = None,           # Allowed value type
       default: Optional[IMetalLineType] = ...,               # Default routing type
       default_factory: Union[str, Callable[[], Any]] = ...,  # Method name or callable
       locked: bool = False,                                  # Block overrides
       repr: Optional[bool] = None,                           # Show in object repr
       title: Optional[str] = None,                           # Display title
       doc: Optional[str] = None,                             # Parameter description
   ) -> Any: ...

**Example**

.. code-block:: python

   metal_line_type: fp.IMetalLineTypeSpec = fp.MetalLineTypeSpecParam(
       default=TECH.METAL.M2.W20,
   )

The same factory pattern works for a routing specification. Here the default
applies M2 to the entire route.

.. code-block:: python

   metal_line_type: fp.IMetalLineTypeSpec = fp.MetalLineTypeSpecParam(
       default=fp.USE_DEFAULT_FACTORY,
   )

   def _default_metal_line_type(self):
       return get_technology().METAL.M2.W20

AnchorParam
-----------

Choose which point of a line coincides with its local origin. With
``fp.Anchor.CENTER`` the line extends equally on both sides of the origin,
while ``START`` and ``END`` place the corresponding endpoint there.

.. code-block:: python

   # Choose which point of a line coincides with its local origin.
   def AnchorParam(
       default: Optional[Anchor] = ...,                       # Default anchor
       default_factory: Union[str, Callable[[], Any]] = ...,  # Method name or callable
       locked: bool = False,                                  # Block overrides
       repr: Optional[bool] = None,                           # Show in object repr
       title: Optional[str] = None,                           # Display title
       doc: Optional[str] = None,                             # Parameter description
   ) -> Any: ...

**Example**

.. code-block:: python

   anchor: fp.Anchor = fp.AnchorParam(default=fp.Anchor.START)

PositionParam
-------------

Pass one ``(x, y)`` coordinate pair in µm to locate a point such as the start
of a curve. The default ``(0, 0)`` places that point at the PCell's local
origin.

.. code-block:: python

   # Locate a single point in the local coordinate system.
   def PositionParam(
       default: Optional[Tuple[float, float]] = ...,          # Default (x, y)
       default_factory: Union[str, Callable[[], Any]] = ...,  # Method name or callable
       locked: bool = False,                                  # Block overrides
       repr: Optional[bool] = None,                           # Show in object repr
       title: Optional[str] = None,                           # Display title
       doc: Optional[str] = None,                             # Parameter description
   ) -> Any: ...

**Example**

.. code-block:: python

   start: fp.Point2D = fp.PositionParam(default=(0, 0))

PointsParam
-----------

Pass an ordered sequence of coordinate pairs, for example the control points
of a Bézier curve. With ``min_count=1``, a single point must still be wrapped
in a sequence such as ``[(12, 10)]``.

.. code-block:: python

   # Supply an ordered sequence of points to define a path or curve.
   def PointsParam(
       min_count: Optional[int] = None,                       # Minimum points
       default: Optional[Sequence[Point2D]] = ...,            # Default point sequence
       default_factory: Union[str, Callable[[], Any]] = ...,  # Method name or callable
       locked: bool = False,                                  # Block overrides
       repr: Optional[bool] = None,                           # Show in object repr
       title: Optional[str] = None,                           # Display title
       doc: Optional[str] = None,                             # Parameter description
   ) -> Any: ...

**Example**

.. code-block:: python

   controls: Sequence[fp.Point2D] = fp.PointsParam(min_count=1, default=[(12, 10)])

PortOptionsParam
----------------

Supply one entry per port in the order the PCell assigns them. In ``("input",
None)``, the first port is named ``input`` and the second is disabled but
still counts toward ``count=2``.

.. code-block:: python

   # Name or disable individual ports by their position in the list.
   def PortOptionsParam(
       count: Optional[int] = None,                           # Exact port count
       default: Optional[IPortOptions] = ...,                 # Default port options
       default_factory: Union[str, Callable[[], Any]] = ...,  # Method name or callable
       locked: bool = False,                                  # Block overrides
       repr: bool = False,                                    # Show in object repr
       title: Optional[str] = None,                           # Display title
       doc: Optional[str] = None,                             # Parameter description
   ) -> Any: ...

**Example**

.. code-block:: python

   names: fp.IPortOptions = fp.PortOptionsParam(count=2, default=("input", None))

TransformParam
--------------

``fp.TransformParam()`` is deprecated. Use the ``transform`` argument
inherited from ``fp.PCell`` to move or rotate an instance, or use
``fp.Affine2D.identity()`` as an explicit default to leave coordinates
unchanged.

.. code-block:: python

   # Move or rotate an instance using the inherited transform field.
   def TransformParam() -> Any: ...  # Deprecated

**Example**

.. code-block:: python

   transform: fp.Affine2D = fp.Affine2D.identity()

StrPathParam
------------

Use this for a path such as a file the PCell or a script will write later. A
string input is resolved to a path object.

.. code-block:: python

   # Accept a path without checking that it already exists.
   def StrPathParam(
       default: Optional[StrPath] = ...,                      # Value if omitted
       default_factory: Union[str, Callable[[], Any]] = ...,  # Method name or callable
       locked: bool = False,                                  # Block overrides
       repr: Optional[bool] = None,                           # Show in object repr
       title: Optional[str] = None,                           # Display title
       doc: Optional[str] = None,                             # Parameter description
   ) -> Any: ...

**Example**

.. code-block:: python

   output: Path = fp.StrPathParam(default="result.gds")

FilePathParam
-------------

Pass a string or path object for an input file such as a GDS layout. A missing
path or a directory raises ValidationError.

.. code-block:: python

   # Require a path to an existing file.
   def FilePathParam(
       default: Optional[StrPath] = ...,                      # Value if omitted
       default_factory: Union[str, Callable[[], Any]] = ...,  # Method name or callable
       locked: bool = False,                                  # Block overrides
       repr: Optional[bool] = None,                           # Show in object repr
       title: Optional[str] = None,                           # Display title
       doc: Optional[str] = None,                             # Parameter description
   ) -> Any: ...

**Example**

.. code-block:: python

   source_file: Path = fp.FilePathParam()

FolderPathParam
---------------

Use this when a caller must select an existing folder. A missing path or a
file raises ValidationError.

.. code-block:: python

   # Require a path to an existing directory.
   def FolderPathParam(
       default: Optional[StrPath] = ...,                      # Value if omitted
       default_factory: Union[str, Callable[[], Any]] = ...,  # Method name or callable
       locked: bool = False,                                  # Block overrides
       repr: Optional[bool] = None,                           # Show in object repr
       title: Optional[str] = None,                           # Display title
       doc: Optional[str] = None,                             # Parameter description
   ) -> Any: ...

**Example**

.. code-block:: python

   output_dir: Path = fp.FolderPathParam(default=Path.cwd())

TextParam
---------

Store a string for use inside the PCell, such as the text above a pad. To draw
it on the layout, pass ``self.caption`` to the ``content`` argument of
``fp.el.Label``.

.. code-block:: python

   # Supply a string for a label or other text used by the PCell.
   def TextParam(
       default: Optional[str] = ...,                          # Default text
       default_factory: Union[str, Callable[[], Any]] = ...,  # Method name or callable
       locked: bool = False,                                  # Block overrides
       repr: Optional[bool] = None,                           # Show in object repr
       title: Optional[str] = None,                           # Display title
       doc: Optional[str] = None,                             # Parameter description
   ) -> Any: ...

**Example**

.. code-block:: python

   caption: str = fp.TextParam(default="A")

NameParam
---------

Set the cell name used in the GDS hierarchy. Passing ``name="pad_b"`` when
creating the cell overrides the default ``pad_a`` without drawing any text on
the layout.

.. code-block:: python

   # Set the cell name that appears in the layout hierarchy.
   def NameParam(
       default: Optional[str] = ...,                          # Default cell name
       default_factory: Union[str, Callable[[], Any]] = ...,  # Method name or callable
       repr: Optional[bool] = None,                           # Show in object repr
       locked: bool = False,                                  # Block overrides
       title: Optional[str] = None,                           # Display title
       doc: Optional[str] = None,                             # Parameter description
   ) -> Any: ...

**Example**

.. code-block:: python

   name: str = fp.NameParam(default="pad_a")

NameListParam
-------------

Pass a sequence of names, for example to select which MMI outputs receive
extensions. Here ``count=2`` checks the number of names, and ``mmi[name]``
looks up each port when the PCell is built.

.. code-block:: python

   # Provide a sequence of names, such as ports to connect.
   def NameListParam(
       min_count: Optional[int] = None,                       # Minimum names
       max_count: Optional[int] = None,                       # Maximum names
       count: Optional[int] = None,                           # Exact name count
       default: Optional[Sequence[str]] = ...,                # Default name sequence
       default_factory: Union[str, Callable[[], Any]] = ...,  # Method name or callable
       locked: bool = False,                                  # Block overrides
       repr: Optional[bool] = None,                           # Show in object repr
       title: Optional[str] = None,                           # Display title
       doc: Optional[str] = None,                             # Parameter description
   ) -> Any: ...

**Example**

.. code-block:: python

   selected: Sequence[str] = fp.NameListParam(count=2, default=("op_1", "op_3"))

CurveParam
----------

Pass a curve object such as ``fp.g.Line`` or ``fp.g.Bezier`` to define a
centerline. Use ``fp.el.Curve`` to give that centerline a stroke width and a
layer.

.. code-block:: python

   # Define a centerline independently of the stroke width and layer.
   def CurveParam(
       default: Optional[str] = ...,                          # Default curve
       default_factory: Union[str, Callable[[], Any]] = ...,  # Method name or callable
       repr: Optional[bool] = None,                           # Show in object repr
       locked: bool = False,                                  # Block overrides
       title: Optional[str] = None,                           # Display title
       doc: Optional[str] = None,                             # Parameter description
   ) -> Any: ...

**Example**

.. code-block:: python

   centerline: fp.ICurve = fp.CurveParam()

ShapeParam
----------

Pass a closed shape such as ``fp.g.Rect`` or ``fp.g.Circle`` to define the
full outline of a pad. Drawing it with ``fp.el.Polygon`` fills the enclosed
area on the selected layer.

.. code-block:: python

   # Supply the closed outline of a filled region.
   def ShapeParam(
       default: Optional[str] = ...,                          # Default shape
       default_factory: Union[str, Callable[[], Any]] = ...,  # Method name or callable
       repr: Optional[bool] = None,                           # Show in object repr
       locked: bool = False,                                  # Block overrides
       title: Optional[str] = None,                           # Display title
       doc: Optional[str] = None,                             # Parameter description
   ) -> Any: ...

**Example**

.. code-block:: python

   outline: fp.IShape = fp.ShapeParam()

DeviceParam
-----------

Pass a device instance to place inside the PCell. Here ``port_count=2``
accepts a two-port straight waveguide and rejects a three-port splitter, while
``pin_count`` can check the number of electrical pins separately.

.. code-block:: python

   # Pass a component for the parent PCell to place or connect.
   def DeviceParam(
       type: Optional[_Type] = ICellRef,                      # Allowed value type
       factory: Optional[Type[ICellRef]] = None,              # Device factory class
       port_count: Optional[int] = None,                      # Optical port count
       pin_count: Optional[int] = None,                       # Electrical pin count
       default: Optional[ICellRef] = ...,                     # Default device
       default_factory: Union[str, Callable[[], Any]] = ...,  # Method name or callable
       locked: bool = False,                                  # Block overrides
       repr: Optional[bool] = None,                           # Show in object repr
       title: Optional[str] = None,                           # Display title
       doc: Optional[str] = None,                             # Parameter description
   ) -> Any: ...

**Example**

.. code-block:: python

   device: fp.IDevice = fp.DeviceParam(port_count=2)

ListParam
---------

Use element_type to constrain each item. The default immutable representation
resolves the list below to a tuple.

.. code-block:: python

   # Accept a list of values in a defined order.
   def ListParam(
       element_type: Optional[Type[Any]] = None,              # Allowed item type
       immutable: Optional[bool] = None,                      # Use an immutable value
       default: Optional[Sequence[Any]] = ...,                # Value if omitted
       default_factory: Union[str, Callable[[], Any]] = ...,  # Method name or callable
       locked: bool = False,                                  # Block overrides
       repr: Optional[bool] = None,                           # Show in object repr
       title: Optional[str] = None,                           # Display title
       doc: Optional[str] = None,                             # Parameter description
   ) -> Any: ...

**Example**

.. code-block:: python

   widths: Sequence[int] = fp.ListParam(element_type=int, default=[2, 4])

SequenceParam
-------------

Use it for ordered inputs such as pad offsets. The caller can supply a list or
tuple, and the default representation is a tuple.

.. code-block:: python

   # Accept an ordered sequence of values.
   def SequenceParam(
       element_type: Optional[Type[Any]] = None,              # Allowed item type
       immutable: Optional[bool] = None,                      # Use an immutable value
       default: Optional[Sequence[Any]] = ...,                # Value if omitted
       default_factory: Union[str, Callable[[], Any]] = ...,  # Method name or callable
       locked: bool = False,                                  # Block overrides
       repr: Optional[bool] = None,                           # Show in object repr
       title: Optional[str] = None,                           # Display title
       doc: Optional[str] = None,                             # Parameter description
   ) -> Any: ...

**Example**

.. code-block:: python

   offsets: Sequence[int] = fp.SequenceParam(element_type=int, default=(0, 12))

PathControlParam
----------------

Pass waypoints or routing constraints to guide a connection between ports. For
example, passing ``[fp.until_x(40)]`` to a route that starts toward positive x
directs it to turn at x = 40 µm.

.. code-block:: python

   # Guide a route between fixed endpoints with routing constraints.
   def PathControlParam(
       default: Optional[IPathControl] = (),                  # No constraints by default
       default_factory: Union[str, Callable[[], Any]] = ...,  # Method name or callable
       locked: bool = False,                                  # Block overrides
       repr: Optional[bool] = None,                           # Show in object repr
       title: Optional[str] = None,                           # Display title
       doc: Optional[str] = None,                             # Parameter description
   ) -> Any: ...

**Example**

.. code-block:: python

   path_control: fp.IPathControl = fp.PathControlParam()

SetParam
--------

Use it for membership checks when order does not matter. By default, the value
resolves to a frozenset.

.. code-block:: python

   # Accept a collection of unique values.
   def SetParam(
       element_type: Optional[Type[Any]] = None,              # Allowed item type
       immutable: Optional[bool] = None,                      # Use an immutable value
       default: Optional[Collection[Any]] = ...,              # Value if omitted
       default_factory: Union[str, Callable[[], Any]] = ...,  # Method name or callable
       locked: bool = False,                                  # Block overrides
       repr: Optional[bool] = None,                           # Show in object repr
       title: Optional[str] = None,                           # Display title
       doc: Optional[str] = None,                             # Parameter description
   ) -> Any: ...

**Example**

.. code-block:: python

   enabled: Collection[str] = fp.SetParam(element_type=str, default={"input"})

MappingParam
------------

Set K and V to constrain keys and values independently. For example, a PCell
can look up a width by its name.

.. code-block:: python

   # Accept key-value pairs with optional type constraints.
   def MappingParam(
       K: Optional[Type[Any]] = None,                         # Allowed key type
       V: Optional[Type[Any]] = None,                         # Allowed value type
       immutable: Optional[bool] = None,                      # Use an immutable value
       default: Optional[Dict[Any, Any]] = ...,               # Value if omitted
       default_factory: Union[str, Callable[[], Any]] = ...,  # Method name or callable
       locked: bool = False,                                  # Block overrides
       repr: Optional[bool] = None,                           # Show in object repr
       title: Optional[str] = None,                           # Display title
       doc: Optional[str] = None,                             # Parameter description
   ) -> Any: ...

**Example**

.. code-block:: python

   widths: Mapping[str, int] = fp.MappingParam(K=str, V=int, default={"core": 2})

DictParam
---------

K and V constrain the dictionary's keys and values. The default resolves to an
immutable mapping.

.. code-block:: python

   # Declare a dictionary of key-value pairs.
   def DictParam(
       K: Optional[Type[Any]] = None,                         # Allowed key type
       V: Optional[Type[Any]] = None,                         # Allowed value type
       immutable: Optional[bool] = None,                      # Use an immutable value
       default: Optional[Dict[Any, Any]] = ...,               # Value if omitted
       default_factory: Union[str, Callable[[], Any]] = ...,  # Method name or callable
       locked: bool = False,                                  # Block overrides
       repr: Optional[bool] = None,                           # Show in object repr
       title: Optional[str] = None,                           # Display title
       doc: Optional[str] = None,                             # Parameter description
   ) -> Any: ...

**Example**

.. code-block:: python

   counts: Mapping[str, int] = fp.DictParam(K=str, V=int, default={"rows": 2})

FloatParam
----------

Use a floating-point value for a dimension or offset that can include a
fractional part. The example accepts vertical offsets from −5 to 5 µm,
including both limits and zero.

.. code-block:: python

   # Specify a signed value that may include a fractional part.
   def FloatParam(
       min: Optional[float] = None,                           # Lower bound (inclusive)
       max: Optional[float] = None,                           # Upper bound (inclusive)
       invalid: Optional[Collection[float]] = None,           # Excluded values
       default: Optional[float] = ...,                        # Value if omitted
       default_factory: Union[str, Callable[[], Any]] = ...,  # Method name or callable
       locked: bool = False,                                  # Block overrides
       repr: Optional[bool] = None,                           # Show in object repr
       title: Optional[str] = None,                           # Display title
       doc: Optional[str] = None,                             # Parameter description
   ) -> Any: ...

**Example**

.. code-block:: python

   offset: float = fp.FloatParam(default=0, min=-5, max=5)

IntParam
--------

Use an integer for a count, index or signed step. Here ``min`` and ``max``
allow −2 through 2, and ``invalid=[0]`` leaves four valid steps of −2, −1, 1
and 2.

.. code-block:: python

   # Specify a whole number, such as an index or a signed step.
   def IntParam(
       min: Optional[int] = None,                             # Lower bound (inclusive)
       max: Optional[int] = None,                             # Upper bound (inclusive)
       invalid: Optional[Collection[int]] = None,             # Excluded values
       default: Optional[int] = ...,                          # Value if omitted
       default_factory: Union[str, Callable[[], Any]] = ...,  # Method name or callable
       locked: bool = False,                                  # Block overrides
       repr: Optional[bool] = None,                           # Show in object repr
       title: Optional[str] = None,                           # Display title
       doc: Optional[str] = None,                             # Parameter description
   ) -> Any: ...

**Example**

.. code-block:: python

   step: int = fp.IntParam(default=1, min=-2, max=2, invalid=[0])

PositiveFloatParam
------------------

Use a strictly positive value for a dimension such as the side length of a
pad. Fractional lengths are allowed, but zero and negative lengths fail
validation.

.. code-block:: python

   # Specify a dimension that must be strictly greater than zero.
   def PositiveFloatParam(
       min: Optional[float] = None,                           # Lower bound (inclusive)
       max: Optional[float] = None,                           # Upper bound (inclusive)
       invalid: Optional[Collection[float]] = None,           # Excluded values
       default: Optional[float] = ...,                        # Value if omitted
       default_factory: Union[str, Callable[[], Any]] = ...,  # Method name or callable
       locked: bool = False,                                  # Block overrides
       repr: Optional[bool] = None,                           # Show in object repr
       title: Optional[str] = None,                           # Display title
       doc: Optional[str] = None,                             # Parameter description
   ) -> Any: ...

**Example**

.. code-block:: python

   size: float = fp.PositiveFloatParam(default=10)

NonNegFloatParam
----------------

Use a nonnegative value for a distance that can be zero. For adjacent pads, a
gap of zero lets the facing edges touch, while a positive gap separates them.

.. code-block:: python

   # Allow zero or a positive value, including fractional values.
   def NonNegFloatParam(
       min: float = 0,                                        # Lower bound (inclusive)
       max: Optional[float] = None,                           # Upper bound (inclusive)
       invalid: Optional[Collection[float]] = None,           # Excluded values
       default: Optional[float] = ...,                        # Value if omitted
       default_factory: Union[str, Callable[[], Any]] = ...,  # Method name or callable
       locked: bool = False,                                  # Block overrides
       repr: Optional[bool] = None,                           # Show in object repr
       title: Optional[str] = None,                           # Display title
       doc: Optional[str] = None,                             # Parameter description
   ) -> Any: ...

**Example**

.. code-block:: python

   gap: float = fp.NonNegFloatParam(default=0)

PositiveIntParam
----------------

Use a whole number greater than zero for a required count. The example creates
four columns by default and requires at least one column.

.. code-block:: python

   # Require a count of at least one.
   def PositiveIntParam(
       min: Optional[int] = None,                             # Lower bound (inclusive)
       max: Optional[int] = None,                             # Upper bound (inclusive)
       invalid: Optional[Collection[int]] = None,             # Excluded values
       default: Optional[int] = ...,                          # Value if omitted
       default_factory: Union[str, Callable[[], Any]] = ...,  # Method name or callable
       locked: bool = False,                                  # Block overrides
       repr: Optional[bool] = None,                           # Show in object repr
       title: Optional[str] = None,                           # Display title
       doc: Optional[str] = None,                             # Parameter description
   ) -> Any: ...

**Example**

.. code-block:: python

   columns: int = fp.PositiveIntParam(default=4)

NonNegIntParam
--------------

Use a whole number starting at zero for an optional count. Here
``extra_rows=0`` keeps the base array unchanged and ``extra_rows=2`` adds two
rows.

.. code-block:: python

   # Allow a count of zero or more.
   def NonNegIntParam(
       min: int = 0,                                          # Lower bound (inclusive)
       max: Optional[int] = None,                             # Upper bound (inclusive)
       invalid: Optional[Collection[int]] = None,             # Excluded values
       default: Optional[int] = ...,                          # Value if omitted
       default_factory: Union[str, Callable[[], Any]] = ...,  # Method name or callable
       locked: bool = False,                                  # Block overrides
       repr: Optional[bool] = None,                           # Show in object repr
       title: Optional[str] = None,                           # Display title
       doc: Optional[str] = None,                             # Parameter description
   ) -> Any: ...

**Example**

.. code-block:: python

   extra_rows: int = fp.NonNegIntParam(default=0)

DegreeParam
-----------

Specify the angle, default and bounds in degrees. The example accepts angles
from 30° to 180° and defaults to a quarter turn of 90°.

.. code-block:: python

   # Express an angle and its limits in degrees.
   def DegreeParam(
       min: Optional[float] = None,                           # Lower bound (inclusive)
       max: Optional[float] = None,                           # Upper bound (inclusive)
       invalid: Optional[Collection[float]] = None,           # Excluded values
       default: Optional[float] = ...,                        # Default in degrees
       default_factory: Union[str, Callable[[], Any]] = ...,  # Method name or callable
       locked: bool = False,                                  # Block overrides
       repr: Optional[bool] = None,                           # Show in object repr
       title: Optional[str] = None,                           # Display title
       doc: Optional[str] = None,                             # Parameter description
   ) -> Any: ...

**Example**

.. code-block:: python

   angle: float = fp.DegreeParam(default=90, min=30, max=180)

RadiansParam
------------

Specify the angle, default and bounds in radians. The example covers the same
range as ``DegreeParam`` above, with ``pi / 2`` representing a quarter turn.

.. code-block:: python

   # Express an angle and its limits in radians.
   def RadiansParam(
       min: Optional[float] = None,                           # Lower bound (inclusive)
       max: Optional[float] = None,                           # Upper bound (inclusive)
       invalid: Optional[Collection[float]] = None,           # Excluded values
       default: Optional[float] = ...,                        # Default in radians
       default_factory: Union[str, Callable[[], Any]] = ...,  # Method name or callable
       locked: bool = False,                                  # Block overrides
       repr: Optional[bool] = None,                           # Show in object repr
       title: Optional[str] = None,                           # Display title
       doc: Optional[str] = None,                             # Parameter description
   ) -> Any: ...

**Example**

.. code-block:: python

   angle: float = fp.RadiansParam(default=pi / 2, min=pi / 6, max=pi)

NDArrayParam
------------

Set shape and dtype to describe the array the PCell expects. This example uses
immutable=False because immutable array conversion can raise TypeError in the
current runtime.

.. code-block:: python

   # Accept a NumPy array with a specified shape and dtype.
   def NDArrayParam(
       shape: Optional[Tuple[int, ...]] = None,               # Expected array dimensions
       dtype: Optional[Any] = None,                           # Array element dtype
       immutable: Optional[bool] = None,                      # Use an immutable value
       default: Optional[float] = ...,                        # Value if omitted
       default_factory: Union[str, Callable[[], Any]] = ...,  # Method name or callable
       locked: bool = False,                                  # Block overrides
       repr: Optional[bool] = None,                           # Show in object repr
       title: Optional[str] = None,                           # Display title
       doc: Optional[str] = None,                             # Parameter description
   ) -> Any: ...

**Example**

.. code-block:: python

   weights: np.ndarray = fp.NDArrayParam(shape=(2, 2), dtype=np.float64, immutable=False)
