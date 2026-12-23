spec 0.1

# The default theme of the kit, `night`, in its two modes: a dark canvas with
# panels, ruled by thin lines, a green accent for the primary action and
# small muted labels, the default mode (nightTheme); and a light canvas
# with white panels, its colors chosen for the same roles above the
# contrast floor (nightLightTheme). A Page without a theme takes
# nightTheme in its dark mode, whatever the reader prefers; the light mode
# only where the page asks for it (records/console-design.md D86, D114).
# Every value a page's look takes is one of these tokens (D85): the colors
# of each mode, and the type, spacing, radii, borders, elevation, motion and
# the layout's measures both modes share: the least width of a column of
# panels or cards, and the width of the names of ruled rows and of a
# description list (D112, D113). A code editor's tones and the grounds of
# its marked code are colors of each mode, its least height a spacing both
# share (D132); so are the colors of spec's highlight classes,
# `syntax-<class>` (D135). The line of a figure's past is a color of each
# mode too: the figure's texts stand on it at 4.5:1 (D219).

package ui

nightTheme : Theme {
    name = "night"
    scheme = Dark
    tokens = [nightDarkBackground, nightDarkSurface, nightDarkLine, nightDarkInk, nightDarkMuted, nightDarkAccent, nightDarkOnAccent, nightDarkAccentHover, nightDarkControl, nightDarkControlLine, nightDarkControlHover, nightDarkLink, nightDarkFocus, nightDarkCodeSurface, nightDarkCodeInk, nightDarkError, nightDarkErrorSurface, nightDarkOk, nightDarkOkSurface, nightDarkWarn, nightDarkWarnSurface, nightDarkInfo, nightDarkInfoSurface, nightDarkMarkOk, nightDarkMarkInfo, nightDarkMarkWarn, nightDarkMarkError, nightDarkMarkNeutral, nightDarkFigureLine, nightDarkEditorWarning, nightDarkEditorNote, nightDarkEditorErrorGround, nightDarkEditorWarningGround, nightDarkEditorNoteGround, nightDarkSyntaxKeyword, nightDarkSyntaxType, nightDarkSyntaxField, nightDarkSyntaxState, nightDarkSyntaxEvent, nightDarkSyntaxInstance, nightDarkSyntaxCall, nightDarkSyntaxText, nightDarkSyntaxNumber, nightDarkSyntaxComment, nightDarkSyntaxOperator, nightDarkSyntaxPunctuation, nightDarkSyntaxName, nightFontBody, nightFontCode, nightTextBody, nightTextSmall, nightTextControl, nightTextBadge, nightTextFigure, nightTextH1, nightTextH2, nightTextH3, nightTextH4, nightTextH5, nightTextH6, nightLeadingBody, nightLeadingHeading, nightWeightHeading, nightWeightStrong, nightWeightControl, nightWeightBadge, nightWeightFigure, nightTrackingBadge, nightSpace2xs, nightSpaceXs, nightSpaceSm, nightSpaceMd, nightSpaceLg, nightSpaceXl, nightSizeLogo, nightSizeIcon, nightRadiusSm, nightRadiusMd, nightRadiusLg, nightBorder, nightBorderStrong, nightElevationPanel, nightMotionFast, nightMeasureCard, nightMeasureKey, nightMeasurePage, nightMeasureNarrow, nightEditorHeight, nightTouchTarget]
    other = nightLightTheme
}

nightDarkBackground : Token {
    name = "background"
    kind = Color
    color = nightDarkBackgroundRgb
}

nightDarkBackgroundRgb : Color {
    red = 9
    green = 15
    blue = 26
}

nightDarkSurface : Token {
    name = "surface"
    kind = Color
    color = nightDarkSurfaceRgb
}

nightDarkSurfaceRgb : Color {
    red = 16
    green = 26
    blue = 41
}

nightDarkLine : Token {
    name = "line"
    kind = Color
    color = nightDarkLineRgb
}

nightDarkLineRgb : Color {
    red = 36
    green = 50
    blue = 72
}

nightDarkInk : Token {
    name = "ink"
    kind = Color
    color = nightDarkInkRgb
}

nightDarkInkRgb : Color {
    red = 234
    green = 241
    blue = 255
}

nightDarkMuted : Token {
    name = "muted"
    kind = Color
    color = nightDarkMutedRgb
}

nightDarkMutedRgb : Color {
    red = 161
    green = 177
    blue = 200
}

nightDarkAccent : Token {
    name = "accent"
    kind = Color
    color = nightDarkAccentRgb
}

nightDarkAccentRgb : Color {
    red = 115
    green = 239
    blue = 189
}

nightDarkOnAccent : Token {
    name = "on-accent"
    kind = Color
    color = nightDarkOnAccentRgb
}

nightDarkOnAccentRgb : Color {
    red = 5
    green = 38
    blue = 29
}

nightDarkAccentHover : Token {
    name = "accent-hover"
    kind = Color
    color = nightDarkAccentHoverRgb
}

nightDarkAccentHoverRgb : Color {
    red = 162
    green = 255
    blue = 218
}

nightDarkControl : Token {
    name = "control"
    kind = Color
    color = nightDarkControlRgb
}

nightDarkControlRgb : Color {
    red = 24
    green = 38
    blue = 58
}

nightDarkControlLine : Token {
    name = "control-line"
    kind = Color
    color = nightDarkControlLineRgb
}

nightDarkControlLineRgb : Color {
    red = 86
    green = 108
    blue = 140
}

nightDarkControlHover : Token {
    name = "control-hover"
    kind = Color
    color = nightDarkControlHoverRgb
}

nightDarkControlHoverRgb : Color {
    red = 38
    green = 58
    blue = 84
}

nightDarkLink : Token {
    name = "link"
    kind = Color
    color = nightDarkLinkRgb
}

nightDarkLinkRgb : Color {
    red = 143
    green = 189
    blue = 237
}

nightDarkFocus : Token {
    name = "focus"
    kind = Color
    color = nightDarkFocusRgb
}

nightDarkFocusRgb : Color {
    red = 122
    green = 233
    blue = 195
}

nightDarkCodeSurface : Token {
    name = "code-surface"
    kind = Color
    color = nightDarkCodeSurfaceRgb
}

nightDarkCodeSurfaceRgb : Color {
    red = 10
    green = 19
    blue = 34
}

nightDarkCodeInk : Token {
    name = "code-ink"
    kind = Color
    color = nightDarkCodeInkRgb
}

nightDarkCodeInkRgb : Color {
    red = 212
    green = 228
    blue = 242
}

nightDarkError : Token {
    name = "error"
    kind = Color
    color = nightDarkErrorRgb
}

nightDarkErrorRgb : Color {
    red = 255
    green = 145
    blue = 122
}

nightDarkErrorSurface : Token {
    name = "error-surface"
    kind = Color
    color = nightDarkErrorSurfaceRgb
}

nightDarkErrorSurfaceRgb : Color {
    red = 58
    green = 30
    blue = 27
}

nightDarkOk : Token {
    name = "ok"
    kind = Color
    color = nightDarkOkRgb
}

nightDarkOkRgb : Color {
    red = 115
    green = 239
    blue = 189
}

nightDarkOkSurface : Token {
    name = "ok-surface"
    kind = Color
    color = nightDarkOkSurfaceRgb
}

nightDarkOkSurfaceRgb : Color {
    red = 19
    green = 53
    blue = 47
}

nightDarkWarn : Token {
    name = "warn"
    kind = Color
    color = nightDarkWarnRgb
}

nightDarkWarnRgb : Color {
    red = 255
    green = 214
    blue = 124
}

nightDarkWarnSurface : Token {
    name = "warn-surface"
    kind = Color
    color = nightDarkWarnSurfaceRgb
}

nightDarkWarnSurfaceRgb : Color {
    red = 51
    green = 40
    blue = 24
}

nightDarkInfo : Token {
    name = "info"
    kind = Color
    color = nightDarkInfoRgb
}

nightDarkInfoRgb : Color {
    red = 130
    green = 196
    blue = 245
}

nightDarkInfoSurface : Token {
    name = "info-surface"
    kind = Color
    color = nightDarkInfoSurfaceRgb
}

nightDarkInfoSurfaceRgb : Color {
    red = 21
    green = 40
    blue = 62
}

nightDarkMarkOk : Token {
    name = "mark-ok"
    kind = Color
    color = nightDarkOkRgb
}

nightDarkMarkInfo : Token {
    name = "mark-info"
    kind = Color
    color = nightDarkInfoRgb
}

nightDarkMarkWarn : Token {
    name = "mark-warn"
    kind = Color
    color = nightDarkWarnRgb
}

nightDarkMarkError : Token {
    name = "mark-error"
    kind = Color
    color = nightDarkErrorRgb
}

nightDarkMarkNeutral : Token {
    name = "mark-neutral"
    kind = Color
    color = nightDarkMutedRgb
}

nightDarkFigureLine : Token {
    name = "figure-line"
    kind = Color
    color = nightDarkFigureLineRgb
}

nightDarkFigureLineRgb : Color {
    red = 48
    green = 65
    blue = 92
}

nightDarkEditorWarning : Token {
    name = "editor-warning"
    kind = Color
    color = nightDarkEditorWarningRgb
}

nightDarkEditorWarningRgb : Color {
    red = 232
    green = 192
    blue = 113
}

nightDarkEditorNote : Token {
    name = "editor-note"
    kind = Color
    color = nightDarkEditorNoteRgb
}

nightDarkEditorNoteRgb : Color {
    red = 157
    green = 184
    blue = 242
}

nightDarkEditorErrorGround : Token {
    name = "editor-error-ground"
    kind = Color
    color = nightDarkEditorErrorGroundRgb
}

nightDarkEditorErrorGroundRgb : Color {
    red = 59
    green = 29
    blue = 34
}

nightDarkEditorWarningGround : Token {
    name = "editor-warning-ground"
    kind = Color
    color = nightDarkEditorWarningGroundRgb
}

nightDarkEditorWarningGroundRgb : Color {
    red = 54
    green = 44
    blue = 23
}

nightDarkEditorNoteGround : Token {
    name = "editor-note-ground"
    kind = Color
    color = nightDarkEditorNoteGroundRgb
}

nightDarkEditorNoteGroundRgb : Color {
    red = 27
    green = 43
    blue = 71
}

nightDarkSyntaxKeyword : Token {
    name = "syntax-keyword"
    kind = Color
    color = nightDarkSyntaxKeywordRgb
}

nightDarkSyntaxKeywordRgb : Color {
    red = 199
    green = 146
    blue = 234
}

nightDarkSyntaxType : Token {
    name = "syntax-type"
    kind = Color
    color = nightDarkSyntaxTypeRgb
}

nightDarkSyntaxTypeRgb : Color {
    red = 130
    green = 200
    blue = 255
}

nightDarkSyntaxField : Token {
    name = "syntax-field"
    kind = Color
    color = nightDarkSyntaxFieldRgb
}

nightDarkSyntaxFieldRgb : Color {
    red = 156
    green = 220
    blue = 254
}

nightDarkSyntaxState : Token {
    name = "syntax-state"
    kind = Color
    color = nightDarkSyntaxStateRgb
}

nightDarkSyntaxStateRgb : Color {
    red = 255
    green = 156
    blue = 172
}

nightDarkSyntaxEvent : Token {
    name = "syntax-event"
    kind = Color
    color = nightDarkSyntaxEventRgb
}

nightDarkSyntaxEventRgb : Color {
    red = 255
    green = 203
    blue = 107
}

nightDarkSyntaxInstance : Token {
    name = "syntax-instance"
    kind = Color
    color = nightDarkSyntaxInstanceRgb
}

nightDarkSyntaxInstanceRgb : Color {
    red = 127
    green = 219
    blue = 202
}

nightDarkSyntaxCall : Token {
    name = "syntax-call"
    kind = Color
    color = nightDarkSyntaxCallRgb
}

nightDarkSyntaxCallRgb : Color {
    red = 130
    green = 170
    blue = 255
}

nightDarkSyntaxText : Token {
    name = "syntax-text"
    kind = Color
    color = nightDarkSyntaxTextRgb
}

nightDarkSyntaxTextRgb : Color {
    red = 195
    green = 232
    blue = 141
}

nightDarkSyntaxNumber : Token {
    name = "syntax-number"
    kind = Color
    color = nightDarkSyntaxNumberRgb
}

nightDarkSyntaxNumberRgb : Color {
    red = 247
    green = 140
    blue = 108
}

nightDarkSyntaxComment : Token {
    name = "syntax-comment"
    kind = Color
    color = nightDarkSyntaxCommentRgb
}

nightDarkSyntaxCommentRgb : Color {
    red = 138
    green = 155
    blue = 180
}

nightDarkSyntaxOperator : Token {
    name = "syntax-operator"
    kind = Color
    color = nightDarkSyntaxOperatorRgb
}

nightDarkSyntaxOperatorRgb : Color {
    red = 137
    green = 221
    blue = 255
}

nightDarkSyntaxPunctuation : Token {
    name = "syntax-punctuation"
    kind = Color
    color = nightDarkSyntaxPunctuationRgb
}

nightDarkSyntaxPunctuationRgb : Color {
    red = 161
    green = 177
    blue = 200
}

nightDarkSyntaxName : Token {
    name = "syntax-name"
    kind = Color
    color = nightDarkSyntaxNameRgb
}

nightDarkSyntaxNameRgb : Color {
    red = 212
    green = 228
    blue = 242
}

nightLightTheme : Theme {
    name = "night"
    scheme = Light
    tokens = [nightLightBackground, nightLightSurface, nightLightLine, nightLightInk, nightLightMuted, nightLightAccent, nightLightOnAccent, nightLightAccentHover, nightLightControl, nightLightControlLine, nightLightControlHover, nightLightLink, nightLightFocus, nightLightCodeSurface, nightLightCodeInk, nightLightError, nightLightErrorSurface, nightLightOk, nightLightOkSurface, nightLightWarn, nightLightWarnSurface, nightLightInfo, nightLightInfoSurface, nightLightMarkOk, nightLightMarkInfo, nightLightMarkWarn, nightLightMarkError, nightLightMarkNeutral, nightLightFigureLine, nightLightEditorWarning, nightLightEditorNote, nightLightEditorErrorGround, nightLightEditorWarningGround, nightLightEditorNoteGround, nightLightSyntaxKeyword, nightLightSyntaxType, nightLightSyntaxField, nightLightSyntaxState, nightLightSyntaxEvent, nightLightSyntaxInstance, nightLightSyntaxCall, nightLightSyntaxText, nightLightSyntaxNumber, nightLightSyntaxComment, nightLightSyntaxOperator, nightLightSyntaxPunctuation, nightLightSyntaxName, nightFontBody, nightFontCode, nightTextBody, nightTextSmall, nightTextControl, nightTextBadge, nightTextFigure, nightTextH1, nightTextH2, nightTextH3, nightTextH4, nightTextH5, nightTextH6, nightLeadingBody, nightLeadingHeading, nightWeightHeading, nightWeightStrong, nightWeightControl, nightWeightBadge, nightWeightFigure, nightTrackingBadge, nightSpace2xs, nightSpaceXs, nightSpaceSm, nightSpaceMd, nightSpaceLg, nightSpaceXl, nightSizeLogo, nightSizeIcon, nightRadiusSm, nightRadiusMd, nightRadiusLg, nightBorder, nightBorderStrong, nightElevationPanel, nightMotionFast, nightMeasureCard, nightMeasureKey, nightMeasurePage, nightMeasureNarrow, nightEditorHeight, nightTouchTarget]
    other = nightTheme
}

nightLightBackground : Token {
    name = "background"
    kind = Color
    color = nightLightBackgroundRgb
}

nightLightBackgroundRgb : Color {
    red = 243
    green = 246
    blue = 250
}

nightLightSurface : Token {
    name = "surface"
    kind = Color
    color = nightLightSurfaceRgb
}

nightLightSurfaceRgb : Color {
    red = 255
    green = 255
    blue = 255
}

nightLightLine : Token {
    name = "line"
    kind = Color
    color = nightLightLineRgb
}

nightLightLineRgb : Color {
    red = 213
    green = 221
    blue = 232
}

nightLightInk : Token {
    name = "ink"
    kind = Color
    color = nightLightInkRgb
}

nightLightInkRgb : Color {
    red = 14
    green = 23
    blue = 38
}

nightLightMuted : Token {
    name = "muted"
    kind = Color
    color = nightLightMutedRgb
}

nightLightMutedRgb : Color {
    red = 75
    green = 91
    blue = 112
}

nightLightAccent : Token {
    name = "accent"
    kind = Color
    color = nightLightAccentRgb
}

nightLightAccentRgb : Color {
    red = 10
    green = 122
    blue = 85
}

nightLightOnAccent : Token {
    name = "on-accent"
    kind = Color
    color = nightLightOnAccentRgb
}

nightLightOnAccentRgb : Color {
    red = 255
    green = 255
    blue = 255
}

nightLightAccentHover : Token {
    name = "accent-hover"
    kind = Color
    color = nightLightAccentHoverRgb
}

nightLightAccentHoverRgb : Color {
    red = 8
    green = 100
    blue = 70
}

nightLightControl : Token {
    name = "control"
    kind = Color
    color = nightLightControlRgb
}

nightLightControlRgb : Color {
    red = 237
    green = 241
    blue = 246
}

nightLightControlLine : Token {
    name = "control-line"
    kind = Color
    color = nightLightControlLineRgb
}

nightLightControlLineRgb : Color {
    red = 122
    green = 138
    blue = 159
}

nightLightControlHover : Token {
    name = "control-hover"
    kind = Color
    color = nightLightControlHoverRgb
}

nightLightControlHoverRgb : Color {
    red = 223
    green = 230
    blue = 238
}

nightLightLink : Token {
    name = "link"
    kind = Color
    color = nightLightLinkRgb
}

nightLightLinkRgb : Color {
    red = 31
    green = 95
    blue = 166
}

nightLightFocus : Token {
    name = "focus"
    kind = Color
    color = nightLightFocusRgb
}

nightLightFocusRgb : Color {
    red = 10
    green = 122
    blue = 85
}

nightLightCodeSurface : Token {
    name = "code-surface"
    kind = Color
    color = nightLightCodeSurfaceRgb
}

nightLightCodeSurfaceRgb : Color {
    red = 238
    green = 242
    blue = 247
}

nightLightCodeInk : Token {
    name = "code-ink"
    kind = Color
    color = nightLightCodeInkRgb
}

nightLightCodeInkRgb : Color {
    red = 27
    green = 42
    blue = 61
}

nightLightError : Token {
    name = "error"
    kind = Color
    color = nightLightErrorRgb
}

nightLightErrorRgb : Color {
    red = 168
    green = 50
    blue = 31
}

nightLightErrorSurface : Token {
    name = "error-surface"
    kind = Color
    color = nightLightErrorSurfaceRgb
}

nightLightErrorSurfaceRgb : Color {
    red = 253
    green = 228
    blue = 222
}

nightLightOk : Token {
    name = "ok"
    kind = Color
    color = nightLightOkRgb
}

nightLightOkRgb : Color {
    red = 10
    green = 107
    blue = 75
}

nightLightOkSurface : Token {
    name = "ok-surface"
    kind = Color
    color = nightLightOkSurfaceRgb
}

nightLightOkSurfaceRgb : Color {
    red = 221
    green = 245
    blue = 234
}

nightLightWarn : Token {
    name = "warn"
    kind = Color
    color = nightLightWarnRgb
}

nightLightWarnRgb : Color {
    red = 122
    green = 82
    blue = 0
}

nightLightWarnSurface : Token {
    name = "warn-surface"
    kind = Color
    color = nightLightWarnSurfaceRgb
}

nightLightWarnSurfaceRgb : Color {
    red = 255
    green = 241
    blue = 204
}

nightLightInfo : Token {
    name = "info"
    kind = Color
    color = nightLightInfoRgb
}

nightLightInfoRgb : Color {
    red = 18
    green = 86
    blue = 150
}

nightLightInfoSurface : Token {
    name = "info-surface"
    kind = Color
    color = nightLightInfoSurfaceRgb
}

nightLightInfoSurfaceRgb : Color {
    red = 222
    green = 238
    blue = 252
}

nightLightMarkOk : Token {
    name = "mark-ok"
    kind = Color
    color = nightLightOkRgb
}

nightLightMarkInfo : Token {
    name = "mark-info"
    kind = Color
    color = nightLightInfoRgb
}

nightLightMarkWarn : Token {
    name = "mark-warn"
    kind = Color
    color = nightLightWarnRgb
}

nightLightMarkError : Token {
    name = "mark-error"
    kind = Color
    color = nightLightErrorRgb
}

nightLightMarkNeutral : Token {
    name = "mark-neutral"
    kind = Color
    color = nightLightMutedRgb
}

nightLightFigureLine : Token {
    name = "figure-line"
    kind = Color
    color = nightLightFigureLineRgb
}

nightLightFigureLineRgb : Color {
    red = 207
    green = 216
    blue = 228
}

nightLightEditorWarning : Token {
    name = "editor-warning"
    kind = Color
    color = nightLightEditorWarningRgb
}

nightLightEditorWarningRgb : Color {
    red = 138
    green = 90
    blue = 0
}

nightLightEditorNote : Token {
    name = "editor-note"
    kind = Color
    color = nightLightEditorNoteRgb
}

nightLightEditorNoteRgb : Color {
    red = 53
    green = 87
    blue = 173
}

nightLightEditorErrorGround : Token {
    name = "editor-error-ground"
    kind = Color
    color = nightLightEditorErrorGroundRgb
}

nightLightEditorErrorGroundRgb : Color {
    red = 251
    green = 226
    blue = 220
}

nightLightEditorWarningGround : Token {
    name = "editor-warning-ground"
    kind = Color
    color = nightLightEditorWarningGroundRgb
}

nightLightEditorWarningGroundRgb : Color {
    red = 247
    green = 235
    blue = 207
}

nightLightEditorNoteGround : Token {
    name = "editor-note-ground"
    kind = Color
    color = nightLightEditorNoteGroundRgb
}

nightLightEditorNoteGroundRgb : Color {
    red = 223
    green = 232
    blue = 248
}

nightLightSyntaxKeyword : Token {
    name = "syntax-keyword"
    kind = Color
    color = nightLightSyntaxKeywordRgb
}

nightLightSyntaxKeywordRgb : Color {
    red = 123
    green = 48
    blue = 181
}

nightLightSyntaxType : Token {
    name = "syntax-type"
    kind = Color
    color = nightLightSyntaxTypeRgb
}

nightLightSyntaxTypeRgb : Color {
    red = 11
    green = 90
    blue = 156
}

nightLightSyntaxField : Token {
    name = "syntax-field"
    kind = Color
    color = nightLightSyntaxFieldRgb
}

nightLightSyntaxFieldRgb : Color {
    red = 29
    green = 92
    blue = 134
}

nightLightSyntaxState : Token {
    name = "syntax-state"
    kind = Color
    color = nightLightSyntaxStateRgb
}

nightLightSyntaxStateRgb : Color {
    red = 160
    green = 48
    blue = 63
}

nightLightSyntaxEvent : Token {
    name = "syntax-event"
    kind = Color
    color = nightLightSyntaxEventRgb
}

nightLightSyntaxEventRgb : Color {
    red = 122
    green = 86
    blue = 0
}

nightLightSyntaxInstance : Token {
    name = "syntax-instance"
    kind = Color
    color = nightLightSyntaxInstanceRgb
}

nightLightSyntaxInstanceRgb : Color {
    red = 15
    green = 107
    blue = 90
}

nightLightSyntaxCall : Token {
    name = "syntax-call"
    kind = Color
    color = nightLightSyntaxCallRgb
}

nightLightSyntaxCallRgb : Color {
    red = 47
    green = 79
    blue = 181
}

nightLightSyntaxText : Token {
    name = "syntax-text"
    kind = Color
    color = nightLightSyntaxTextRgb
}

nightLightSyntaxTextRgb : Color {
    red = 61
    green = 107
    blue = 18
}

nightLightSyntaxNumber : Token {
    name = "syntax-number"
    kind = Color
    color = nightLightSyntaxNumberRgb
}

nightLightSyntaxNumberRgb : Color {
    red = 162
    green = 68
    blue = 28
}

nightLightSyntaxComment : Token {
    name = "syntax-comment"
    kind = Color
    color = nightLightSyntaxCommentRgb
}

nightLightSyntaxCommentRgb : Color {
    red = 86
    green = 101
    blue = 120
}

nightLightSyntaxOperator : Token {
    name = "syntax-operator"
    kind = Color
    color = nightLightSyntaxOperatorRgb
}

nightLightSyntaxOperatorRgb : Color {
    red = 10
    green = 102
    blue = 128
}

nightLightSyntaxPunctuation : Token {
    name = "syntax-punctuation"
    kind = Color
    color = nightLightSyntaxPunctuationRgb
}

nightLightSyntaxPunctuationRgb : Color {
    red = 75
    green = 91
    blue = 112
}

nightLightSyntaxName : Token {
    name = "syntax-name"
    kind = Color
    color = nightLightSyntaxNameRgb
}

nightLightSyntaxNameRgb : Color {
    red = 27
    green = 42
    blue = 61
}

nightFontBody : Token {
    name = "font-body"
    kind = Typography
    face = "system-ui, sans-serif"
}

nightFontCode : Token {
    name = "font-code"
    kind = Typography
    face = "ui-monospace, monospace"
}

nightTextBody : Token {
    name = "text-body"
    kind = Typography
    units = 14
}

nightTextSmall : Token {
    name = "text-small"
    kind = Typography
    units = 12
}

nightTextControl : Token {
    name = "text-control"
    kind = Typography
    units = 13
}

nightTextBadge : Token {
    name = "text-badge"
    kind = Typography
    units = 10
}

nightTextFigure : Token {
    name = "text-figure"
    kind = Typography
    units = 28
}

nightTextH1 : Token {
    name = "text-h1"
    kind = Typography
    units = 20
}

nightTextH2 : Token {
    name = "text-h2"
    kind = Typography
    units = 16
}

nightTextH3 : Token {
    name = "text-h3"
    kind = Typography
    units = 14
}

nightTextH4 : Token {
    name = "text-h4"
    kind = Typography
    units = 13
}

nightTextH5 : Token {
    name = "text-h5"
    kind = Typography
    units = 12
}

nightTextH6 : Token {
    name = "text-h6"
    kind = Typography
    units = 12
}

nightLeadingBody : Token {
    name = "leading-body"
    kind = Typography
    leading = 1.45
}

nightLeadingHeading : Token {
    name = "leading-heading"
    kind = Typography
    leading = 1.25
}

nightWeightHeading : Token {
    name = "weight-heading"
    kind = Typography
    weight = 700
}

nightWeightStrong : Token {
    name = "weight-strong"
    kind = Typography
    weight = 700
}

nightWeightControl : Token {
    name = "weight-control"
    kind = Typography
    weight = 520
}

nightWeightBadge : Token {
    name = "weight-badge"
    kind = Typography
    weight = 650
}

nightWeightFigure : Token {
    name = "weight-figure"
    kind = Typography
    weight = 560
}

nightTrackingBadge : Token {
    name = "tracking-badge"
    kind = Typography
    tracking = 1.1
}

nightSpace2xs : Token {
    name = "space-2xs"
    kind = Spacing
    units = 2
}

nightSpaceXs : Token {
    name = "space-xs"
    kind = Spacing
    units = 4
}

nightSpaceSm : Token {
    name = "space-sm"
    kind = Spacing
    units = 6
}

nightSpaceMd : Token {
    name = "space-md"
    kind = Spacing
    units = 10
}

nightSpaceLg : Token {
    name = "space-lg"
    kind = Spacing
    units = 16
}

nightSpaceXl : Token {
    name = "space-xl"
    kind = Spacing
    units = 24
}

nightSizeLogo : Token {
    name = "size-logo"
    kind = Spacing
    units = 24
}

nightSizeIcon : Token {
    name = "size-icon"
    kind = Spacing
    units = 18
}

nightRadiusSm : Token {
    name = "radius-sm"
    kind = Radius
    units = 4
}

nightRadiusMd : Token {
    name = "radius-md"
    kind = Radius
    units = 7
}

nightRadiusLg : Token {
    name = "radius-lg"
    kind = Radius
    units = 12
}

nightBorder : Token {
    name = "border"
    kind = Border
    units = 1
}

nightBorderStrong : Token {
    name = "border-strong"
    kind = Border
    units = 2
}

nightElevationPanel : Token {
    name = "elevation-panel"
    kind = Elevation
    units = 0
}

nightMotionFast : Token {
    name = "motion-fast"
    kind = Motion
    duration = 120ms
}

nightMeasureCard : Token {
    name = "measure-card"
    kind = Measure
    units = 360
}

nightMeasureKey : Token {
    name = "measure-key"
    kind = Measure
    units = 128
}

nightMeasurePage : Token {
    name = "measure-page"
    kind = Measure
    units = 1184
}

nightMeasureNarrow : Token {
    name = "measure-narrow"
    kind = Measure
    units = 720
}

nightEditorHeight : Token {
    name = "editor-height"
    kind = Spacing
    units = 240
}

# A tap on a coarse pointer covers at least this much on each axis (D174).
nightTouchTarget : Token {
    name = "touch-target"
    kind = Spacing
    units = 44
}
