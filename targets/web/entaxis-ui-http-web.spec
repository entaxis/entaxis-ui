spec 0.3

/// Direct HTTP for served browser applications. The catalog owns the page renderer. This opt-in
/// target supplies its session function and projects no service state.
package entaxis-ui-http-web;
use entaxis-ui-http, browser-app;

/// `http_app_uses` reads the world: its body is in the world file, its value open (F20).
fn http_app_uses(app: String, opening: String) -> List<entaxis-ui-http::HttpUse>;

/// `http_app_bindings` reads the world: its body is in the world file, its value open (F20).
fn http_app_bindings(placement: String, names: List<String>) -> List<entaxis-ui-http::HttpBinding>;

/// `http_app_session` reads the world: its body is in the world file, its value open (F20).
fn http_app_session(app: String) -> entaxis-ui-http::HttpSession;

/// `http_session_record` reads the world: its body is in the world file, its value open (F20).
fn http_session_record(t: String, optional: Bool) -> Map<String, String>;

/// `http_app_session_problems` reads the world: its body is in the world file, its value open (F20).
fn http_app_session_problems(app: String) -> List<String>;

/// `http_app_problems` reads the world: its body is in the world file, its value open (F20).
fn http_app_problems(app: String, opening: String) -> List<String>;

/// `http_app_script` reads the world: its body is in the world file, its value open (F20).
fn http_app_script(app: String, opening: String) -> String;

/// Decl-free variant: uses an application declaration value already held by the caller (body in world file).
fn http_app_uses_from(app_decl: Any, opening: String) -> List<entaxis-ui-http::HttpUse>;

/// Decl-free session shape from an application declaration value (body in world file).
fn http_app_session_from(app_decl: Any) -> entaxis-ui-http::HttpSession;

/// Decl-free session checks from an application declaration value (body in world file).
fn http_app_session_problems_from(app_decl: Any) -> List<String>;
