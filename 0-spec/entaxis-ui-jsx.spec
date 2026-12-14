/// The JSX vocabulary used by the portable page and component profiles. The host owns the syntax,
/// attribute types, name resolution and expression checks. Targets receive data only.
package entaxis-ui-jsx;

/// All visible nodes have a stable identity. A repeated node also supplies an instance key.
element portable {
    abstract: true;
    attributes: {
        id: "string",
        role: "string",
        control: "string",
        variant: "string",
        key: "string",
        label: "string",
        layout: "string",
    };
}

/// Ordered content with a vertical reading direction.
element Column {
    extends: "portable";
    attributes: {width: "string", gap: "string", padding: "string"};
}

/// A horizontal region whose frame can withhold tracks on compact displays.
element Row {
    extends: "portable";
}

/// Ordered children sharing the columns of the current frame.
element Grid {
    extends: "portable";
}

/// Literal and bound text runs in reading order.
element Text {
    extends: "portable";
}

/// A registered route in a definition or an already resolved local page link.
element Link {
    extends: "portable";
    attributes: {route: "string", argument: "string", href: "string"};
}

/// A leaf the application supplies for a named capability.
element Host {
    extends: "portable";
    attributes: {name: "string", href: "string", text: "string"};
}

/// A previously checked subtree supplied by the application, such as a syntax example.
element Include {
    attributes: {name: "string", key: "string"};
}
