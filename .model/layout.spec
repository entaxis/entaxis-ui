spec 0.1

# Layout requests (entaxis-ui.md §6): what an element asks of its parent.
# Only the declared requests are here. Where layout is computed is open, and
# nothing in this unit computes it.

package ui

# How an extent is requested on one axis (§6 Sizing).
type SizeKind = Hug | Fixed | Fill | Fraction

# A size request in logical units: Fixed reserves `units`, Fill shares the
# remaining space by `weight`, Fraction reserves `fraction` of the parent's
# definite inner extent, Hug takes the preferred content extent. `min` and
# `max` clamp the request; `max` absent is unbounded.
type Size {
    kind : SizeKind = Hug
    units : Decimal = 0.0
    weight : Decimal = 1.0
    fraction : Decimal = 0.0
    min : Decimal = 0.0
    max : Option<Decimal>

    # Nonpositive weights and fractions outside [0, 1] are errors; a fixed
    # size cannot contradict explicit limits (§6). Decimals are never
    # negative.
    check kind == Fill implies weight > 0.0
    check fraction <= 1.0
    check min <= max
    check kind == Fixed implies min <= units
    check kind == Fixed implies units <= max
}

# A length: a spacing token of the theme, or `units` when no token is
# assigned.
type Length {
    units : Decimal = 0.0
    token : Option<Token>

    # Open: token.kind == Spacing. Needs paths through `Option` in checks.
    check spacingToken(token)
}

# Alignment of a child in its slot on the cross axis; a cross-axis Fill
# stretches instead (§6).
type Align = Start | Center | End

# Distribution of unused space on the main axis.
type Distribute = Start | Center | End | SpaceBetween

# The overflow policy: keep content visible and emit a finding, or an
# explicit scroll, clip or text ellipsis (§6 Overflow and adaptation).
type Overflow = Visible | Scroll | Clip | Ellipsis

# An axis of a box: inline (horizontal in the initial profile) or block.
type Axis = Inline | Block

# The inline direction; source order stays the reading order (§6).
type Direction = LeftToRight | RightToLeft

# The layout request of an element. Absent sizes are Hug; an absent gap,
# padding or border is zero; declared sizes include padding and border (§6
# defaults). `scroll` is the scrollable axis of a Scroll viewport,
# `direction` the inline direction a container declares for its content,
# `responsive` the variants that select a frame by an offered width.
type Layout {
    width : Option<Size>
    height : Option<Size>
    gap : Option<Length>
    padding : Option<Length>
    border : Option<Length>
    align : Align = Start
    distribute : Distribute = Start
    overflow : Overflow = Visible
    scroll : Option<Axis>
    direction : Option<Direction>
    responsive : Option<Variants>
}

# One track of a frame: an equal share, a fixed extent, or a withheld child
# (0, >0 and -1 in the tracks of 0.6.x).
type TrackKind = Share | Fixed | Withheld

type Track {
    kind : TrackKind = Share
    units : Natural = 0

    check kind == Fixed implies units > 0
    check kind != Fixed implies units == 0
}

# One breakpoint (0.6.x PageVariant): `max` is the inclusive upper bound of
# the offered width, 0 for the default; a Grid repeats the tracks; a Row
# with one track wraps its children; `limit` bounds the frame (0 unbounded)
# and `inset` pads each edge inside it; a bounded frame is centered unless
# `leading` aligns it with the reading edge.
type Frame {
    max : Natural = 0
    tracks : List<Track>
    gap : Natural = 0
    limit : Natural = 0
    inset : Natural = 0
    leading : Bool = false

    check nonempty(tracks)
    check limit == 0 or limit > 2 * inset
    # Open: some track is not withheld, unless the only track is (a lone
    # withheld track hides the region). Needs quantifiers over list items.
    check showsTrack(tracks)
}

# Responsive variants (0.6.x PageLayout): the first frame whose bound holds
# for the offered inline extent wins, and the final frame is the
# unconditional default. The extent is the one offered to the named
# `ancestor`, else the viewport's, before the selected branch is measured
# (§6 Overflow and adaptation).
type Variants {
    name : Text
    ancestor : Option<Text>
    frames : List<Frame>

    check name != ""
    check nonempty(frames)
    check unique(frames)
    # Open: the name is a safe selector name ^[a-z][a-z0-9-]*$. Needs a
    # built-in that matches a text pattern.
    check selectorName(name)
    # Open: bounds strictly increase and only the last frame has bound 0.
    # Needs indexed access to list items and quantifiers.
    check increasingBounds(frames)
}
