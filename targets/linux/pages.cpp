// Linux target for resolved portable pages. Native controls own measurement and events.
// The input owns page topology, links, ordered content and responsive layout.
#include "document.hpp"
#include <QComboBox>
#include <QCompleter>
#include <QJsonParseError>
#include <QMenu>
#include <QRegularExpression>
#include <QResizeEvent>
#include <QSet>
#include <QStandardPaths>

static void require(bool ok, const QString &reason) {
    if (!ok)
        throw std::runtime_error(reason.toStdString());
}

// Reject unsupported nodes in every branch, including tracks hidden at this width.
class Projection {
    QHash<QString, Array> layouts;

    // Node IDs identify controls. Fragments identify only rendered landmarks and document headings.
    struct PageIndex {
        QSet<QString> ids, fragments;
        QStringList jumps;
        bool blocks = false, outline = false;
    };

    void validate(const Object &node, PageIndex &index, int depth = 1) const {
        static const QSet<QString> kinds = {"Column", "Row", "Grid", "Text", "Link", "Slot", "Card"};
        static const QSet<QString> bindings = {"toolbar", "lead", "showcase", "note", "blocks", "outline"};
        auto kind = str(node, "kind"), id = str(node, "id"), layout = str(node, "layout");
        auto role = str(node, "role"), slot = str(node, "slot");
        auto children = node["children"].toArray();
        require(depth <= 16, "UI401 page exceeds 16 levels");
        require(!id.isEmpty() && !index.ids.contains(id), "UI401 missing or duplicate page node ID " + id);
        index.ids.insert(id);
        require(kinds.contains(kind), "UI401 unsupported node " + kind);
        if (!layout.isEmpty())
            require(layouts.contains(layout), "UI401 unknown layout " + layout);
        if (kind == "Row" || kind == "Column" || kind == "Grid") {
            require(node["children"].isArray(), "UI401 missing child list " + id);
            if (role == "main" || role == "section")
                index.fragments.insert(id);
        } else if (kind == "Link") {
            bool text = !str(node, "text").trimmed().isEmpty();
            require(text == children.isEmpty(), "UI401 link must supply text or text children " + id);
            for (const auto &child : children)
                require(str(child.toObject(), "kind") == "Text", "UI401 link contains a non-text node " + id);
        } else {
            require(children.isEmpty(), "UI401 unexpected children " + id);
            if (kind == "Text")
                require(node["text"].isString(), "UI401 missing text " + id);
            if (kind == "Slot") {
                require(bindings.contains(slot), "UI401 unsupported slot " + slot);
                index.blocks |= slot == "blocks";
                index.outline |= slot == "outline";
            }
        }
        if (kind == "Link" || kind == "Card" || (kind == "Slot" && slot == "toolbar")) {
            auto href = str(kind == "Card" ? node["card"].toObject() : node, "href");
            if (kind == "Link" && href.startsWith('#'))
                index.jumps.append(href.mid(1));
            else
                require(routes.contains(href), "UI202 unknown route " + href);
        }
        for (const auto &child : children)
            validate(child.toObject(), index, depth + 1);
    }

    void validatePage(const Object &entry) const {
        static const QSet<QString> rich = {"heading", "para",  "list",   "quote",   "code",
                                           "table",   "graph", "runner", "releases"};
        PageIndex index;
        validate(entry["root"].toObject(), index);
        auto data = entry["page"].toObject();
        if (index.blocks)
            for (const auto &raw : data["blocks"].toArray()) {
                auto block = raw.toObject();
                auto kind = str(block, "kind");
                require(rich.contains(kind), "UI401 unsupported block " + kind);
                if (kind == "heading") {
                    auto id = str(block, "id");
                    require(!id.isEmpty() && !index.fragments.contains(id),
                            "UI202 missing or duplicate anchor " + id);
                    index.fragments.insert(id);
                }
            }
        if (index.outline)
            for (const auto &item : data["toc"].toArray())
                index.jumps.append(str(item.toObject(), "id"));
        for (const auto &id : index.jumps)
            require(index.fragments.contains(id), "UI202 unknown anchor #" + id);
    }

public:
    Array pages;
    QHash<QString, int> routes;

    explicit Projection(const Object &book) : pages(book["pages"].toArray()) {
        require(str(book, "schema") == "entaxis:pages/1" && !pages.isEmpty(),
                "UI401 expected entaxis:pages/1");
        for (const auto &raw : book["layouts"].toArray()) {
            auto rule = raw.toObject();
            auto name = str(rule, "name");
            auto variants = rule["variants"].toArray();
            require(!name.isEmpty() && !layouts.contains(name) && !variants.isEmpty(),
                    "Invalid layout " + name);
            int previous = 0;
            for (int i = 0; i < variants.size(); i++) {
                auto v = variants.at(i).toObject();
                auto max = v["max"].toInt(-1);
                require(i + 1 == variants.size() ? max == 0 : max > previous, "Invalid breakpoint " + name);
                previous = max;
                for (auto key : {"inset", "gap", "limit"})
                    require(v[key].toInt(-1) >= 0 && v[key].toInt() <= 65535, "Invalid layout unit " + name);
                auto tracks = v["tracks"].toArray();
                bool visible = false;
                for (const auto &track : tracks) {
                    require(track.toInt(-2) >= -1 && track.toInt() <= 65535, "UI401 invalid track " + name);
                    visible |= track.toInt() >= 0;
                }
                require(visible || tracks == Array{-1}, "UI401 no visible tracks " + name);
            }
            layouts.insert(name, variants);
        }
        static const QRegularExpression pagePath(R"(^[a-zA-Z0-9_-]+[.]html$)");
        for (int i = 0; i < pages.size(); i++) {
            auto path = str(page(i), "path");
            require(pagePath.match(path).hasMatch() && !routes.contains(path),
                    "UI202 invalid or duplicate route " + path);
            routes.insert(path, i);
        }
        for (const auto &entry : pages)
            validatePage(entry.toObject());
    }
    Object page(int i) const { return pages.at(i).toObject()["page"].toObject(); }
    Object root(int i) const { return pages.at(i).toObject()["root"].toObject(); }
    Object variant(QString name, int viewport) const {
        for (const auto &raw : layouts.value(name)) {
            auto rule = raw.toObject();
            int max = rule["max"].toInt();
            if (max == 0 || viewport <= max)
                return rule;
        }
        return {};
    }
};

// A push button's default size hints ignore its child labels. Use their wrapped height.
class Tile final : public QPushButton {
public:
    Tile() {
        setCursor(Qt::PointingHandCursor);
        auto policy = QSizePolicy(QSizePolicy::Ignored, QSizePolicy::Preferred);
        policy.setHeightForWidth(true);
        setSizePolicy(policy);
        setAutoDefault(false);
    }
    QSize sizeHint() const override { return {260, heightForWidth(260)}; }
    QSize minimumSizeHint() const override { return {0, 0}; }
    int heightForWidth(int w) const override {
        return layout() ? layout()->totalHeightForWidth(qMax(1, w)) : 0;
    }
};

class PageWindow final : public DocumentWidgets {
    struct Location {
        int index;
        int y;
    };
    Projection model;
    QVector<Location> history{{0, 0}};
    int cursor = 0;
    QScrollArea *scroll = new QScrollArea;
    QComboBox *search = nullptr;
    QHash<QString, QWidget *> nodesById;
    QTimer resized;
    int index() const { return history.at(cursor).index; }
    Object page() const { return model.page(index()); }
    QScrollBar *position() const { return scroll->verticalScrollBar(); }

    void open(const QString &href) override {
        if (href.startsWith('#')) {
            auto target = fragments.value(href.mid(1));
            if (target) {
                position()->setValue(target->mapTo(scroll->widget(), QPoint()).y());
                target->setFocus(Qt::OtherFocusReason);
            }
            return;
        }
        if (!model.routes.contains(href))
            return;
        int target = model.routes.value(href);
        if (index() != target) {
            history[cursor].y = position()->value();
            history.resize(cursor + 1);
            history.append({target, 0});
            cursor++;
        }
        render();
        scroll->setFocus();
    }
    void step(int direction) {
        if (cursor + direction < 0 || cursor + direction >= history.size())
            return;
        history[cursor].y = position()->value();
        cursor += direction;
        render(history.at(cursor).y);
        scroll->setFocus();
    }
    void refresh() {
        auto sb = position();
        double ratio = sb->value() / double(qMax(1, sb->maximum()));
        auto focus = QApplication::focusWidget();
        auto id = focus ? focus->property("nodeId").toString() : QString();
        render();
        if (!id.isEmpty() && nodesById.contains(id))
            nodesById[id]->setFocus(Qt::OtherFocusReason);
        sb->setValue(qRound(sb->maximum() * ratio));
    }
    void changeSize(int delta) {
        zoom = qBound(-2, zoom + delta, 5);
        refresh();
    }
    void changeTheme() {
        dark = !dark;
        applyTheme();
        refresh();
    }
    void applyTheme() {
        c = dark ? night : day;
        setStyleSheet(QString(R"(
            QWidget {color:%1; background:%2;}
            QWidget#toolbar {background:%3; border-bottom:1px solid %4;}
            QScrollArea {border:0;}
            QPushButton {border:none;background:transparent; border-radius:7px; padding:7px 10px;}
            QPushButton#tool {padding:0px;min-width:32px; min-height:32px; color:%1;}
            QPushButton:hover {background:%6;}
            QPushButton:disabled {color:%5;}
            QPushButton#card {background:%3; border:1px solid %4; border-radius:13px; padding:0px;}
            QPushButton#card:hover {background:%6; border:1px solid %7;}
            QPushButton#move {background:%8;color:%7; padding:0px;}
            QPushButton#move:hover {border:1px solid %7;}
            QPushButton#nav {padding:0px; text-align:left;}
            QPushButton[current=true] {background:%8;}
            QPushButton:focus, QPushButton#nav:focus, QPushButton#card:focus, QPushButton#move:focus {border:2px solid %7;}
            QPushButton#skip {padding:0px;color:transparent;}
            QPushButton#skip:focus {color:%1; background:%3; font-size:14px;}
            QComboBox::drop-down {border:0px;width:25px;}
            QComboBox::down-arrow {width:0px;}
            QPushButton#outline {background:%8;color:%7;}
            QComboBox {border:1px solid %4; border-radius:7px; min-height:32px; padding:0 10px; background:%3;}
            QComboBox QLineEdit {background:%3;}
            QComboBox:focus {border:1px solid %7;}
            QMenu::item:selected, QAbstractItemView::item:selected {color:%7;background:%8;}
            QScrollBar:vertical {width:9px; background:transparent;}
            QScrollBar::handle:vertical {background:#799590;min-height:28px;border-radius:4px;}
            QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical {height:0;}
            QScrollBar::add-page:vertical,QScrollBar::sub-page:vertical {background:transparent;}
        )")
                          .arg(c.text, c.page, c.card, c.line, c.muted, c.hover, c.accent, c.tint));
    }
    QWidget *toolbar(const Object &node, int w) {
        auto bar = new QWidget;
        bar->setObjectName("toolbar");
        auto layout = new QHBoxLayout(bar);
        bool compact = w < 620;
        layout->setContentsMargins(compact ? 5 : 20, 10, compact ? 5 : 20, 10);
        layout->setSpacing(compact ? 2 : 8);
        auto back = button("←", "Back (Alt+Left)", [this] { step(-1); });
        auto forward = button("→", "Forward (Alt+Right)", [this] { step(1); });
        back->setEnabled(cursor > 0);
        forward->setEnabled(cursor + 1 < history.size());
        for (auto b : {back, forward}) {
            b->setFont(fontFor(19, 500));
            layout->addWidget(b);
        }
        auto home = button(compact ? "⌂" : str(node, "label"), str(node, "label"),
                           [this, node] { open(str(node, "href")); });
        home->setFont(fontFor(compact ? 19 : 16, 680));
        if (!compact) {
            home->setIcon(QIcon(logo(32)));
            home->setIconSize(QSize(26, 26));
            home->setMinimumWidth(home->fontMetrics().horizontalAdvance(home->text()) + 52);
        }
        layout->addWidget(home);
        if (!compact)
            layout->addStretch();
        search = new QComboBox;
        search->setEditable(true);
        search->setInsertPolicy(QComboBox::NoInsert);
        search->setAccessibleName(str(node, "text"));
        search->setToolTip(str(node, "text") + " (Ctrl+K)");
        search->setSizePolicy(QSizePolicy::Ignored, QSizePolicy::Fixed);
        search->setMaximumWidth(360);
        auto arrow = new QLabel("⌄", search);
        arrow->setFixedWidth(18);
        arrow->setAttribute(Qt::WA_TransparentForMouseEvents);
        arrow->setStyleSheet("color:" + c.muted + ";background:transparent;");
        auto align = new QHBoxLayout(search);
        align->setContentsMargins(0, 0, 4, 0);
        align->addWidget(arrow, 0, Qt::AlignRight);
        search->lineEdit()->setPlaceholderText(str(node, "text"));
        for (int i = 0; i < model.pages.size(); i++)
            search->addItem(str(model.page(i), "title"), str(model.page(i), "path"));
        search->completer()->setFilterMode(Qt::MatchContains);
        search->completer()->setCaseSensitivity(Qt::CaseInsensitive);
        search->setCurrentIndex(-1);
        connect(search, &QComboBox::activated, this, [this](int i) { open(search->itemData(i).toString()); });
        layout->addWidget(search, 2);
        if (!compact)
            layout->addStretch();
        auto dec = button("A−", "Smaller text", [this] { changeSize(-1); });
        auto inc = button("A+", "Larger text", [this] { changeSize(1); });
        dec->setEnabled(zoom > -2);
        inc->setEnabled(zoom < 5);
        layout->addWidget(dec);
        layout->addWidget(inc);
        auto theme = button(dark ? "☀" : "☾", "Toggle light or dark", [this] { changeTheme(); });
        theme->setFont(fontFor(19));
        layout->addWidget(theme);
        return bar;
    }
    QWidget *slotWidget(const Object &node, int w) {
        QString slot = str(node, "slot");
        if (slot == "toolbar")
            return toolbar(node, w);
        if (slot == "outline") {
            auto b = button(str(node, "label"), str(node, "label"), [] {}, "outline");
            auto menu = new QMenu(b);
            for (const auto &raw : page()["toc"].toArray()) {
                auto entry = raw.toObject();
                menu->addAction(str(entry, "text"), this, [this, entry] { open("#" + str(entry, "id")); });
            }
            b->setMenu(menu);
            b->setEnabled(!menu->isEmpty());
            return b;
        }
        if (slot == "lead" || slot == "note")
            return paragraph(page()[slot], slot == "lead" ? 17 : 14);
        auto panel = new QWidget;
        auto box = new QVBoxLayout(panel);
        box->setContentsMargins(0, 0, 0, 0);
        box->setSpacing(15);
        if (slot == "showcase")
            code(box, page()["showcase"].toObject());
        else
            for (const auto &raw : page()["blocks"].toArray())
                block(box, raw.toObject());
        return panel;
    }
    QLabel *textRun(QString t, QString role, int w) {
        if (role == "heading")
            return label(t, (w < 460 ? 27 : 34) + zoom, c.text, 720, true);
        if (role == "subheading")
            return label(t, 22 + zoom, c.text, 670);
        if (role == "title")
            return label(t, 18 + zoom, c.text, 670, true);
        if (role == "code") {
            auto l = label(t, 13 + zoom, c.muted);
            l->setFont(fontFor(13 + zoom, 450, "Fira Code"));
            return l;
        }
        if (role == "label" || role == "number" || role == "paragraph")
            return label(t, 13 + zoom, c.accent, 670);
        if (role == "secondary")
            return label(t, 13 + zoom, c.muted);
        return label(t, 15 + zoom, c.body);
    }
    QWidget *link(const Object &node, int w) {
        bool card = str(node, "kind") == "Card";
        auto data = card ? node["card"].toObject() : node;
        auto target = str(data, "href"), role = str(node, "role");
        auto text = str(data, "text");
        auto name = str(data, card ? "name" : "label");
        if (name.isEmpty())
            name = text;
        if (name.isEmpty())
            for (const auto &child : node["children"].toArray())
                name += (name.isEmpty() ? "" : " ") + str(child.toObject(), "text");
        bool current = node["current"].toBool();
        auto activate = [this, target] { open(target); };
        if (role == "skip") {
            auto b = button(name, name, activate, "skip");
            b->setShortcut(QKeySequence("Alt+S"));
            b->installEventFilter(this);
            return b;
        }
        auto b = new Tile;
        bool action = role == "primary" || role == "previous" || role == "next";
        b->setObjectName(card ? "card" : action ? "move" : "nav");
        b->setAccessibleName(name);
        b->setProperty("current", current);
        bool inlineLink = role == "navigation";
        b->setProperty("inlineLink", inlineLink);
        auto box = new QBoxLayout(inlineLink ? QBoxLayout::LeftToRight : QBoxLayout::TopToBottom, b);
        int px = card ? 17 : action ? 12 : inlineLink ? 8 : 6;
        box->setContentsMargins(px, px, px, px);
        box->setSpacing(card ? 8 : 4);
        if (card) {
            b->setEnabled(data["available"].toBool());
            for (const auto &raw : data["content"].toArray()) {
                auto run = raw.toObject();
                box->addWidget(textRun(str(run, "text"), str(run, "role"), w));
            }
            box->addStretch();
        } else if (!node["children"].toArray().isEmpty()) {
            auto children = node["children"].toArray();
            int inner = w - 2 * px;
            for (int i = 0; i < children.size(); i++) {
                auto child = children.at(i).toObject();
                int cell = inlineLink && i + 1 < children.size() ? qMin(inner / 2, intrinsic(child)) : inner;
                auto view = draw(child, cell, b);
                box->addWidget(view);
                if (inlineLink)
                    inner -= cell + box->spacing();
            }
        } else {
            auto line = label(text.isEmpty() ? name : text, (action ? 15 : 13) + zoom,
                              action || current ? c.accent : c.body, action || current ? 640 : 470);
            if (action)
                line->setAlignment(Qt::AlignCenter);
            box->addWidget(line);
        }
        for (auto child : b->findChildren<QLabel *>()) {
            child->setTextInteractionFlags(Qt::NoTextInteraction);
            child->setAttribute(Qt::WA_TransparentForMouseEvents);
        }
        connect(b, &QPushButton::clicked, this, activate);
        return b;
    }
    // Unconstrained rows pack their text to its measured width and wrap between children.
    int intrinsic(const Object &node) {
        QString text = str(node, "text");
        if (str(node, "kind") == "Text") {
            QScopedPointer<QLabel> l(textRun(text, str(node, "role"), 600));
            return l->fontMetrics().horizontalAdvance(text) + 4;
        }
        if (str(node, "kind") == "Link")
            return QFontMetrics(fontFor(13 + zoom)).horizontalAdvance(text) + 20;
        return 0;
    }
    void flow(QWidget *panel, const Array &children, int w, int gap) {
        int x = 0, y = 0, lineHeight = 0;
        for (const auto &raw : children) {
            auto node = raw.toObject();
            if (withheld(node))
                continue;
            int need = intrinsic(node);
            auto view = draw(node, need ? qMin(need, w) : w, panel);
            if (x && x + view->width() > w) {
                y += lineHeight + gap;
                x = 0;
                lineHeight = 0;
            }
            view->move(isRightToLeft() ? w - x - view->width() : x, y);
            lineHeight = qMax(lineHeight, view->height());
            x += view->width() + gap;
        }
        panel->setFixedSize(w, y + lineHeight);
    }
    bool withheld(const Object &node) const {
        return model.variant(str(node, "layout"), width())["tracks"].toArray() == Array{-1};
    }
    // Resolve the tracks once per row. Hidden cells retain their source index.
    // The shares of the remaining pixels include any indivisible last pixel.
    static QVector<int> resolve(const Array &tracks, int space, int gap) {
        QVector<int> widths;
        int fixed = 0, visible = 0, fill = 0;
        for (const auto &raw : tracks) {
            int units = raw.toInt();
            widths << units;
            if (units < 0)
                continue;
            visible++;
            if (units == 0)
                fill++;
            else
                fixed += units;
        }
        int remaining = space - fixed - gap * (visible - 1);
        for (int &width : widths)
            if (width == 0) {
                width = qMax(1, remaining / fill--);
                remaining -= width;
            }
        return widths;
    }
    void group(QWidget *panel, const Object &node, const Object &frame, int w) {
        auto children = node["children"].toArray();
        auto tracks = frame["tracks"].toArray();
        auto kind = str(node, "kind");
        auto role = str(node, "role");
        if (tracks.isEmpty() && kind == "Row" && role == "paragraph") {
            flow(panel, children, w, 10);
            return;
        }
        if (tracks.isEmpty()) {
            int count = kind == "Row" && w > 320 * children.size() ? qMax(1, int(children.size())) : 1;
            for (int i = 0; i < count; i++)
                tracks.append(0);
        }
        int inset = frame["inset"].toInt(role == "footer" ? 20 : 0),
            gap = frame["gap"].toInt(role == "list"       ? 3
                                     : role == "document" ? 16
                                                          : 12);
        auto widths = resolve(tracks, w - 2 * inset, gap);
        int y = 0;
        for (int start = 0; start < children.size(); start += widths.size()) {
            int x = inset, height = 0;
            QList<QWidget *> tiles;
            for (int col = 0; col < widths.size() && start + col < children.size(); col++) {
                int cell = widths.at(col);
                if (cell < 0)
                    continue;
                auto childNode = children.at(start + col).toObject();
                if (withheld(childNode))
                    continue;
                auto child = draw(childNode, cell, panel);
                bool leading = model.variant(str(childNode, "layout"), width())["leading"].toBool();
                int left = x + (leading ? 0 : (cell - child->width()) / 2);
                child->move(isRightToLeft() ? w - left - child->width() : left, y);
                // The skip action floats over the toolbar while it has keyboard focus.
                if (child->property("role") != "skip")
                    height = qMax(height, child->height());
                if (kind == "Grid")
                    tiles << child;
                x += cell + gap;
            }
            for (auto tile : tiles) {
                tile->setFixedHeight(height);
                auto nested = tile->findChildren<QPushButton *>("card", Qt::FindDirectChildrenOnly);
                if (nested.size() == 1 && nested.first()->y() == 0)
                    nested.first()->setFixedHeight(height);
            }
            if (height > 0)
                y += height + gap;
        }
        panel->setFixedSize(w, qMax(0, y - gap));
    }
    QWidget *draw(const Object &node, int available, QWidget *parent = nullptr) {
        auto kind = str(node, "kind"), id = str(node, "id"), role = str(node, "role");
        auto layout = str(node, "layout");
        auto frame = model.variant(layout, width());
        int limit = frame["limit"].toInt();
        int w = qMax(1, limit ? qMin(available, limit) : available);
        QWidget *view = nullptr;
        if (kind == "Text" && role == "title" && parent && parent->property("inlineLink").toBool())
            view = label(str(node, "text"), 13 + zoom, c.text, 540);
        else if (kind == "Text")
            view = textRun(str(node, "text"), role, w);
        else if (kind == "Link" || kind == "Card")
            view = link(node, w);
        else if (kind == "Slot")
            view = slotWidget(node, w);
        if (!view) {
            view = new QWidget(parent);
            group(view, node, frame, w);
        } else {
            view->setParent(parent);
            view->setFixedWidth(w);
            view->ensurePolished();
            auto h = view->heightForWidth(w);
            view->setFixedHeight(
                role == "skip" ? 1 : qMax(view->minimumHeight(), h >= 0 ? h : view->sizeHint().height()));
        }
        view->setProperty("nodeId", id);
        view->setProperty("kind", kind);
        view->setProperty("role", role);
        view->setProperty("layoutName", layout);
        view->setProperty("slot", str(node, "slot"));
        view->setProperty("href", kind == "Card" ? str(node["card"].toObject(), "href") : str(node, "href"));
        if (!str(node, "label").isEmpty())
            view->setAccessibleName(str(node, "label"));
        nodesById.insert(id, view);
        if ((kind == "Row" || kind == "Grid" || kind == "Column") && (role == "main" || role == "section"))
            fragments.insert(id, view);
        return view;
    }
    void render(int offset = 0) {
        resized.stop();
        if (auto old = scroll->takeWidget())
            old->deleteLater();
        nodesById.clear();
        fragments.clear();
        search = nullptr;
        setWindowTitle("Entaxis UI · " + str(page(), "title"));
        int available = width() - scroll->verticalScrollBar()->sizeHint().width();
        auto body = draw(model.root(index()), available, scroll->viewport());
        scroll->setWidget(body);
        position()->setValue(offset);
    }
    bool eventFilter(QObject *obj, QEvent *event) override {
        if (auto view = qobject_cast<QPushButton *>(obj); view && view->objectName() == "skip") {
            if (event->type() == QEvent::FocusIn) {
                view->setFixedHeight(34);
                view->raise();
                scroll->ensureWidgetVisible(view);
            }
            if (event->type() == QEvent::FocusOut)
                view->setFixedHeight(1);
        }
        return QWidget::eventFilter(obj, event);
    }
    void resizeEvent(QResizeEvent *event) override {
        QWidget::resizeEvent(event);
        if (event->size().width() != event->oldSize().width())
            resized.start();
    }

public:
    explicit PageWindow(const Object &book) : model(book) {
        auto box = new QVBoxLayout(this);
        box->setContentsMargins(0, 0, 0, 0);
        scroll->setFrameShape(QFrame::NoFrame);
        scroll->setAlignment(Qt::AlignHCenter | Qt::AlignTop);
        scroll->setVerticalScrollBarPolicy(Qt::ScrollBarAlwaysOn);
        scroll->setFocusPolicy(Qt::StrongFocus);
        box->addWidget(scroll);
        resized.setSingleShot(true);
        resized.setInterval(45);
        connect(&resized, &QTimer::timeout, this, [this] { refresh(); });
        setMinimumSize(340, 420);
        applyTheme();
        resize(1340, 960);
        render();
        key(QKeySequence("Ctrl+K"), [this] {
            if (search) {
                scroll->ensureWidgetVisible(search);
                search->setFocus();
                search->lineEdit()->selectAll();
            }
        });
        key(QKeySequence("Alt+Left"), [this] { step(-1); });
        key(QKeySequence("Alt+Right"), [this] { step(1); });
        key(QKeySequence("Alt+Home"), [this] { open(str(model.page(0), "path")); });
        key(QKeySequence("Ctrl++"), [this] { changeSize(1); });
        key(QKeySequence("Ctrl+-"), [this] { changeSize(-1); });
        key(QKeySequence("Esc"), [this] { scroll->setFocus(); });
        key(QKeySequence::Quit, [this] { close(); });
        scroll->setFocus();
    }
    void verify(const QDir &out);
};

#include "verify.hpp"

int main(int argc, char **argv) {
    QApplication app(argc, argv);
    app.setApplicationName("Entaxis UI");
    app.setDesktopFileName("entaxis-pages");
    app.setWindowIcon(logo(128));
    app.setFont(fontFor(14));
    app.setStyle("Fusion");
    try {
        bool verify = argc == 4 && QString(argv[2]) == "--verify";
        require(argc == 1 || argc == 2 || verify, "Usage: entaxis-pages [PAGES.json] [--verify DIR]");
        const auto location = QStandardPaths::writableLocation(QStandardPaths::GenericDataLocation);
        QFile input(argc == 1 ? location + "/entaxis-pages/pages.json" : QString::fromLocal8Bit(argv[1]));
        require(input.open(QIODevice::ReadOnly), "Cannot open " + input.fileName());
        QJsonParseError error;
        auto book = QJsonDocument::fromJson(input.readAll(), &error);
        require(error.error == QJsonParseError::NoError, error.errorString());
        PageWindow reader(book.object());
        reader.show();
        if (verify) {
            reader.verify(QDir(QString::fromLocal8Bit(argv[3])));
            return 0;
        }
        return app.exec();
    } catch (const std::exception &error) {
        fprintf(stderr, "%s\n", error.what());
        return 2;
    }
}
