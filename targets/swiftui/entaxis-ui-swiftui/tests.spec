part entaxis-ui-swiftui;

/// Native fixtures use the same semantic values as the chapter and lending tests.
fn eui_swift_tests() -> String {
    text! """
        import XCTest
        @testable import EntaxisUI

        private actor Library: Host {
            var requests: [String] = []
            var drop: Bool
            var attempts: [String] = []
            init(drop: Bool = true) { self.drop = drop }
            func offer() async throws -> Offer {
                Offer(book: "state", available: requests.isEmpty ? "available" : "unavailable",
                      message: requests.isEmpty ? "One copy is available." : "You borrowed this book.",
                      label: "Borrow", action: "borrow", revision: requests.count, enabled: requests.isEmpty)
            }
            func borrow(_ item: Submission) async throws {
                attempts.append(item.request)
                guard requests.isEmpty && item.revision == 0 else { throw Failure.invalid }
                requests.append(item.request)
                throw Failure.invalid
            }
            func receipt(_ request: String) async throws -> Receipt {
                if drop { drop = false; throw Failure.invalid }
                let mine = requests.contains(request)
                let view = try await offer()
                if mine || requests.isEmpty { return Receipt(committed: mine, offer: view) }
                return Receipt(committed: false,
                               offer: Offer(book: "state", available: "unavailable",
                                            message: "Another reader borrowed this book.",
                                            label: "Borrow", action: "borrow", revision: 1, enabled: false))
            }
            func count() -> Int { requests.count }
            func calls() -> Int { attempts.count }
        }
        final class TutorialTests: XCTestCase {
            func testChapter() throws {
                let card = try Input.read()
                XCTAssertEqual(card.id, "what-is-entaxis")
                XCTAssertEqual(card.name, "What entaxis is")
                XCTAssertEqual(card.runs.map { $0.text }, ["01", "What entaxis is",
                    "Entaxis is a language for describing systems so that the description can be checked, run and realized.",
                    "4 min read"])
                XCTAssertEqual(card.action, "borrow")
            }
            @MainActor func testUnknownOutcome() async throws {
                let host = Library()
                let session = Session(input: try Input.read(), host: host)
                XCTAssertFalse(session.enabled)
                await session.run(submit: false)
                XCTAssertTrue(session.enabled)
                session.note = "keep"
                await session.run(submit: true)
                XCTAssertFalse(session.enabled)
                await session.run(submit: true)
                await session.run(submit: false)
                let count = await host.count()
                XCTAssertEqual(count, 1)
                XCTAssertEqual(session.note, "keep")
                XCTAssertEqual(session.message, "You borrowed this book.")
                let calls = await host.calls()
                XCTAssertEqual(calls, 1)
                session.dispose()
                XCTAssertEqual(session.note, "")
            }
            @MainActor func testStaleOffer() async throws {
                let host = Library(drop: false)
                let first = Session(input: try Input.read(), host: host)
                let second = Session(input: try Input.read(), host: host)
                await first.run(submit: false)
                await second.run(submit: false)
                XCTAssertTrue(first.enabled && second.enabled)
                await first.run(submit: true)
                await second.run(submit: true)
                let loans = await host.count()
                let calls = await host.calls()
                XCTAssertEqual(loans, 1)
                XCTAssertEqual(calls, 2)
                XCTAssertEqual(first.message, "You borrowed this book.")
                XCTAssertEqual(second.message, "Another reader borrowed this book.")
                XCTAssertFalse(first.enabled || second.enabled)
            }
        }
        """
}
