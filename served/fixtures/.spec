spec 0.3

version = 2;

Project project {
    name: "entaxis-ui-http-fixtures";
    sources: [
        "../entaxis-ui-http.spec",
        "../entaxis-ui-http-web.spec",
        "shelf.spec",
        "shelf-desk.spec",
        "../../build/catalog/specs/domains/agentic/agentic.spec",
        "../../build/catalog/specs/std/artifact.spec",
        "../../build/catalog/specs/std/brand.spec",
        "../../build/catalog/specs/domains/browser-app.spec",
        "../../build/catalog/specs/domains/browser-app/agreement.spec",
        "../../build/catalog/specs/domains/browser-app/library.spec",
        "../../build/catalog/specs/std/cloud.spec",
        "../../build/catalog/specs/std/code.spec",
        "../../build/catalog/specs/pillars/computer-science.spec",
        "../../build/catalog/specs/pillars/computer-science/caches-logs.spec",
        "../../build/catalog/specs/pillars/computer-science/computability.spec",
        "../../build/catalog/specs/pillars/computer-science/computation.spec",
        "../../build/catalog/specs/pillars/computer-science/contracts.spec",
        "../../build/catalog/specs/pillars/computer-science/maps.spec",
        "../../build/catalog/specs/pillars/computer-science/programs.spec",
        "../../build/catalog/specs/pillars/computer-science/protocols.spec",
        "../../build/catalog/specs/pillars/computer-science/representations.spec",
        "../../build/catalog/specs/pillars/computer-science/sequences.spec",
        "../../build/catalog/specs/domains/database.spec",
        "../../build/catalog/specs/pillars/economics.spec",
        "../../build/catalog/specs/domains/governance.spec",
        "../../build/catalog/specs/std/html.spec",
        "../../build/catalog/specs/domains/http.spec",
        "../../build/catalog/specs/pillars/information.spec",
        "../../build/catalog/specs/std/isic.spec",
        "../../build/catalog/specs/pillars/linguistics.spec",
        "../../build/catalog/specs/pillars/logic.spec",
        "../../build/catalog/specs/pillars/math.spec",
        "../../build/catalog/specs/std/os.spec",
        "../../build/catalog/specs/pillars/philosophy.spec",
        "../../build/catalog/specs/std/runtime.spec",
        "../../build/catalog/specs/std/rust.spec",
        "../../build/catalog/specs/pillars/social-science.spec",
        "../../build/catalog/specs/domains/software-delivery.spec",
        "../../build/catalog/specs/domains/software-engineering.spec",
        "../../build/catalog/specs/pillars/systems-theory.spec",
        "../../build/catalog/specs/pillars/systems-theory/contracts.spec",
        "../../build/catalog/specs/pillars/systems-theory/control.spec",
        "../../build/catalog/specs/pillars/systems-theory/dynamics.spec",
        "../../build/catalog/specs/pillars/systems-theory/flows.spec",
        "../../build/catalog/specs/pillars/systems-theory/junctions.spec",
        "../../build/catalog/specs/pillars/systems-theory/process.spec",
        "../../build/catalog/specs/pillars/systems-theory/stocks.spec",
        "../../build/catalog/specs/std/theme.spec",
        "../../build/catalog/specs/domains/topology.spec",
        "../../build/catalog/specs/domains/ux.spec",
        "../../build/catalog/specs/domains/ux/design-evaluation.spec",
        "../../build/catalog/specs/domains/ux/human-factors.spec",
        "../../build/catalog/specs/domains/ux/interfaces.spec",
        "../../build/catalog/specs/domains/views-kit.spec",
        "../../build/catalog/specs/std/web-formats.spec",
    ];
}

Build shelfService {
    sources: ["shelf.spec", "api.spec"];
}
