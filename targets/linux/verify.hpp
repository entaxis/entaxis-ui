// Check Qt geometry and dispatch on a specimen independent of the tutorial.
// A different order, node IDs, bound and gap must work in the same process.
static Object specimen() {
    return QJsonDocument::fromJson(R"({
        "schema":"entaxis:pages/1",
        "layouts":[
            {"name":"tracks","variants":[
                {"max":500,"tracks":[0],"gap":11,"limit":0,"inset":10},
                {"max":0,"tracks":[170,0],"gap":17,"limit":720,"inset":20}
            ]},
            {"name":"optional","variants":[
                {"max":500,"tracks":[-1],"gap":0,"limit":0,"inset":0},
                {"max":0,"tracks":[0],"gap":0,"limit":100,"inset":0,"leading":true}
            ]}
        ],
        "pages":[
            {"page":{"path":"one.html","title":"One"},"root":{
                "id":"surface","kind":"Grid","layout":"tracks","children":[
                    {"id":"start","kind":"Text","text":"First"},
                    {"id":"end","kind":"Link","text":"Second","href":"two.html"},
                    {"id":"last","kind":"Text","text":"Third","layout":"optional"}
                ]
            }},
            {"page":{"path":"two.html","title":"Two",
                "blocks":[{"kind":"heading","id":"footer","text":"Section","level":2}]
            },"root":{
                "id":"other","kind":"Column","role":"main","children":[
                    {"id":"last","kind":"Text","text":"Third"},
                    {"id":"renamed","kind":"Text","text":"First"},
                    {"id":"jump","kind":"Link","text":"Jump","href":"#footer"},
                    {"id":"back","kind":"Link","text":"Back","href":"#other"},
                    {"id":"contents","kind":"Slot","slot":"blocks"},
                    {"id":"footer","kind":"Column","role":"footer","children":[]}
                ]
            }}
        ]
    })")
        .object();
}

void PageWindow::verify(const QDir &out) {
    auto settle = [] {
        QApplication::processEvents();
        QApplication::sendPostedEvents(nullptr, QEvent::DeferredDelete);
        QApplication::processEvents();
    };
    auto shot = [&](QString name) {
        require(grab().save(out.filePath(name + ".png")), "Could not save screenshot");
    };
    require(QDir().mkpath(out.path()), "Cannot create proof directory");
    // Validate hidden branches before constructing any widgets for the first page.
    auto refused = [](const Object &book, QString code) {
        try {
            Projection unchecked(book);
        } catch (const std::runtime_error &error) {
            require(QString::fromUtf8(error.what()).startsWith(code),
                    "Wrong diagnostic " + QString::fromUtf8(error.what()));
            return;
        }
        require(false, "Invalid projection accepted, expected " + code);
    };
    auto withRoot = [](Object root) {
        auto book = specimen();
        auto pages = book["pages"].toArray();
        auto second = pages.last().toObject();
        second["root"] = root;
        pages[1] = second;
        book["pages"] = pages;
        return book;
    };
    refused(withRoot({{"id", "item"}, {"kind", "Slot"}, {"slot", "unknown"}}), "UI401");
    refused(withRoot({{"id", "item"}, {"kind", "Grid"}, {"layout", "unknown"}}), "UI401");
    refused(withRoot({{"id", "item"}, {"kind", "Unknown"}}), "UI401");
    Object link{{"id", "jump"}, {"kind", "Link"}, {"text", "Go"}};
    for (auto href : {"missing.html", "#missing", "#jump", "#footer"}) {
        link["href"] = href;
        refused(withRoot(link), "UI202");
    }
    link["href"] = "one.html";
    link["children"] = Array{Object{{"id", "word"}, {"kind", "Text"}, {"text", "Go"}}};
    refused(withRoot(link), "UI401");
    link.remove("text");
    link["children"] = Array{Object{{"id", "inner"}, {"kind", "Link"}, {"text", "Go"}, {"href", "one.html"}}};
    refused(withRoot(link), "UI401");
    link.remove("children");
    refused(withRoot(link), "UI401");

    Object deep{{"id", "leaf"}, {"kind", "Text"}, {"text", "Leaf"}};
    for (int i = 1; i <= 16; i++) {
        deep = Object{{"id", QString::number(i)}, {"kind", "Column"}, {"children", Array{deep}}};
        if (i == 15)
            Projection accepted(withRoot(deep));
    }
    refused(withRoot(deep), "UI401");
    auto hidden = specimen();
    auto layouts = hidden["layouts"].toArray();
    layouts.append(Object{
        {"name", "hidden"},
        {"variants",
         Array{Object{{"max", 0}, {"gap", 0}, {"inset", 0}, {"limit", 0}, {"tracks", Array{-1, -1}}}}}});
    hidden["layouts"] = layouts;
    refused(hidden, "UI401");
    PageWindow probe(specimen());
    probe.show();
    probe.resize(1024, 680);
    probe.render();
    settle();
    auto first = probe.nodesById.value("start"), last = probe.nodesById.value("end");
    require(first && last && first->x() == 20 && first->width() == 170 && last->x() == 207 &&
                last->width() == 493 && first->y() == last->y() && probe.nodesById.contains("last"),
            "Grid did not honor fixed and fill tracks");
    auto leading = probe.nodesById.value("last");
    require(leading->width() == 100 && leading->x() == 20, "Leading alignment missing");
    probe.setLayoutDirection(Qt::RightToLeft);
    probe.render();
    settle();
    leading = probe.nodesById.value("last");
    require(leading && leading->x() + leading->width() == 700, "RTL leading alignment missing");
    probe.setLayoutDirection(Qt::LeftToRight);
    probe.resize(500, 680);
    probe.render();
    settle();
    first = probe.nodesById.value("start");
    last = probe.nodesById.value("end");
    require(first && last && last->y() == first->height() + 11 && !probe.nodesById.contains("last"),
            "Grid did not wrap or hide at inclusive breakpoint");
    auto testLink = qobject_cast<QPushButton *>(last);
    require(testLink && testLink->isEnabled(), "Missing native link");
    testLink->click();
    settle();
    require(probe.index() == 1 && probe.nodesById.contains("renamed") && probe.nodesById.contains("last") &&
                probe.nodesById.value("renamed")->y() > probe.nodesById.value("last")->y(),
            "Route, key or order was inferred");
    auto jump = qobject_cast<QPushButton *>(probe.nodesById.value("jump"));
    auto heading = probe.fragments.value("footer");
    require(jump && heading && heading != probe.nodesById.value("footer"),
            "Heading shadowed by a control ID");
    jump->click();
    require(probe.focusWidget() == heading, "Heading jump did not focus the document heading");
    probe.step(-1);
    require(probe.index() == 0, "Back failed");
    probe.step(1);
    require(probe.index() == 1, "Forward failed");
    probe.hide();

    Array observations;
    int cards = 0, links = 0, plots = 0, activated = 0;
    for (int viewport : {1280, 375}) {
        resize(viewport, viewport == 375 ? 812 : 900);
        for (int i = 0; i < model.pages.size(); i++) {
            open(str(model.page(i), "path"));
            settle();
            require(index() == i, "Wrong route");
            require(!scroll->horizontalScrollBar()->maximum(), "Unexpected horizontal overflow");
            auto root = scroll->widget();
            auto nodes = root->findChildren<QWidget *>();
            nodes.prepend(root);
            Array items;
            QStringList cardKeys;
            for (auto view : nodes) {
                auto id = view->property("nodeId").toString();
                if (id.isEmpty())
                    continue;
                require(nodesById.contains(id) && view->isVisible(), "Missing node " + id);
                auto pos = view->mapTo(root, QPoint());
                auto kind = view->property("kind").toString();
                if (kind == "Card") {
                    cards++;
                    cardKeys << id;
                }
                if (kind == "Link")
                    links++;
                require(pos.x() >= 0 && pos.x() + view->width() <= root->width(), "Node exceeds width " + id);
                if (kind == "Link" || kind == "Card" || kind == "Text")
                    require(view->height() > 0, "Collapsed node " + id);
                items.append(Object{{"id", id},
                                    {"kind", kind},
                                    {"role", view->property("role").toString()},
                                    {"href", view->property("href").toString()},
                                    {"layout", view->property("layoutName").toString()},
                                    {"x", pos.x()},
                                    {"y", pos.y()},
                                    {"width", view->width()},
                                    {"height", view->height()}});
            }
            observations.append(Object{{"width", viewport}, {"path", str(page(), "path")}, {"nodes", items}});
            if (i <= 1)
                shot(QString(i == 0 ? "overview" : "chapter") + (viewport == 375 ? "-narrow" : ""));
            if (viewport == 1280) {
                for (auto view : nodes) {
                    if (!dynamic_cast<Graph *>(view))
                        continue;
                    if (++plots == 1) {
                        scroll->ensureWidgetVisible(view);
                        shot("graph");
                    }
                }
                for (const auto &id : cardKeys) {
                    auto tile = qobject_cast<QPushButton *>(nodesById.value(id));
                    require(tile && !tile->accessibleName().isEmpty(), "Missing card control " + id);
                    if (!tile->isEnabled())
                        continue;
                    auto href = tile->property("href").toString();
                    auto target = model.routes.value(href, -1);
                    tile->click();
                    settle();
                    require(index() == target, "Wrong card route " + href);
                    if (target != i)
                        step(-1);
                    settle();
                    require(index() == i, "Back failed after " + href);
                    activated++;
                }
            }
        }
        open(str(model.page(0), "path"));
        changeTheme();
        changeSize(1);
        settle();
        shot(viewport == 375 ? "dark-narrow" : "dark");
        changeSize(-1);
        changeTheme();
        settle();
    }
    QFile log(out.filePath("native.json"));
    auto bytes = QJsonDocument(observations).toJson(QJsonDocument::Compact);
    require(log.open(QIODevice::WriteOnly) && log.write(bytes) == bytes.size() && log.flush(),
            "Proof write failed");
    printf("%lld pages, %d graphs, %d card activations, %d card and %d link observations over two widths. "
           "Independent layout and history checks passed.\n",
           static_cast<long long>(model.pages.size()), plots, activated, cards, links);
}
