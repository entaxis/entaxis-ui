spec 0.3

// Layout requests (entaxis-ui.md §6): what an element asks of its parent.
// Only the declared requests are here. Where layout is computed is open, and
// nothing in this unit computes it.
package ui;

// How an extent is requested on one axis (§6 Sizing).
#[seq(89)]
enum SizeKind { Hug, Fixed, Fill, Fraction }

// A size request in logical units: Fixed reserves `units`, Fill shares the
// remaining space by `weight`, Fraction reserves `fraction` of the parent's
// definite inner extent, Hug takes the preferred content extent. `min` and
// `max` clamp the request; `max` absent is unbounded.
// Nonpositive weights and fractions outside [0, 1] are errors; a fixed
// size cannot contradict explicit limits (§6). Decimals are never
// negative.
#[seq(90)]
#[rules([
!(self.kind == SizeKind.Fill) || self.weight > 0.0,
self.fraction <= 1.0,
self.min <= self.max,
!(self.kind == SizeKind.Fixed) || self.min <= self.units,
!(self.kind == SizeKind.Fixed) || self.units <= self.max
])]
struct Size {
    #[default(SizeKind.Hug)]
    kind: SizeKind;
    #[default(0.0)]
    units: decimal;
    #[default(1.0)]
    weight: decimal;
    #[default(0.0)]
    fraction: decimal;
    #[default(0.0)]
    min: decimal;
    max: decimal?;
}

// A length: a spacing token of the theme, or `units` when no token is
// assigned.
// Open: token.kind == Spacing. Needs paths through `Option` in checks.
#[undeclared]
fn spacingToken(token: Token?) -> Bool;

#[seq(91)]
#[rules([
spacingToken(self.token)
])]
struct Length {
    #[default(0.0)]
    units: decimal;
    token: Token?;
}

// Alignment of a child in its slot on the cross axis; a cross-axis Fill
// stretches instead (§6).
#[seq(92)]
enum Align { Start, Center, End }

// Distribution of unused space on the main axis.
#[seq(93)]
enum Distribute { Start, Center, End, SpaceBetween }

// The overflow policy: keep content visible and emit a finding, or an
// explicit scroll, clip or text ellipsis (§6 Overflow and adaptation).
#[seq(94)]
enum Overflow { Visible, Scroll, Clip, Ellipsis }

// An axis of a box: inline (horizontal in the initial profile) or block.
#[seq(95)]
enum Axis { Inline, Block }

// The inline direction; source order stays the reading order (§6).
#[seq(96)]
enum Direction { LeftToRight, RightToLeft }

// The layout request of an element. Absent sizes are Hug; an absent gap,
// padding or border is zero; declared sizes include padding and border (§6
// defaults). `scroll` is the scrollable axis of a Scroll viewport,
// `direction` the inline direction a container declares for its content,
// `responsive` the variants that select a frame by an offered width.
#[seq(97)]
struct Layout {
    width: Size?;
    height: Size?;
    gap: Length?;
    padding: Length?;
    border: Length?;
    #[default(Align.Start)]
    align: Align;
    #[default(Distribute.Start)]
    distribute: Distribute;
    #[default(Overflow.Visible)]
    overflow: Overflow;
    scroll: Axis?;
    direction: Direction?;
    responsive: Variants?;
}

// One track of a frame: an equal share, a fixed extent, or a withheld child
// (0, >0 and -1 in the tracks of 0.6.x).
#[seq(98)]
enum TrackKind { Share, Fixed, Withheld }

#[seq(99)]
#[rules([
!(self.kind == TrackKind.Fixed) || self.units > spec01::natural(0),
!(self.kind != TrackKind.Fixed) || self.units == spec01::natural(0)
])]
struct Track {
    #[default(TrackKind.Share)]
    kind: TrackKind;
    #[default(0)]
    units: Natural;
}

// One breakpoint (0.6.x PageVariant): `max` is the inclusive upper bound of
// the offered width, 0 for the default; a Grid repeats the tracks; a Row
// with one track wraps its children; `limit` bounds the frame (0 unbounded)
// and `inset` pads each edge inside it; a bounded frame is centered unless
// `leading` aligns it with the reading edge.
// Some track is not withheld, unless the only track is (a lone withheld
// track hides the region).
#[seq(100)]
#[rules([
spec01::nonempty(self.tracks),
self.limit == spec01::natural(0) || self.limit > spec01::natural(2) * self.inset,
spec01::count(self.tracks) == spec01::natural(1) || any(self.tracks, |t| t.kind != TrackKind.Withheld)
])]
struct Frame {
    #[default(0)]
    max: Natural;
    tracks: List<Track>;
    #[default(0)]
    gap: Natural;
    #[default(0)]
    limit: Natural;
    #[default(0)]
    inset: Natural;
    #[default(false)]
    leading: Bool;
}

// Responsive variants (0.6.x PageLayout): the first frame whose bound holds
// for the offered inline extent wins, and the final frame is the
// unconditional default. The extent is the one offered to the named
// `ancestor`, else the viewport's, before the selected branch is measured
// (§6 Overflow and adaptation).
// The name is a safe selector name.
// Open: bounds strictly increase and only the last frame has bound 0.
// Needs indexed access to list items (each frame's neighbour).
#[undeclared]
fn increasingBounds(frames: List<Frame>) -> Bool;

#[seq(101)]
#[rules([
self.name != "",
spec01::nonempty(self.frames),
spec01::unique(self.frames),
spec01::matches(self.name, "[a-z][a-z0-9-]*"),
increasingBounds(self.frames)
])]
struct Variants {
    name: String;
    ancestor: String?;
    frames: List<Frame>;
}
