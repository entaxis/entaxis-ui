part entaxis-ui-swiftui;

/// The manifest is emitted only as a build product.
fn eui_swift_manifest() -> String {
    text! """
        // swift-tools-version: 5.9
        import PackageDescription
        let package = Package(name: "EntaxisUI", platforms: [.macOS(.v14)],
            products: [.library(name: "EntaxisUI", targets: ["EntaxisUI"]),
                       .executable(name: "EntaxisTutorial", targets: ["EntaxisTutorial"])],
            targets: [.target(name: "EntaxisUI"),
                      .executableTarget(name: "EntaxisTutorial", dependencies: ["EntaxisUI"]),
                      .testTarget(name: "EntaxisUITests", dependencies: ["EntaxisUI"])])
        """
}

/// The application injects its endpoint and bearer at launch.
fn eui_swift_app() -> String {
    text! """
        import SwiftUI
        import Foundation
        import EntaxisUI

        @main struct EntaxisTutorialApp: App {
            var body: some Scene {
                WindowGroup {
                    if let endpoint = ProcessInfo.processInfo.environment["LIBRARY_URL"],
                       let base = URL(string: endpoint),
                       let tutorial = try? TutorialView(base: base, credential: {
                           guard let token = ProcessInfo.processInfo.environment["LIBRARY_BEARER"],
                                 !token.isEmpty else { throw URLError(.userAuthenticationRequired) }
                           return token
                       }) {
                        tutorial.frame(minWidth: 320, minHeight: 420)
                    } else {
                        Text("Provide a library session before opening the tutorial.")
                    }
                }
            }
        }
        """
}

/// Portable projections determine the content, route and action. SwiftUI owns widgets and metrics.
fn eui_swift_template() -> String {
    text! """
        import Foundation
        import SwiftUI

        struct Run: Decodable, Identifiable {
            let id, role, text: String
            var font: Font {
                switch role {
                case "label": return .caption.monospacedDigit()
                case "title": return .title2.bold()
                case "secondary": return .subheadline
                default: return .body
                }
            }
        }

        struct Input: Decodable {
            let id, name, detail, book, label, action: String
            let runs: [Run]
            static func read() throws -> Input {
                guard let data = Data(base64Encoded: "__INPUT__") else { throw Failure.invalid }
                return try JSONDecoder().decode(Input.self, from: data)
            }
        }

        enum Failure: Error { case invalid, unauthorized }
        struct Offer: Decodable {
            let book, available, message, label, action: String
            let revision: Int
            let enabled: Bool
        }
        struct Receipt: Decodable {
            let committed: Bool
            let offer: Offer
        }
        struct Submission: Encodable {
            let book: String
            let revision: Int
            let request: String
        }
        protocol Host {
            func offer() async throws -> Offer
            func borrow(_ item: Submission) async throws
            func receipt(_ request: String) async throws -> Receipt
        }

        // Credentials are read from the application session. Never follow a redirect with them.
        final class NoRedirect: NSObject, URLSessionTaskDelegate {
            func urlSession(_ session: URLSession, task: URLSessionTask,
                            willPerformHTTPRedirection response: HTTPURLResponse,
                            newRequest request: URLRequest,
                            completionHandler: @escaping (URLRequest?) -> Void) {
                completionHandler(nil)
            }
        }
        struct HTTPHost: Host {
            let base: URL
            let credential: () throws -> String
            private let client = URLSession(configuration: .ephemeral, delegate: NoRedirect(), delegateQueue: nil)
            init(base: URL, credential: @escaping () throws -> String) throws {
                guard base.host != nil, base.user == nil, base.password == nil,
                      base.scheme == "https" || (base.scheme == "http" && base.host == "127.0.0.1")
                    else { throw Failure.invalid }
                self.base = base
                self.credential = credential
            }
            func call(_ route: String, data: Data? = nil) async throws -> Data {
                var request = URLRequest(url: base.appendingPathComponent(route), cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 8)
                request.setValue("Bearer " + (try credential()), forHTTPHeaderField: "Authorization")
                if let data {
                    request.httpMethod = "POST"
                    request.httpBody = data
                    request.setValue("application/json", forHTTPHeaderField: "Content-Type")
                }
                let (body, response) = try await client.data(for: request)
                guard let r = response as? HTTPURLResponse, (200..<300).contains(r.statusCode)
                    else { throw Failure.invalid }
                return body
            }
            func offer() async throws -> Offer {
                try JSONDecoder().decode(Offer.self, from: await call("offer"))
            }
            func borrow(_ item: Submission) async throws {
                _ = try await call("borrow", data: JSONEncoder().encode(item))
            }
            func receipt(_ request: String) async throws -> Receipt {
                try JSONDecoder().decode(Receipt.self, from: await call("receipts/" + request))
            }
        }

        @MainActor final class Session: ObservableObject {
            let input: Input
            let host: any Host
            @Published private(set) var current: Offer?
            @Published private(set) var pending = false
            @Published private(set) var message = "Refresh to check the current status."
            @Published var note = ""
            private var generation = 0
            private var unresolved: String?
            private var revision = 0
            init(input: Input, host: any Host) { self.input = input; self.host = host }
            var enabled: Bool {
                !pending && unresolved == nil && current?.available == "available" && current?.enabled == true
            }
            func dispose() {
                generation += 1
                current = nil
                pending = false
                note = ""
            }
            func run(submit: Bool) async {
                guard !pending, !submit || enabled else { return }
                let live = generation
                pending = true
                defer { if generation == live { pending = false } }
                if submit {
                    let key = UUID().uuidString
                    unresolved = key
                    message = "Requesting the book…"
                    let data = Submission(book: input.book, revision: revision, request: key)
                    // Both a conflict and a missing acknowledgement need the host's public state.
                    try? await host.borrow(data)
                }
                guard live == generation else { return }
                do {
                    let offer: Offer
                    if let key = unresolved {
                        offer = try await host.receipt(key).offer
                    } else {
                        offer = try await host.offer()
                    }
                    guard live == generation else { return }
                    guard offer.book == input.book, offer.action == input.action,
                          !offer.label.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty,
                          offer.revision >= revision,
                          ["available", "unavailable"].contains(offer.available),
                          offer.enabled == (offer.available == "available") else { throw Failure.invalid }
                    unresolved = nil
                    revision = offer.revision
                    current = offer
                    message = offer.message
                } catch {
                    guard live == generation else { return }
                    current = nil
                    message = "Refresh to check the current status."
                }
            }
        }

        @MainActor public struct TutorialView: View {
            @StateObject private var session: Session
            public init(base: URL, credential: @escaping () throws -> String) throws {
                let input = try Input.read()
                let host = try HTTPHost(base: base, credential: credential)
                _session = StateObject(wrappedValue: Session(input: input, host: host))
            }
            public var body: some View {
                let chapter = session.input
                NavigationStack {
                    ScrollView {
                        VStack(alignment: .leading, spacing: 16) {
                            NavigationLink(value: chapter.id) {
                                VStack(alignment: .leading, spacing: 8) {
                                    ForEach(chapter.runs) { run in
                                        Text(verbatim: run.text).font(run.font)
                                            .fixedSize(horizontal: false, vertical: true)
                                    }
                                }.frame(maxWidth: .infinity, alignment: .leading).padding()
                            }
                            .accessibilityLabel(Text(verbatim: chapter.name))
                            .accessibilityHint(Text(verbatim: chapter.runs.filter { $0.role != "title" }.map { $0.text }.joined(separator: ". ")))
                            .accessibilityIdentifier("open")
                            Button(session.current?.label ?? chapter.label) {
                                Task { await session.run(submit: true) }
                            }.disabled(!session.enabled).accessibilityIdentifier("borrow")
                            Text(verbatim: session.message).accessibilityIdentifier("status")
                            Button("Refresh") { Task { await session.run(submit: false) } }
                                .disabled(session.pending)
                            TextField("Private note", text: $session.note)
                        }.padding()
                    }
                    .navigationDestination(for: String.self) { id in
                        if id == chapter.id {
                            ScrollView { Text(verbatim: chapter.detail).padding() }
                                .navigationTitle(chapter.name)
                        }
                    }
                }
                .task { await session.run(submit: false) }
                .onDisappear { session.dispose() }
            }
        }
        """
}
