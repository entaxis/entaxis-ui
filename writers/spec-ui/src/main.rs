use std::io::{Read, Write};
use std::process::ExitCode;

fn main() -> ExitCode {
    let mut text = String::new();
    if let Err(e) = std::io::stdin().read_to_string(&mut text) {
        eprintln!("spec-ui: cannot read the request: {e}");
        return ExitCode::FAILURE;
    }
    match spec_ui::serve(&text) {
        Ok(answer) => {
            let mut out = std::io::stdout().lock();
            if let Err(e) = out.write_all(answer.as_bytes()).and_then(|()| out.flush()) {
                eprintln!("spec-ui: cannot write the answer: {e}");
                return ExitCode::FAILURE;
            }
            ExitCode::SUCCESS
        }
        Err(e) => {
            eprintln!("spec-ui: {}: {e}", e.code());
            ExitCode::FAILURE
        }
    }
}
