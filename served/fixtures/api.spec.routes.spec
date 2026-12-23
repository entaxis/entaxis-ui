spec 0.3

// The routes the shelf is served at (Spec docs/routes.md).

Route connectFire {
    method: HttpMethod.POST;
    path: "/visits";
    target: "fire shelf::Shelf.connect";
}

Route reserveFire {
    method: HttpMethod.POST;
    path: "/books/{in.book}/loans";
    target: "fire shelf::Shelf.reserve";
    status: {ok: 201, reserved: 409};
    header: {member: "X-Member"};
    body: {days: "for-days"};
}

Route loansAsk {
    method: HttpMethod.GET;
    path: "/loans";
    target: "ask shelf::Shelf.loans";
}
