/// The local Studio queue invokes one installed Web observer in the application directory. The
/// request names no file, executable, network destination or browser selector.
package entaxis-ui-browser;
layer world;

/// Real keyboard evidence for the current publication.
domain verification;

/// Keep the request a single argument and the result a single structured observation.
#[domain(verification)]
system Verify {
    params {
        request: String;
    }

    state {
        report: String;
    }

    observe {
        run: ["entaxis-ui-browser", "verify", "${params.request}"];
        outputs: {report: "trim(result.stdout)"};
    }
}
