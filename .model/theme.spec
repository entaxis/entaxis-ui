spec 0.3

// The default theme of the kit, `night`, in its two modes: a dark canvas with
// panels, ruled by thin lines, a green accent for the primary action and
// small muted labels, the default mode (nightTheme); and a light canvas
// with white panels, its colors chosen for the same roles above the
// contrast floor (nightLightTheme). A Page without a theme takes
// nightTheme in its dark mode, whatever the reader prefers; the light mode
// only where the page asks for it (records/console-design.md D86, D114).
// Every value a page's look takes is one of these tokens (D85): the colors
// of each mode, and the type, spacing, radii, borders, elevation, motion and
// the layout's measures both modes share: the least width of a column of
// panels or cards, and the width of the names of ruled rows and of a
// description list (D112, D113). A code editor's tones and the grounds of
// its marked code are colors of each mode, its least height a spacing both
// share (D132); so are the colors of spec's highlight classes,
// `syntax-<class>` (D135). The line of a figure's past is a color of each
// mode too: the figure's texts stand on it at 4.5:1 (D219).
package ui;

Theme nightTheme {
    name: "night";
    scheme: ColorScheme.Dark;
    tokens: [nightDarkBackground, nightDarkSurface, nightDarkLine, nightDarkInk, nightDarkMuted, nightDarkAccent, nightDarkOnAccent, nightDarkAccentHover, nightDarkControl, nightDarkControlLine, nightDarkControlHover, nightDarkLink, nightDarkFocus, nightDarkCodeSurface, nightDarkCodeInk, nightDarkError, nightDarkErrorSurface, nightDarkOk, nightDarkOkSurface, nightDarkWarn, nightDarkWarnSurface, nightDarkInfo, nightDarkInfoSurface, nightDarkMarkOk, nightDarkMarkInfo, nightDarkMarkWarn, nightDarkMarkError, nightDarkMarkNeutral, nightDarkFigureLine, nightDarkEditorWarning, nightDarkEditorNote, nightDarkEditorErrorGround, nightDarkEditorWarningGround, nightDarkEditorNoteGround, nightDarkSyntaxKeyword, nightDarkSyntaxType, nightDarkSyntaxField, nightDarkSyntaxState, nightDarkSyntaxEvent, nightDarkSyntaxInstance, nightDarkSyntaxCall, nightDarkSyntaxText, nightDarkSyntaxNumber, nightDarkSyntaxComment, nightDarkSyntaxOperator, nightDarkSyntaxPunctuation, nightDarkSyntaxName, nightFontBody, nightFontCode, nightTextBody, nightTextSmall, nightTextControl, nightTextBadge, nightTextFigure, nightTextH1, nightTextH2, nightTextH3, nightTextH4, nightTextH5, nightTextH6, nightLeadingBody, nightLeadingHeading, nightWeightHeading, nightWeightStrong, nightWeightControl, nightWeightBadge, nightWeightFigure, nightTrackingBadge, nightSpace2xs, nightSpaceXs, nightSpaceSm, nightSpaceMd, nightSpaceLg, nightSpaceXl, nightSizeLogo, nightSizeIcon, nightRadiusSm, nightRadiusMd, nightRadiusLg, nightBorder, nightBorderStrong, nightElevationPanel, nightMotionFast, nightMeasureCard, nightMeasureKey, nightMeasurePage, nightMeasureNarrow, nightEditorHeight, nightTouchTarget];
    other: nightLightTheme;
}

Token nightDarkBackground {
    name: "background";
    kind: TokenKind.Color;
    color: nightDarkBackgroundRgb;
}

Color nightDarkBackgroundRgb {
    red: 9;
    green: 15;
    blue: 26;
}

Token nightDarkSurface {
    name: "surface";
    kind: TokenKind.Color;
    color: nightDarkSurfaceRgb;
}

Color nightDarkSurfaceRgb {
    red: 16;
    green: 26;
    blue: 41;
}

Token nightDarkLine {
    name: "line";
    kind: TokenKind.Color;
    color: nightDarkLineRgb;
}

Color nightDarkLineRgb {
    red: 36;
    green: 50;
    blue: 72;
}

Token nightDarkInk {
    name: "ink";
    kind: TokenKind.Color;
    color: nightDarkInkRgb;
}

Color nightDarkInkRgb {
    red: 234;
    green: 241;
    blue: 255;
}

Token nightDarkMuted {
    name: "muted";
    kind: TokenKind.Color;
    color: nightDarkMutedRgb;
}

Color nightDarkMutedRgb {
    red: 161;
    green: 177;
    blue: 200;
}

Token nightDarkAccent {
    name: "accent";
    kind: TokenKind.Color;
    color: nightDarkAccentRgb;
}

Color nightDarkAccentRgb {
    red: 115;
    green: 239;
    blue: 189;
}

Token nightDarkOnAccent {
    name: "on-accent";
    kind: TokenKind.Color;
    color: nightDarkOnAccentRgb;
}

Color nightDarkOnAccentRgb {
    red: 5;
    green: 38;
    blue: 29;
}

Token nightDarkAccentHover {
    name: "accent-hover";
    kind: TokenKind.Color;
    color: nightDarkAccentHoverRgb;
}

Color nightDarkAccentHoverRgb {
    red: 162;
    green: 255;
    blue: 218;
}

Token nightDarkControl {
    name: "control";
    kind: TokenKind.Color;
    color: nightDarkControlRgb;
}

Color nightDarkControlRgb {
    red: 24;
    green: 38;
    blue: 58;
}

Token nightDarkControlLine {
    name: "control-line";
    kind: TokenKind.Color;
    color: nightDarkControlLineRgb;
}

Color nightDarkControlLineRgb {
    red: 86;
    green: 108;
    blue: 140;
}

Token nightDarkControlHover {
    name: "control-hover";
    kind: TokenKind.Color;
    color: nightDarkControlHoverRgb;
}

Color nightDarkControlHoverRgb {
    red: 38;
    green: 58;
    blue: 84;
}

Token nightDarkLink {
    name: "link";
    kind: TokenKind.Color;
    color: nightDarkLinkRgb;
}

Color nightDarkLinkRgb {
    red: 143;
    green: 189;
    blue: 237;
}

Token nightDarkFocus {
    name: "focus";
    kind: TokenKind.Color;
    color: nightDarkFocusRgb;
}

Color nightDarkFocusRgb {
    red: 122;
    green: 233;
    blue: 195;
}

Token nightDarkCodeSurface {
    name: "code-surface";
    kind: TokenKind.Color;
    color: nightDarkCodeSurfaceRgb;
}

Color nightDarkCodeSurfaceRgb {
    red: 10;
    green: 19;
    blue: 34;
}

Token nightDarkCodeInk {
    name: "code-ink";
    kind: TokenKind.Color;
    color: nightDarkCodeInkRgb;
}

Color nightDarkCodeInkRgb {
    red: 212;
    green: 228;
    blue: 242;
}

Token nightDarkError {
    name: "error";
    kind: TokenKind.Color;
    color: nightDarkErrorRgb;
}

Color nightDarkErrorRgb {
    red: 255;
    green: 145;
    blue: 122;
}

Token nightDarkErrorSurface {
    name: "error-surface";
    kind: TokenKind.Color;
    color: nightDarkErrorSurfaceRgb;
}

Color nightDarkErrorSurfaceRgb {
    red: 58;
    green: 30;
    blue: 27;
}

Token nightDarkOk {
    name: "ok";
    kind: TokenKind.Color;
    color: nightDarkOkRgb;
}

Color nightDarkOkRgb {
    red: 115;
    green: 239;
    blue: 189;
}

Token nightDarkOkSurface {
    name: "ok-surface";
    kind: TokenKind.Color;
    color: nightDarkOkSurfaceRgb;
}

Color nightDarkOkSurfaceRgb {
    red: 19;
    green: 53;
    blue: 47;
}

Token nightDarkWarn {
    name: "warn";
    kind: TokenKind.Color;
    color: nightDarkWarnRgb;
}

Color nightDarkWarnRgb {
    red: 255;
    green: 214;
    blue: 124;
}

Token nightDarkWarnSurface {
    name: "warn-surface";
    kind: TokenKind.Color;
    color: nightDarkWarnSurfaceRgb;
}

Color nightDarkWarnSurfaceRgb {
    red: 51;
    green: 40;
    blue: 24;
}

Token nightDarkInfo {
    name: "info";
    kind: TokenKind.Color;
    color: nightDarkInfoRgb;
}

Color nightDarkInfoRgb {
    red: 130;
    green: 196;
    blue: 245;
}

Token nightDarkInfoSurface {
    name: "info-surface";
    kind: TokenKind.Color;
    color: nightDarkInfoSurfaceRgb;
}

Color nightDarkInfoSurfaceRgb {
    red: 21;
    green: 40;
    blue: 62;
}

Token nightDarkMarkOk {
    name: "mark-ok";
    kind: TokenKind.Color;
    color: nightDarkOkRgb;
}

Token nightDarkMarkInfo {
    name: "mark-info";
    kind: TokenKind.Color;
    color: nightDarkInfoRgb;
}

Token nightDarkMarkWarn {
    name: "mark-warn";
    kind: TokenKind.Color;
    color: nightDarkWarnRgb;
}

Token nightDarkMarkError {
    name: "mark-error";
    kind: TokenKind.Color;
    color: nightDarkErrorRgb;
}

Token nightDarkMarkNeutral {
    name: "mark-neutral";
    kind: TokenKind.Color;
    color: nightDarkMutedRgb;
}

Token nightDarkFigureLine {
    name: "figure-line";
    kind: TokenKind.Color;
    color: nightDarkFigureLineRgb;
}

Color nightDarkFigureLineRgb {
    red: 48;
    green: 65;
    blue: 92;
}

Token nightDarkEditorWarning {
    name: "editor-warning";
    kind: TokenKind.Color;
    color: nightDarkEditorWarningRgb;
}

Color nightDarkEditorWarningRgb {
    red: 232;
    green: 192;
    blue: 113;
}

Token nightDarkEditorNote {
    name: "editor-note";
    kind: TokenKind.Color;
    color: nightDarkEditorNoteRgb;
}

Color nightDarkEditorNoteRgb {
    red: 157;
    green: 184;
    blue: 242;
}

Token nightDarkEditorErrorGround {
    name: "editor-error-ground";
    kind: TokenKind.Color;
    color: nightDarkEditorErrorGroundRgb;
}

Color nightDarkEditorErrorGroundRgb {
    red: 59;
    green: 29;
    blue: 34;
}

Token nightDarkEditorWarningGround {
    name: "editor-warning-ground";
    kind: TokenKind.Color;
    color: nightDarkEditorWarningGroundRgb;
}

Color nightDarkEditorWarningGroundRgb {
    red: 54;
    green: 44;
    blue: 23;
}

Token nightDarkEditorNoteGround {
    name: "editor-note-ground";
    kind: TokenKind.Color;
    color: nightDarkEditorNoteGroundRgb;
}

Color nightDarkEditorNoteGroundRgb {
    red: 27;
    green: 43;
    blue: 71;
}

Token nightDarkSyntaxKeyword {
    name: "syntax-keyword";
    kind: TokenKind.Color;
    color: nightDarkSyntaxKeywordRgb;
}

Color nightDarkSyntaxKeywordRgb {
    red: 199;
    green: 146;
    blue: 234;
}

Token nightDarkSyntaxType {
    name: "syntax-type";
    kind: TokenKind.Color;
    color: nightDarkSyntaxTypeRgb;
}

Color nightDarkSyntaxTypeRgb {
    red: 130;
    green: 200;
    blue: 255;
}

Token nightDarkSyntaxField {
    name: "syntax-field";
    kind: TokenKind.Color;
    color: nightDarkSyntaxFieldRgb;
}

Color nightDarkSyntaxFieldRgb {
    red: 156;
    green: 220;
    blue: 254;
}

Token nightDarkSyntaxState {
    name: "syntax-state";
    kind: TokenKind.Color;
    color: nightDarkSyntaxStateRgb;
}

Color nightDarkSyntaxStateRgb {
    red: 255;
    green: 156;
    blue: 172;
}

Token nightDarkSyntaxEvent {
    name: "syntax-event";
    kind: TokenKind.Color;
    color: nightDarkSyntaxEventRgb;
}

Color nightDarkSyntaxEventRgb {
    red: 255;
    green: 203;
    blue: 107;
}

Token nightDarkSyntaxInstance {
    name: "syntax-instance";
    kind: TokenKind.Color;
    color: nightDarkSyntaxInstanceRgb;
}

Color nightDarkSyntaxInstanceRgb {
    red: 127;
    green: 219;
    blue: 202;
}

Token nightDarkSyntaxCall {
    name: "syntax-call";
    kind: TokenKind.Color;
    color: nightDarkSyntaxCallRgb;
}

Color nightDarkSyntaxCallRgb {
    red: 130;
    green: 170;
    blue: 255;
}

Token nightDarkSyntaxText {
    name: "syntax-text";
    kind: TokenKind.Color;
    color: nightDarkSyntaxTextRgb;
}

Color nightDarkSyntaxTextRgb {
    red: 195;
    green: 232;
    blue: 141;
}

Token nightDarkSyntaxNumber {
    name: "syntax-number";
    kind: TokenKind.Color;
    color: nightDarkSyntaxNumberRgb;
}

Color nightDarkSyntaxNumberRgb {
    red: 247;
    green: 140;
    blue: 108;
}

Token nightDarkSyntaxComment {
    name: "syntax-comment";
    kind: TokenKind.Color;
    color: nightDarkSyntaxCommentRgb;
}

Color nightDarkSyntaxCommentRgb {
    red: 138;
    green: 155;
    blue: 180;
}

Token nightDarkSyntaxOperator {
    name: "syntax-operator";
    kind: TokenKind.Color;
    color: nightDarkSyntaxOperatorRgb;
}

Color nightDarkSyntaxOperatorRgb {
    red: 137;
    green: 221;
    blue: 255;
}

Token nightDarkSyntaxPunctuation {
    name: "syntax-punctuation";
    kind: TokenKind.Color;
    color: nightDarkSyntaxPunctuationRgb;
}

Color nightDarkSyntaxPunctuationRgb {
    red: 161;
    green: 177;
    blue: 200;
}

Token nightDarkSyntaxName {
    name: "syntax-name";
    kind: TokenKind.Color;
    color: nightDarkSyntaxNameRgb;
}

Color nightDarkSyntaxNameRgb {
    red: 212;
    green: 228;
    blue: 242;
}

Theme nightLightTheme {
    name: "night";
    scheme: ColorScheme.Light;
    tokens: [nightLightBackground, nightLightSurface, nightLightLine, nightLightInk, nightLightMuted, nightLightAccent, nightLightOnAccent, nightLightAccentHover, nightLightControl, nightLightControlLine, nightLightControlHover, nightLightLink, nightLightFocus, nightLightCodeSurface, nightLightCodeInk, nightLightError, nightLightErrorSurface, nightLightOk, nightLightOkSurface, nightLightWarn, nightLightWarnSurface, nightLightInfo, nightLightInfoSurface, nightLightMarkOk, nightLightMarkInfo, nightLightMarkWarn, nightLightMarkError, nightLightMarkNeutral, nightLightFigureLine, nightLightEditorWarning, nightLightEditorNote, nightLightEditorErrorGround, nightLightEditorWarningGround, nightLightEditorNoteGround, nightLightSyntaxKeyword, nightLightSyntaxType, nightLightSyntaxField, nightLightSyntaxState, nightLightSyntaxEvent, nightLightSyntaxInstance, nightLightSyntaxCall, nightLightSyntaxText, nightLightSyntaxNumber, nightLightSyntaxComment, nightLightSyntaxOperator, nightLightSyntaxPunctuation, nightLightSyntaxName, nightFontBody, nightFontCode, nightTextBody, nightTextSmall, nightTextControl, nightTextBadge, nightTextFigure, nightTextH1, nightTextH2, nightTextH3, nightTextH4, nightTextH5, nightTextH6, nightLeadingBody, nightLeadingHeading, nightWeightHeading, nightWeightStrong, nightWeightControl, nightWeightBadge, nightWeightFigure, nightTrackingBadge, nightSpace2xs, nightSpaceXs, nightSpaceSm, nightSpaceMd, nightSpaceLg, nightSpaceXl, nightSizeLogo, nightSizeIcon, nightRadiusSm, nightRadiusMd, nightRadiusLg, nightBorder, nightBorderStrong, nightElevationPanel, nightMotionFast, nightMeasureCard, nightMeasureKey, nightMeasurePage, nightMeasureNarrow, nightEditorHeight, nightTouchTarget];
    other: nightTheme;
}

Token nightLightBackground {
    name: "background";
    kind: TokenKind.Color;
    color: nightLightBackgroundRgb;
}

Color nightLightBackgroundRgb {
    red: 243;
    green: 246;
    blue: 250;
}

Token nightLightSurface {
    name: "surface";
    kind: TokenKind.Color;
    color: nightLightSurfaceRgb;
}

Color nightLightSurfaceRgb {
    red: 255;
    green: 255;
    blue: 255;
}

Token nightLightLine {
    name: "line";
    kind: TokenKind.Color;
    color: nightLightLineRgb;
}

Color nightLightLineRgb {
    red: 213;
    green: 221;
    blue: 232;
}

Token nightLightInk {
    name: "ink";
    kind: TokenKind.Color;
    color: nightLightInkRgb;
}

Color nightLightInkRgb {
    red: 14;
    green: 23;
    blue: 38;
}

Token nightLightMuted {
    name: "muted";
    kind: TokenKind.Color;
    color: nightLightMutedRgb;
}

Color nightLightMutedRgb {
    red: 75;
    green: 91;
    blue: 112;
}

Token nightLightAccent {
    name: "accent";
    kind: TokenKind.Color;
    color: nightLightAccentRgb;
}

Color nightLightAccentRgb {
    red: 10;
    green: 122;
    blue: 85;
}

Token nightLightOnAccent {
    name: "on-accent";
    kind: TokenKind.Color;
    color: nightLightOnAccentRgb;
}

Color nightLightOnAccentRgb {
    red: 255;
    green: 255;
    blue: 255;
}

Token nightLightAccentHover {
    name: "accent-hover";
    kind: TokenKind.Color;
    color: nightLightAccentHoverRgb;
}

Color nightLightAccentHoverRgb {
    red: 8;
    green: 100;
    blue: 70;
}

Token nightLightControl {
    name: "control";
    kind: TokenKind.Color;
    color: nightLightControlRgb;
}

Color nightLightControlRgb {
    red: 237;
    green: 241;
    blue: 246;
}

Token nightLightControlLine {
    name: "control-line";
    kind: TokenKind.Color;
    color: nightLightControlLineRgb;
}

Color nightLightControlLineRgb {
    red: 122;
    green: 138;
    blue: 159;
}

Token nightLightControlHover {
    name: "control-hover";
    kind: TokenKind.Color;
    color: nightLightControlHoverRgb;
}

Color nightLightControlHoverRgb {
    red: 223;
    green: 230;
    blue: 238;
}

Token nightLightLink {
    name: "link";
    kind: TokenKind.Color;
    color: nightLightLinkRgb;
}

Color nightLightLinkRgb {
    red: 31;
    green: 95;
    blue: 166;
}

Token nightLightFocus {
    name: "focus";
    kind: TokenKind.Color;
    color: nightLightFocusRgb;
}

Color nightLightFocusRgb {
    red: 10;
    green: 122;
    blue: 85;
}

Token nightLightCodeSurface {
    name: "code-surface";
    kind: TokenKind.Color;
    color: nightLightCodeSurfaceRgb;
}

Color nightLightCodeSurfaceRgb {
    red: 238;
    green: 242;
    blue: 247;
}

Token nightLightCodeInk {
    name: "code-ink";
    kind: TokenKind.Color;
    color: nightLightCodeInkRgb;
}

Color nightLightCodeInkRgb {
    red: 27;
    green: 42;
    blue: 61;
}

Token nightLightError {
    name: "error";
    kind: TokenKind.Color;
    color: nightLightErrorRgb;
}

Color nightLightErrorRgb {
    red: 168;
    green: 50;
    blue: 31;
}

Token nightLightErrorSurface {
    name: "error-surface";
    kind: TokenKind.Color;
    color: nightLightErrorSurfaceRgb;
}

Color nightLightErrorSurfaceRgb {
    red: 253;
    green: 228;
    blue: 222;
}

Token nightLightOk {
    name: "ok";
    kind: TokenKind.Color;
    color: nightLightOkRgb;
}

Color nightLightOkRgb {
    red: 10;
    green: 107;
    blue: 75;
}

Token nightLightOkSurface {
    name: "ok-surface";
    kind: TokenKind.Color;
    color: nightLightOkSurfaceRgb;
}

Color nightLightOkSurfaceRgb {
    red: 221;
    green: 245;
    blue: 234;
}

Token nightLightWarn {
    name: "warn";
    kind: TokenKind.Color;
    color: nightLightWarnRgb;
}

Color nightLightWarnRgb {
    red: 122;
    green: 82;
    blue: 0;
}

Token nightLightWarnSurface {
    name: "warn-surface";
    kind: TokenKind.Color;
    color: nightLightWarnSurfaceRgb;
}

Color nightLightWarnSurfaceRgb {
    red: 255;
    green: 241;
    blue: 204;
}

Token nightLightInfo {
    name: "info";
    kind: TokenKind.Color;
    color: nightLightInfoRgb;
}

Color nightLightInfoRgb {
    red: 18;
    green: 86;
    blue: 150;
}

Token nightLightInfoSurface {
    name: "info-surface";
    kind: TokenKind.Color;
    color: nightLightInfoSurfaceRgb;
}

Color nightLightInfoSurfaceRgb {
    red: 222;
    green: 238;
    blue: 252;
}

Token nightLightMarkOk {
    name: "mark-ok";
    kind: TokenKind.Color;
    color: nightLightOkRgb;
}

Token nightLightMarkInfo {
    name: "mark-info";
    kind: TokenKind.Color;
    color: nightLightInfoRgb;
}

Token nightLightMarkWarn {
    name: "mark-warn";
    kind: TokenKind.Color;
    color: nightLightWarnRgb;
}

Token nightLightMarkError {
    name: "mark-error";
    kind: TokenKind.Color;
    color: nightLightErrorRgb;
}

Token nightLightMarkNeutral {
    name: "mark-neutral";
    kind: TokenKind.Color;
    color: nightLightMutedRgb;
}

Token nightLightFigureLine {
    name: "figure-line";
    kind: TokenKind.Color;
    color: nightLightFigureLineRgb;
}

Color nightLightFigureLineRgb {
    red: 207;
    green: 216;
    blue: 228;
}

Token nightLightEditorWarning {
    name: "editor-warning";
    kind: TokenKind.Color;
    color: nightLightEditorWarningRgb;
}

Color nightLightEditorWarningRgb {
    red: 138;
    green: 90;
    blue: 0;
}

Token nightLightEditorNote {
    name: "editor-note";
    kind: TokenKind.Color;
    color: nightLightEditorNoteRgb;
}

Color nightLightEditorNoteRgb {
    red: 53;
    green: 87;
    blue: 173;
}

Token nightLightEditorErrorGround {
    name: "editor-error-ground";
    kind: TokenKind.Color;
    color: nightLightEditorErrorGroundRgb;
}

Color nightLightEditorErrorGroundRgb {
    red: 251;
    green: 226;
    blue: 220;
}

Token nightLightEditorWarningGround {
    name: "editor-warning-ground";
    kind: TokenKind.Color;
    color: nightLightEditorWarningGroundRgb;
}

Color nightLightEditorWarningGroundRgb {
    red: 247;
    green: 235;
    blue: 207;
}

Token nightLightEditorNoteGround {
    name: "editor-note-ground";
    kind: TokenKind.Color;
    color: nightLightEditorNoteGroundRgb;
}

Color nightLightEditorNoteGroundRgb {
    red: 223;
    green: 232;
    blue: 248;
}

Token nightLightSyntaxKeyword {
    name: "syntax-keyword";
    kind: TokenKind.Color;
    color: nightLightSyntaxKeywordRgb;
}

Color nightLightSyntaxKeywordRgb {
    red: 123;
    green: 48;
    blue: 181;
}

Token nightLightSyntaxType {
    name: "syntax-type";
    kind: TokenKind.Color;
    color: nightLightSyntaxTypeRgb;
}

Color nightLightSyntaxTypeRgb {
    red: 11;
    green: 90;
    blue: 156;
}

Token nightLightSyntaxField {
    name: "syntax-field";
    kind: TokenKind.Color;
    color: nightLightSyntaxFieldRgb;
}

Color nightLightSyntaxFieldRgb {
    red: 29;
    green: 92;
    blue: 134;
}

Token nightLightSyntaxState {
    name: "syntax-state";
    kind: TokenKind.Color;
    color: nightLightSyntaxStateRgb;
}

Color nightLightSyntaxStateRgb {
    red: 160;
    green: 48;
    blue: 63;
}

Token nightLightSyntaxEvent {
    name: "syntax-event";
    kind: TokenKind.Color;
    color: nightLightSyntaxEventRgb;
}

Color nightLightSyntaxEventRgb {
    red: 122;
    green: 86;
    blue: 0;
}

Token nightLightSyntaxInstance {
    name: "syntax-instance";
    kind: TokenKind.Color;
    color: nightLightSyntaxInstanceRgb;
}

Color nightLightSyntaxInstanceRgb {
    red: 15;
    green: 107;
    blue: 90;
}

Token nightLightSyntaxCall {
    name: "syntax-call";
    kind: TokenKind.Color;
    color: nightLightSyntaxCallRgb;
}

Color nightLightSyntaxCallRgb {
    red: 47;
    green: 79;
    blue: 181;
}

Token nightLightSyntaxText {
    name: "syntax-text";
    kind: TokenKind.Color;
    color: nightLightSyntaxTextRgb;
}

Color nightLightSyntaxTextRgb {
    red: 61;
    green: 107;
    blue: 18;
}

Token nightLightSyntaxNumber {
    name: "syntax-number";
    kind: TokenKind.Color;
    color: nightLightSyntaxNumberRgb;
}

Color nightLightSyntaxNumberRgb {
    red: 162;
    green: 68;
    blue: 28;
}

Token nightLightSyntaxComment {
    name: "syntax-comment";
    kind: TokenKind.Color;
    color: nightLightSyntaxCommentRgb;
}

Color nightLightSyntaxCommentRgb {
    red: 86;
    green: 101;
    blue: 120;
}

Token nightLightSyntaxOperator {
    name: "syntax-operator";
    kind: TokenKind.Color;
    color: nightLightSyntaxOperatorRgb;
}

Color nightLightSyntaxOperatorRgb {
    red: 10;
    green: 102;
    blue: 128;
}

Token nightLightSyntaxPunctuation {
    name: "syntax-punctuation";
    kind: TokenKind.Color;
    color: nightLightSyntaxPunctuationRgb;
}

Color nightLightSyntaxPunctuationRgb {
    red: 75;
    green: 91;
    blue: 112;
}

Token nightLightSyntaxName {
    name: "syntax-name";
    kind: TokenKind.Color;
    color: nightLightSyntaxNameRgb;
}

Color nightLightSyntaxNameRgb {
    red: 27;
    green: 42;
    blue: 61;
}

Token nightFontBody {
    name: "font-body";
    kind: TokenKind.Typography;
    face: "system-ui, sans-serif";
}

Token nightFontCode {
    name: "font-code";
    kind: TokenKind.Typography;
    face: "ui-monospace, monospace";
}

Token nightTextBody {
    name: "text-body";
    kind: TokenKind.Typography;
    units: 14;
}

Token nightTextSmall {
    name: "text-small";
    kind: TokenKind.Typography;
    units: 12;
}

Token nightTextControl {
    name: "text-control";
    kind: TokenKind.Typography;
    units: 13;
}

Token nightTextBadge {
    name: "text-badge";
    kind: TokenKind.Typography;
    units: 10;
}

Token nightTextFigure {
    name: "text-figure";
    kind: TokenKind.Typography;
    units: 28;
}

Token nightTextH1 {
    name: "text-h1";
    kind: TokenKind.Typography;
    units: 20;
}

Token nightTextH2 {
    name: "text-h2";
    kind: TokenKind.Typography;
    units: 16;
}

Token nightTextH3 {
    name: "text-h3";
    kind: TokenKind.Typography;
    units: 14;
}

Token nightTextH4 {
    name: "text-h4";
    kind: TokenKind.Typography;
    units: 13;
}

Token nightTextH5 {
    name: "text-h5";
    kind: TokenKind.Typography;
    units: 12;
}

Token nightTextH6 {
    name: "text-h6";
    kind: TokenKind.Typography;
    units: 12;
}

Token nightLeadingBody {
    name: "leading-body";
    kind: TokenKind.Typography;
    leading: 1.45;
}

Token nightLeadingHeading {
    name: "leading-heading";
    kind: TokenKind.Typography;
    leading: 1.25;
}

Token nightWeightHeading {
    name: "weight-heading";
    kind: TokenKind.Typography;
    weight: 700;
}

Token nightWeightStrong {
    name: "weight-strong";
    kind: TokenKind.Typography;
    weight: 700;
}

Token nightWeightControl {
    name: "weight-control";
    kind: TokenKind.Typography;
    weight: 520;
}

Token nightWeightBadge {
    name: "weight-badge";
    kind: TokenKind.Typography;
    weight: 650;
}

Token nightWeightFigure {
    name: "weight-figure";
    kind: TokenKind.Typography;
    weight: 560;
}

Token nightTrackingBadge {
    name: "tracking-badge";
    kind: TokenKind.Typography;
    tracking: 1.1;
}

Token nightSpace2xs {
    name: "space-2xs";
    kind: TokenKind.Spacing;
    units: 2;
}

Token nightSpaceXs {
    name: "space-xs";
    kind: TokenKind.Spacing;
    units: 4;
}

Token nightSpaceSm {
    name: "space-sm";
    kind: TokenKind.Spacing;
    units: 6;
}

Token nightSpaceMd {
    name: "space-md";
    kind: TokenKind.Spacing;
    units: 10;
}

Token nightSpaceLg {
    name: "space-lg";
    kind: TokenKind.Spacing;
    units: 16;
}

Token nightSpaceXl {
    name: "space-xl";
    kind: TokenKind.Spacing;
    units: 24;
}

Token nightSizeLogo {
    name: "size-logo";
    kind: TokenKind.Spacing;
    units: 24;
}

Token nightSizeIcon {
    name: "size-icon";
    kind: TokenKind.Spacing;
    units: 18;
}

Token nightRadiusSm {
    name: "radius-sm";
    kind: TokenKind.Radius;
    units: 4;
}

Token nightRadiusMd {
    name: "radius-md";
    kind: TokenKind.Radius;
    units: 7;
}

Token nightRadiusLg {
    name: "radius-lg";
    kind: TokenKind.Radius;
    units: 12;
}

Token nightBorder {
    name: "border";
    kind: TokenKind.Border;
    units: 1;
}

Token nightBorderStrong {
    name: "border-strong";
    kind: TokenKind.Border;
    units: 2;
}

Token nightElevationPanel {
    name: "elevation-panel";
    kind: TokenKind.Elevation;
    units: 0;
}

Token nightMotionFast {
    name: "motion-fast";
    kind: TokenKind.Motion;
    duration: 0.12;
}

Token nightMeasureCard {
    name: "measure-card";
    kind: TokenKind.Measure;
    units: 360;
}

Token nightMeasureKey {
    name: "measure-key";
    kind: TokenKind.Measure;
    units: 128;
}

Token nightMeasurePage {
    name: "measure-page";
    kind: TokenKind.Measure;
    units: 1184;
}

Token nightMeasureNarrow {
    name: "measure-narrow";
    kind: TokenKind.Measure;
    units: 720;
}

Token nightEditorHeight {
    name: "editor-height";
    kind: TokenKind.Spacing;
    units: 240;
}

// A tap on a coarse pointer covers at least this much on each axis (D174).
Token nightTouchTarget {
    name: "touch-target";
    kind: TokenKind.Spacing;
    units: 44;
}
