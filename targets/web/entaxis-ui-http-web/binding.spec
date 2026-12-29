spec 0.3

part entaxis-ui-http-web;

/// Bind the catalog's session function. Keep failures on the requesting screen and
/// discard the entire session on a challenge, including an expired query response.
fn http_app_binding() -> String;
