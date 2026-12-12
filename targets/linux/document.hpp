// Native controls for the rich document slots supplied by the tutorial.
#pragma once
#include <QApplication>
#include <QClipboard>
#include <QDir>
#include <QFile>
#include <QHBoxLayout>
#include <QJsonArray>
#include <QJsonDocument>
#include <QJsonObject>
#include <QLabel>
#include <QLineEdit>
#include <QPainter>
#include <QPainterPath>
#include <QPlainTextEdit>
#include <QPushButton>
#include <QScrollArea>
#include <QScrollBar>
#include <QShortcut>
#include <QTimer>
#include <QWidget>
#include <cstdio>
#include <functional>
#include <stdexcept>

using Object = QJsonObject;
using Array = QJsonArray;
using Action = std::function<void()>;

static QString str(const Object &o, const char *key) {
    return o[key].toString();
}
static QFont fontFor(int px, int weight = 400, const QString &family = "Inter") {
    QFont f(family);
    f.setPixelSize(px);
    f.setWeight(QFont::Weight(weight));
    return f;
}
static QPixmap logo(int size) {
    QPixmap mark(size, size);
    mark.fill(Qt::transparent);
    QPainter p(&mark);
    p.setRenderHint(QPainter::Antialiasing);
    p.scale(size / 64., size / 64.);
    p.setPen(Qt::NoPen);
    p.setBrush(QColor("#117565"));
    p.drawRoundedRect(QRectF(0, 0, 64, 64), 15, 15);
    p.setPen(QPen(QColor("#ecfffa"), 4., Qt::SolidLine, Qt::RoundCap, Qt::RoundJoin));
    p.drawPolyline(QPolygonF{{15, 23}, {32, 13}, {49, 23}, {15, 41}, {32, 51}, {49, 41}});
    p.drawLine(15, 23, 15, 41);
    p.setPen(Qt::NoPen);
    p.setBrush(QColor("#b2f6d7"));
    p.drawEllipse(QPointF(49, 41), 4.7, 4.7);
    return mark;
}
struct Colors {
    QString page, bar, card, text, body, muted, line, accent, tint, hover, strong;
};
static const Colors day{"#f7f8f6", "#ffffff", "#ffffff", "#162f32", "#3d5053", "#576e70",
                        "#d9e3df", "#096956", "#e2f2eb", "#edf5f1", "#173e36"};
static const Colors night{"#111e22", "#17272c", "#192c31", "#eef7f3", "#cedddc", "#a3bdb9",
                          "#324b4d", "#84e1bf", "#23473f", "#1b3938", "#c2f6dc"};

static QColor edgeColor(QString css, bool dark) {
    if (css.contains("sg-on"))
        return QColor(dark ? "#ff9699" : "#c13944");
    static QStringList light = {"#077c69", "#6650b3", "#b1560f", "#2770b4"};
    static QStringList dim = {"#69d6af", "#bcabff", "#fbb878", "#93caff"};
    int axis = css.section("sg-a", 1).left(1).toInt();
    return QColor((dark ? dim : light).value(axis));
}

// Use the coordinates and traces in the tutorial's state-space results.
class Graph final : public QWidget {
    Object data;
    Colors c;
    bool dark;

public:
    Graph(Object data, Colors c, bool dark) : data(data), c(c), dark(dark) {
        setSizePolicy(QSizePolicy::Expanding, QSizePolicy::Fixed);
        setFixedHeight(str(data, "height").toInt() + 12);
        setAccessibleName(str(data, "system") + " " + str(data, "counts"));
    }
    void paintEvent(QPaintEvent *) override {
        QPainter p(this);
        p.setRenderHint(QPainter::Antialiasing);
        double w = str(data, "width").toDouble(), h = str(data, "height").toDouble();
        if (w <= 0 || h <= 0)
            return;
        double scale = qMin(1., width() / w);
        p.translate((width() - w * scale) / 2., (height() - h * scale) / 2.);
        p.scale(scale, scale);
        for (auto raw : data["edges"].toArray()) {
            auto edge = raw.toObject();
            auto parts = str(edge, "d").remove('M').remove('Q').split(' ', Qt::SkipEmptyParts);
            if (parts.size() != 6)
                continue;
            QPointF start(parts[0].toDouble(), parts[1].toDouble());
            QPointF cp(parts[2].toDouble(), parts[3].toDouble());
            QPointF end(parts[4].toDouble(), parts[5].toDouble());
            auto color = edgeColor(str(edge, "cls"), dark);
            QPainterPath path(start);
            path.quadTo(cp, end);
            p.setPen(QPen(color, 2.1));
            p.setBrush(Qt::NoBrush);
            p.drawPath(path);
            p.save();
            p.translate(end);
            p.rotate(-QLineF(cp, end).angle());
            p.setBrush(color);
            p.drawPolygon(QPolygonF{{0, 0}, {-6, -3}, {-6, 3}});
            p.restore();
        }
        p.setFont(fontFor(13, 600));
        for (auto raw : data["nodes"].toArray()) {
            auto n = raw.toObject();
            auto css = str(n, "cls");
            QPointF pt(str(n, "x").toDouble(), str(n, "y").toDouble());
            p.setPen(QPen(css.contains("sg-on") ? edgeColor(css, dark) : QColor(c.accent),
                          css.contains("sg-init") ? 3 : 1.5));
            p.setBrush(QColor(css.contains("sg-init") ? c.tint : c.card));
            p.drawEllipse(pt, 19, 19);
            p.setPen(QColor(c.text));
            p.drawText(QRectF(pt.x() - 19, pt.y() - 19, 38, 38), Qt::AlignCenter, str(n, "label"));
        }
    }
};

class DocumentWidgets : public QWidget {
protected:
    virtual void open(const QString &href) = 0;
    QHash<QString, QWidget *> fragments;
    Colors c = day;
    int zoom = 0;
    bool dark = false;

    QPushButton *button(QString title, QString hint, Action action, QString style = "tool") {
        auto b = new QPushButton(title);
        b->setObjectName(style);
        b->setAccessibleName(hint);
        b->setToolTip(hint);
        b->setCursor(Qt::PointingHandCursor);
        b->setAutoDefault(false);
        b->setFont(fontFor(14, 600));
        connect(b, &QPushButton::clicked, this, [action] { action(); });
        return b;
    }
    void key(QKeySequence shortcut, Action action) {
        auto k = new QShortcut(shortcut, this);
        connect(k, &QShortcut::activated, this, [action] { action(); });
    }
    QLabel *label(QString t, int size, QString color, int weight = 400, bool serif = false,
                  bool rich = false) {
        auto l = new QLabel;
        l->setFont(fontFor(size, weight, serif ? "Noto Serif" : "Inter"));
        l->setStyleSheet("color:" + color + ";background:transparent;border:none;");
        l->setWordWrap(true);
        l->setTextFormat(rich ? Qt::RichText : Qt::PlainText);
        l->setText(t);
        l->setSizePolicy(QSizePolicy::Ignored, QSizePolicy::Minimum);
        l->setTextInteractionFlags(Qt::TextSelectableByMouse | Qt::LinksAccessibleByMouse |
                                   Qt::LinksAccessibleByKeyboard);
        l->setFocusPolicy(rich && t.contains("<a ") ? Qt::StrongFocus : Qt::NoFocus);
        if (rich)
            connect(l, &QLabel::linkActivated, this, [this](QString href) { open(href); });
        return l;
    }
    void fixedLabel(QLabel *label, int width) {
        label->setWordWrap(false);
        label->setSizePolicy(QSizePolicy::Fixed, QSizePolicy::Preferred);
        label->setFixedWidth(width);
    }
    QString styled(Array runs) {
        QString result;
        for (auto run : runs) {
            auto t = run.toObject()["text"].toString().toHtmlEscaped();
            auto k = run.toObject()["kind"].toString();
            if (k == "code")
                t = "<span style='background-color:" + c.tint + "; color:" + c.strong +
                    "; font-family:Fira Code;'>" + t + "</span>";
            else if (k == "strong")
                t = "<b>" + t + "</b>";
            else if (k == "em")
                t = "<i>" + t + "</i>";
            else if (k == "link")
                t = "<a style='color:" + c.accent + "' href=\"" +
                    run.toObject()["href"].toString().toHtmlEscaped() + "\">" + t + "</a>";
            result += t;
        }
        return "<p style='line-height:142%;margin:0'>" + result + "</p>";
    }
    QLabel *paragraph(QJsonValue runs, int px = 17, int weight = 400) {
        return label(styled(runs.toArray()), px + zoom, c.body, weight, false, true);
    }
    void code(QVBoxLayout *box, Object block) {
        auto panel = new QFrame;
        panel->setObjectName("code");
        panel->setStyleSheet(
            "QFrame#code{background:#152e33; border-radius:11px;}"
            "QPlainTextEdit{border:none; background:#152e33; color:#e4f6ed; "
            "selection-background-color:#37645d;}"
            "QPushButton{background:#26494d;color:#c3efdf;padding:5px 12px;}"
            "QPushButton:hover{background:#33605f;}"
            "QScrollBar:horizontal{height:9px; background:#152e33;}"
            "QScrollBar::handle:horizontal{background:#446968; min-width:24px; border-radius:4px;}"
            "QScrollBar::add-line:horizontal,QScrollBar::sub-line:horizontal{width:0;}"
            "QScrollBar::add-page:horizontal,QScrollBar::sub-page:horizontal{background:transparent;}");
        auto body = new QVBoxLayout(panel);
        body->setContentsMargins(17, 12, 17, 13);
        auto top = new QHBoxLayout;
        top->addWidget(label(str(block, "lang").toUpper(), 12, "#8edcbc", 650), 1);
        auto text = str(block, "text");
        auto copy =
            button("Copy", "Copy example", [text] { QApplication::clipboard()->setText(text); }, "copy");
        connect(copy, &QPushButton::clicked, copy, [copy] {
            copy->setText("Copied");
            QTimer::singleShot(1400, copy, [copy] { copy->setText("Copy"); });
        });
        top->addWidget(copy);
        body->addLayout(top);
        auto editor = new QPlainTextEdit(text);
        editor->setSizePolicy(QSizePolicy::Ignored, QSizePolicy::Fixed);
        editor->setAccessibleName(str(block, "lang") + " example");
        editor->setReadOnly(true);
        editor->setLineWrapMode(QPlainTextEdit::NoWrap);
        editor->setFont(fontFor(13 + zoom, 400, "Fira Code"));
        editor->setFixedHeight(qMin(22, editor->blockCount()) * editor->fontMetrics().lineSpacing() + 32);
        body->addWidget(editor);
        panel->setFixedHeight(editor->height() + 67);
        box->addWidget(panel);
    }
    void graph(QVBoxLayout *box, Object b) {
        box->addWidget(label(str(b, "system") + "   ·   " + str(b, "counts"), 15 + zoom, c.accent, 630));
        box->addWidget(new Graph(b, c, dark));
        QStringList legend;
        for (auto raw : b["legend"].toArray()) {
            auto item = raw.toObject();
            legend << "<span style='color:" + edgeColor(str(item, "cls"), dark).name() + "'>●&nbsp;" +
                          str(item, "name").toHtmlEscaped() + "</span>";
        }
        box->addWidget(label(legend.join("&nbsp;&nbsp;&nbsp; "), 14 + zoom, c.text, 590, false, true));
        box->addWidget(label(str(b, "axes"), 14 + zoom, c.muted));
        for (auto raw : b["verdicts"].toArray()) {
            auto v = raw.toObject();
            QString result = str(v, "property") + "    " + str(v, "formula") + "   ·   " + str(v, "verdict") +
                             "   ·   " + str(v, "note");
            if (!str(v, "steps").isEmpty())
                result += "\n" + str(v, "steps");
            box->addWidget(label(result, 15 + zoom, c.body, 550));
        }
    }
    void releases(QVBoxLayout *box, Array versions) {
        for (auto raw : versions) {
            auto v = raw.toObject();
            box->addWidget(label(str(v, "version") + "     " + str(v, "date"), 20 + zoom, c.text, 670));
            for (auto key : {"pages_added", "pages_changed", "pages_removed", "added_packages",
                             "changed_packages", "removed_packages"}) {
                QStringList names;
                for (auto row : v[key].toArray()) {
                    names << row.toObject()[QString(key).startsWith("pages") ? "title" : "name"].toString();
                }
                if (names.isEmpty())
                    continue;
                auto title = QString(key).replace('_', ' ');
                title[0] = title[0].toUpper();
                box->addWidget(label(title, 14 + zoom, c.accent, 630));
                box->addWidget(label(names.join("  ·  "), 15 + zoom, c.body));
            }
        }
    }
    void table(QVBoxLayout *box, Object b) {
        auto grid = new QGridLayout;
        grid->setSpacing(1);
        auto rows = b["rows"].toArray();
        rows.prepend(b["head"]);
        for (int i = 0; i < rows.size(); i++) {
            auto row = rows[i].toArray();
            for (int j = 0; j < row.size(); j++) {
                auto cell = paragraph(row[j], 14, i ? 400 : 690);
                cell->setAlignment(Qt::AlignTop | Qt::AlignLeft);
                cell->setStyleSheet("padding:9px;color:" + c.body + ";background:" + (i ? c.card : c.tint) +
                                    ";");
                grid->setColumnStretch(j, (row.size() == 2 && j == 1) ? 3 : 1);
                grid->addWidget(cell, i, j);
            }
        }
        box->addLayout(grid);
    }
    void block(QVBoxLayout *box, Object b) {
        QString kind = str(b, "kind");
        if (kind == "heading") {
            box->addSpacing(13);
            auto heading =
                label(str(b, "text"), (b["level"].toInt() == 2 ? 24 : 20) + zoom, c.text, 680, true);
            box->addWidget(heading);
            fragments.insert(str(b, "id"), heading);
        } else if (kind == "para")
            box->addWidget(paragraph(b["runs"]));
        else if (kind == "code")
            code(box, b);
        else if (kind == "list") {
            int n = 0;
            for (auto item : b["items"].toArray()) {
                auto row = new QHBoxLayout;
                auto prefix =
                    label(b["ordered"].toBool() ? QString::number(++n) + "." : "•", 17 + zoom, c.accent, 640);
                fixedLabel(prefix, 26);
                prefix->setAlignment(Qt::AlignTop | Qt::AlignRight);
                row->addWidget(prefix);
                row->addWidget(paragraph(item), 1);
                box->addLayout(row);
            }
        } else if (kind == "quote") {
            for (auto para : b["paras"].toArray()) {
                auto l = paragraph(para, 16);
                l->setStyleSheet("color:" + c.strong + ";background:" + c.tint +
                                 "; padding:16px; border-left:3px solid " + c.accent + ";");
                box->addWidget(l);
            }
        } else if (kind == "table")
            table(box, b);
        else if (kind == "graph")
            graph(box, b);
        else if (kind == "runner") {
            box->addWidget(label(str(b, "system") + "   ·   Recorded results", 16 + zoom, c.accent, 670));
            for (auto scenario : b["scenarios"].toArray())
                box->addWidget(label(scenario.toObject()["name"].toString() + "   ·   " +
                                         scenario.toObject()["expected"].toString(),
                                     15 + zoom, c.body));
        } else if (kind == "releases")
            releases(box, b["releases"].toArray());
        else
            throw std::runtime_error("Unhandled tutorial block");
    }
};
