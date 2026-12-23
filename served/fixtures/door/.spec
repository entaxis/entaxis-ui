spec 0.3

version = 2;

Project project {
    name: "entaxis-ui-http-door";
    sources: [
        "../../entaxis-ui-http.spec",
        "../shelf.spec",
        "shelf-bindings.spec",
        "shelf-service.spec",
    ];
}

// The service of the browser test, a module for entaxis-host-run.
Build door {
    sources: ["../../entaxis-ui-http.spec", "../shelf.spec", "shelf-service.spec"];
    out: "build/module";
    languages: [Language.Cir];
}
