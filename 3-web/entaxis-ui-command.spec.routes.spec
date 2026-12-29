spec 0.3

CliArgument cli1arg1 {
    field: "action";
    positional: 1;
}

CliArgument cli1arg2 {
    field: "index";
    positional: 2;
}

CliArgument cli1arg3 {
    field: "system";
    positional: 3;
}

CliArgument cli1arg4 {
    field: "scenario";
    positional: 4;
}

CliArgument cli1arg5 {
    field: "ui";
    positional: 5;
}

CliArgument cli1arg6 {
    field: "no_open";
    positional: 6;
}

CliArgument cli1arg7 {
    field: "port";
    positional: 7;
}

CliArgument cli1arg8 {
    field: "output";
    positional: 8;
}

CliArgument cli1arg9 {
    field: "parameters";
    positional: 9;
}

CliArgument cli1arg10 {
    field: "objective";
    positional: 10;
}

CliArgument cli1arg11 {
    field: "depth";
    positional: 11;
}

CliArgument cli1arg12 {
    field: "walks";
    positional: 12;
}

CliArgument cli1arg13 {
    field: "manifest";
    stdin: true;
    line: true;
}

CliBinding cli1 {
    commandSystem: "entaxis-ui-command::Commands";
    operation: "plan";
    program: "entaxis-ui-host";
    path: ["plan"];
    args: [cli1arg1, cli1arg2, cli1arg3, cli1arg4, cli1arg5, cli1arg6, cli1arg7, cli1arg8, cli1arg9, cli1arg10, cli1arg11, cli1arg12, cli1arg13];
    exit: {"ok": 0, "guard": 2};
}

CliArgument cli2arg1 {
    field: "exists";
    positional: 1;
}

CliArgument cli2arg2 {
    field: "directory";
    positional: 2;
}

CliArgument cli2arg3 {
    field: "receipt";
    positional: 3;
}

CliArgument cli2arg4 {
    field: "regular";
    positional: 4;
}

CliArgument cli2arg5 {
    field: "matches";
    positional: 5;
}

CliBinding cli2 {
    commandSystem: "entaxis-ui-command::Commands";
    operation: "publish";
    program: "entaxis-ui-host";
    path: ["publish"];
    args: [cli2arg1, cli2arg2, cli2arg3, cli2arg4, cli2arg5];
    exit: {"ok": 0, "guard": 2};
}
