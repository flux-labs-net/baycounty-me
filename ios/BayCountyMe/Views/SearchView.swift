import SwiftUI
import BayCountyKit

/// Civic Ledger Ask & Search hub: instant offline-capable verified answers for common resident questions,
/// live `/api/v1/search` across every record, and full AI Q&A on `/ask`.
struct SearchView: View {
    @Environment(AppStore.self) private var store
    @AppStorage("taxDistrict") private var savedDistrict = ""
    @State private var query = ""
    @State private var results: [SearchResult] = []
    @State private var searching = false
    @State private var error: String?
    @State private var selectedTopic: AskTopic = .tax

    private enum AskTopic: String, CaseIterable, Identifiable {
        case tax, beach, meeting, dining
        var id: String { rawValue }
        var question: String {
            switch self {
            case .tax: "Why did my tax bill change?"
            case .beach: "Is the beach safe today?"
            case .meeting: "When is my next local meeting?"
            case .dining: "Check a restaurant before I go"
            }
        }
        var symbol: String {
            switch self {
            case .tax: "percent"
            case .beach: "water.waves"
            case .meeting: "calendar"
            case .dining: "fork.knife"
            }
        }
        var tone: Color {
            switch self {
            case .tax: Brand.salmon
            case .beach: Brand.good
            case .meeting: Brand.navy
            case .dining: Brand.amber
            }
        }
    }

    private let suggestions = ["Millville", "Front Beach Road", "stormwater", "homestead", "Lynn Haven CRA", "FEMA debris"]

    private let browse: [(title: String, symbol: String, route: Route)] = [
        ("Glossary", "character.book.closed", .glossary),
        ("Every dataset", "square.grid.2x2", .explore),
        ("Companies", "building", .vendors),
        ("Accountability console", "checklist", .accountability),
        ("People", "person.3", .people),
        ("What's new", "sparkles", .updates),
        ("About Civic Ledger", "info.circle", .about),
    ]

    /// The site's Get Involved pages, opened in the in-app browser.
    private let takePart: [(title: String, detail: String, symbol: String, path: String)] = [
        ("Letters to officials", "What we asked, and what they said", "envelope.open", "/correspondence"),
        ("Request a record", "Write a public records request", "doc.badge.plus", "/records-request"),
        ("Email alerts", "Weekly updates for your government", "bell", "/alerts"),
    ]

    private var activePlaceLabel: String {
        store.home?.display ?? "Bay County, FL"
    }

    private func askWebURL(_ q: String? = nil) -> String {
        guard let q, !q.trimmingCharacters(in: .whitespaces).isEmpty,
              let encoded = q.trimmingCharacters(in: .whitespaces).addingPercentEncoding(withAllowedCharacters: .urlQueryAllowed) else {
            return "/ask"
        }
        return "/ask?q=\(encoded)"
    }

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 20) {
                headerBlock
                searchFieldCard

                let trimmed = query.trimmingCharacters(in: .whitespaces)
                if trimmed.count < 2 {
                    verifiedAnswerCard
                    starterGrid
                    askCard
                    tryChipsSection
                    browseSection
                    takePartSection
                } else {
                    askWebResultCTA(trimmed)
                    if let error {
                        ContentUnavailableView("Search isn't available", systemImage: "wifi.slash", description: Text(error))
                    } else if results.isEmpty && !searching {
                        ContentUnavailableView.search(text: query)
                    } else if !results.isEmpty {
                        resultsSection
                    }
                }
            }
            .padding(.horizontal, 16)
            .padding(.top, 12)
            .padding(.bottom, 108)
        }
        .background(Brand.canvas)
        .navigationTitle("Ask or search")
        .navigationBarTitleDisplayMode(.inline)
        .overlay { if searching && results.isEmpty { ProgressView() } }
        .task {
            await store.loadTax()
            await store.load(Outdoors.beachDatasets)
        }
        .task(id: query) { await run() }
    }

    // MARK: - Editorial Header & Input

    private var headerBlock: some View {
        VStack(alignment: .leading, spacing: 8) {
            HStack {
                Text("ASK CIVIC LEDGER")
                    .font(.system(size: 10.5, weight: .semibold, design: .monospaced))
                    .tracking(0.8)
                    .foregroundStyle(Brand.salmon)
                Spacer()
                CivicPill(text: "Verified Records", tone: Brand.good)
            }
            Text("Plain answers from public records.")
                .font(.system(size: 25, weight: .bold, design: .serif))
                .foregroundStyle(.primary)
            Text("Showing records for \(activePlaceLabel) · Tap a starter or search anything.")
                .font(.caption)
                .foregroundStyle(.secondary)
        }
    }

    private var searchFieldCard: some View {
        HStack(spacing: 10) {
            Image(systemName: "magnifyingglass")
                .font(.subheadline.weight(.semibold))
                .foregroundStyle(Brand.navy)
            TextField("Ask about taxes, beaches, meetings, streets...", text: $query)
                .font(.subheadline)
                .submitLabel(.search)
                .autocorrectionDisabled()
            if !query.isEmpty {
                Button { query = "" } label: {
                    Image(systemName: "xmark.circle.fill")
                        .font(.subheadline)
                        .foregroundStyle(.secondary)
                }
                .buttonStyle(.plain)
                .accessibilityLabel("Clear search")
            }
        }
        .padding(.horizontal, 14)
        .frame(minHeight: 46)
        .background(Brand.surface, in: RoundedRectangle(cornerRadius: 14, style: .continuous))
        .overlay {
            RoundedRectangle(cornerRadius: 14, style: .continuous)
                .strokeBorder(Brand.navy.opacity(0.75), lineWidth: 1.5)
        }
    }

    // MARK: - Instant Verified Answer Card

    private var verifiedAnswerCard: some View {
        VStack(alignment: .trailing, spacing: 10) {
            Text(selectedTopic.question)
                .font(.subheadline.weight(.semibold))
                .foregroundStyle(.white)
                .padding(.horizontal, 14)
                .padding(.vertical, 9)
                .background(Brand.navyFill, in: RoundedRectangle(cornerRadius: 14, style: .continuous))

            VStack(alignment: .leading, spacing: 12) {
                switch selectedTopic {
                case .tax: taxAnswerBody
                case .beach: beachAnswerBody
                case .meeting: meetingAnswerBody
                case .dining: diningAnswerBody
                }
            }
            .padding(16)
            .frame(maxWidth: .infinity, alignment: .leading)
            .background(Brand.surface, in: RoundedRectangle(cornerRadius: 16, style: .continuous))
            .overlay {
                RoundedRectangle(cornerRadius: 16, style: .continuous)
                    .strokeBorder(Brand.navy.opacity(0.7), lineWidth: 1.5)
            }
        }
    }

    @ViewBuilder private var taxAnswerBody: some View {
        if let m = store.taxModel,
           let d = m.districts.first(where: { $0.id == savedDistrict }) ?? m.districts.first {
            let e = TaxCalculator.estimate(model: m, district: d, value: HomeTiles.sampleValue, homestead: true)
            let change: Double? = e.trend.count >= 2 ? e.trend[e.trend.count - 1].total - e.trend[e.trend.count - 2].total : nil
            let top = e.byGroup.max { $0.amount < $1.amount }
            let topName = top.map { $0.group == "city" ? TaxCalculator.cityName(model: m, district: d) : m.groupName($0.group) } ?? "Schools"
            let topPct = top.map { e.total > 0 ? Int(($0.amount / e.total * 100).rounded()) : 0 } ?? 37

            HStack(spacing: 8) {
                CivicPill(text: d.label, tone: Brand.salmon)
                if let change, abs(change) >= 1 {
                    CivicPill(text: "\(change > 0 ? "Up" : "Down") \(Format.money(abs(change))) YoY",
                              tone: change > 0 ? Brand.salmon : Brand.good)
                }
            }

            Text("For a \(Format.compactMoney(HomeTiles.sampleValue)) homestead home in \(d.label), the estimated yearly property tax is **\(Format.money(e.total))** (\(Format.money((e.total / 12.0).rounded()))/mo). \(topName) receives the largest share at \(topPct)¢ per tax dollar.")
                .font(.subheadline)
                .foregroundStyle(.primary)
                .fixedSize(horizontal: false, vertical: true)

            let recent = Array(e.trend.suffix(5))
            if !recent.isEmpty {
                let maxV = max(recent.map(\.total).max() ?? 1, 1)
                HStack(alignment: .bottom, spacing: 6) {
                    ForEach(Array(recent.enumerated()), id: \.offset) { idx, yr in
                        let isLast = idx == recent.count - 1
                        VStack(spacing: 3) {
                            RoundedRectangle(cornerRadius: 3, style: .continuous)
                                .fill(isLast ? Brand.salmon : Brand.good.opacity(0.65))
                                .frame(height: max(10, CGFloat(yr.total / maxV) * 34))
                            Text(yr.fy.replacingOccurrences(of: "FY20", with: "'").replacingOccurrences(of: "FY", with: ""))
                                .font(.system(size: 9.5, weight: isLast ? .bold : .medium, design: .monospaced))
                                .foregroundStyle(isLast ? .primary : .secondary)
                        }
                        .frame(maxWidth: .infinity)
                    }
                }
                .padding(.top, 2)
            }

            HStack(spacing: 8) {
                CivicPill(text: "FL Dept. of Revenue", tone: .secondary)
                if let fy = e.trend.last?.fy { CivicPill(text: fy, tone: .secondary) }
            }

            HStack(spacing: 10) {
                NavigationLink(value: Route.taxBill(districtID: d.id)) {
                    Text("Open Tax Slider")
                        .font(.caption.weight(.bold))
                        .foregroundStyle(.white)
                        .padding(.horizontal, 12).padding(.vertical, 8)
                        .background(Brand.navyFill, in: Capsule())
                }
                .buttonStyle(.plain)

                NavigationLink(value: Route.amendment3(districtID: d.id, value: HomeTiles.sampleValue, homestead: true)) {
                    Text("Amendment 3 Forecast")
                        .font(.caption.weight(.semibold))
                        .foregroundStyle(Brand.navy)
                        .padding(.horizontal, 12).padding(.vertical, 8)
                        .background(Brand.sunken, in: Capsule())
                        .overlay { Capsule().strokeBorder(Brand.hairline) }
                }
                .buttonStyle(.plain)
            }
        } else {
            Text("Loading local tax rates and 7-year rate history...")
                .font(.subheadline).foregroundStyle(.secondary)
        }
    }

    @ViewBuilder private var beachAnswerBody: some View {
        let now = Outdoors.forecast(store.rows["beach-conditions"] ?? []).first
        let flag = now?.string("flag_color") ?? "Green"
        let risk = now?.string("rip_current_risk") ?? "Low"
        let surf = now?.string("surf_height") ?? "1 to 2 ft"
        let water = (now?.string("water_temperature") ?? "66 degrees").replacingOccurrences(of: " degrees", with: "°F")
        let flagColor = Color(hex: Outdoors.flagHex(flag))

        HStack(spacing: 8) {
            CivicPill(text: "\(flag) Flag", tone: flagColor)
            CivicPill(text: "\(risk) Rip Risk", tone: risk.lowercased().contains("high") ? Brand.salmon : Brand.good)
        }
        Text("Panama City Beach is flying a **\(flag)** flag today with \(risk.lowercased()) rip current risk, \(surf) surf, and \(water) water temperature.")
            .font(.subheadline).foregroundStyle(.primary).fixedSize(horizontal: false, vertical: true)
        CivicPill(text: "Bay County Beach Safety", tone: .secondary)
        NavigationLink(value: Route.beaches) {
            Text("All beaches & water quality")
                .font(.caption.weight(.bold)).foregroundStyle(.white)
                .padding(.horizontal, 12).padding(.vertical, 8)
                .background(Brand.navyFill, in: Capsule())
        }
        .buttonStyle(.plain)
    }

    @ViewBuilder private var meetingAnswerBody: some View {
        if let m = Meeting.upcoming(store.meetings).first {
            let when = m.start.map { date -> String in
                let f = DateFormatter(); f.locale = Locale(identifier: "en_US_POSIX"); f.timeZone = TimeZone(identifier: "America/Chicago"); f.dateFormat = "EEE, MMM d · h:mm a"
                return f.string(from: date)
            } ?? "Upcoming"
            HStack(spacing: 8) {
                CivicPill(text: m.boardName, tone: Brand.navy)
                CivicPill(text: when, tone: Brand.salmon)
            }
            Text("Next on the county calendar: **\(m.boardName)** (\(m.title)).\(m.agenda.isEmpty ? "" : " The posted agenda includes \(m.agenda.count) items.")")
                .font(.subheadline).foregroundStyle(.primary).fixedSize(horizontal: false, vertical: true)
            HStack(spacing: 10) {
                NavigationLink(value: Route.meeting(m.id)) {
                    Text("Open agenda")
                        .font(.caption.weight(.bold)).foregroundStyle(.white)
                        .padding(.horizontal, 12).padding(.vertical, 8)
                        .background(Brand.navyFill, in: Capsule())
                }
                .buttonStyle(.plain)
                NavigationLink(value: Route.meetings) {
                    Text("All meetings")
                        .font(.caption.weight(.semibold)).foregroundStyle(Brand.navy)
                        .padding(.horizontal, 12).padding(.vertical, 8)
                        .background(Brand.sunken, in: Capsule())
                        .overlay { Capsule().strokeBorder(Brand.hairline) }
                }
                .buttonStyle(.plain)
            }
        } else {
            Text("See upcoming public commission and board agendas across Bay County.")
                .font(.subheadline).foregroundStyle(.primary)
            NavigationLink(value: Route.meetings) {
                Text("Open meeting calendar")
                    .font(.caption.weight(.bold)).foregroundStyle(.white)
                    .padding(.horizontal, 12).padding(.vertical, 8)
                    .background(Brand.navyFill, in: Capsule())
            }
            .buttonStyle(.plain)
        }
    }

    @ViewBuilder private var diningAnswerBody: some View {
        let count = store.catalog?.datasets.first(where: { $0.id == "restaurants" })?.rows ?? 1445
        CivicPill(text: "\(Format.number(Double(count))) Bay County kitchens", tone: Brand.amber)
        Text("Check Florida DBPR inspection scores, repeat high-priority violations, warnings, and temporary closures for every Bay County restaurant.")
            .font(.subheadline).foregroundStyle(.primary).fixedSize(horizontal: false, vertical: true)
        CivicPill(text: "FL DBPR Inspections", tone: .secondary)
        NavigationLink(value: Route.restaurants) {
            Text("Browse restaurant inspections")
                .font(.caption.weight(.bold)).foregroundStyle(.white)
                .padding(.horizontal, 12).padding(.vertical, 8)
                .background(Brand.navyFill, in: Capsule())
        }
        .buttonStyle(.plain)
    }

    // MARK: - Starter Questions Grid

    private var starterGrid: some View {
        VStack(alignment: .leading, spacing: 10) {
            EyebrowHeader(text: "Common resident questions")
            VStack(spacing: 8) {
                ForEach(AskTopic.allCases) { topic in
                    let active = topic == selectedTopic
                    Button {
                        withAnimation(.snappy(duration: 0.18)) { selectedTopic = topic }
                    } label: {
                        HStack(spacing: 12) {
                            Image(systemName: topic.symbol)
                                .font(.subheadline.weight(.semibold))
                                .foregroundStyle(active ? .white : topic.tone)
                                .frame(width: 34, height: 34)
                                .background(active ? topic.tone : topic.tone.opacity(0.14),
                                            in: RoundedRectangle(cornerRadius: 9, style: .continuous))
                            Text(topic.question)
                                .font(.subheadline.weight(.semibold))
                                .foregroundStyle(.primary)
                                .multilineTextAlignment(.leading)
                            Spacer(minLength: 6)
                            Image(systemName: active ? "checkmark.circle.fill" : "chevron.right")
                                .font(.caption.weight(.bold))
                                .foregroundStyle(active ? topic.tone : .secondary)
                        }
                        .padding(.horizontal, 12).padding(.vertical, 10)
                        .background(active ? topic.tone.opacity(0.08) : Brand.surface,
                                    in: RoundedRectangle(cornerRadius: 13, style: .continuous))
                        .overlay {
                            RoundedRectangle(cornerRadius: 13, style: .continuous)
                                .strokeBorder(active ? topic.tone : Brand.hairline, lineWidth: active ? 1.5 : 1)
                        }
                    }
                    .buttonStyle(PressScale())
                }
            }
        }
    }

    // MARK: - Web AI CTA & Lower Sections

    private var askCard: some View {
        Button { store.openSite(askWebURL()) } label: {
            HStack(spacing: 14) {
                Image(systemName: "bubble.left.and.text.bubble.right")
                    .font(.title2).foregroundStyle(.white)
                VStack(alignment: .leading, spacing: 3) {
                    Text("Ask Civic Ledger AI in your own words")
                        .font(.headline).foregroundStyle(.white)
                    Text("Ask about any ordinance, contract, vote, or neighborhood record")
                        .font(.caption).foregroundStyle(.white.opacity(0.85))
                }
                Spacer(minLength: 0)
                Image(systemName: "arrow.up.right")
                    .font(.caption.weight(.bold)).foregroundStyle(.white.opacity(0.85))
            }
            .padding(16)
            .background(Brand.navyFill, in: RoundedRectangle(cornerRadius: 16, style: .continuous))
        }
        .buttonStyle(PressScale())
        .accessibilityIdentifier("askCard")
    }

    private func askWebResultCTA(_ q: String) -> some View {
        Button { store.openSite(askWebURL(q)) } label: {
            HStack(spacing: 12) {
                Image(systemName: "sparkles").font(.subheadline.weight(.bold)).foregroundStyle(.white)
                VStack(alignment: .leading, spacing: 2) {
                    Text("Ask Civic Ledger AI: \"\(q)\"").font(.subheadline.weight(.bold)).foregroundStyle(.white).lineLimit(1)
                    Text("Synthesize an answer from all public records").font(.caption).foregroundStyle(.white.opacity(0.82))
                }
                Spacer()
                Image(systemName: "arrow.up.right").font(.caption.weight(.bold)).foregroundStyle(.white)
            }
            .padding(14)
            .background(Brand.salmon, in: RoundedRectangle(cornerRadius: 14, style: .continuous))
        }
        .buttonStyle(PressScale())
    }

    private var tryChipsSection: some View {
        VStack(alignment: .leading, spacing: 10) {
            EyebrowHeader(text: "Try searching")
            FlowLayout(spacing: 8) {
                ForEach(suggestions, id: \.self) { s in
                    Button { query = s } label: {
                        Text(s).font(.subheadline.weight(.medium)).foregroundStyle(.primary)
                            .padding(.horizontal, 14).frame(minHeight: 38)
                            .background(Brand.surface, in: Capsule())
                            .overlay { Capsule().strokeBorder(Brand.hairline) }
                    }
                    .buttonStyle(.plain)
                    .accessibilityLabel("Search for \(s)")
                }
            }
        }
    }

    private var browseSection: some View {
        VStack(alignment: .leading, spacing: 10) {
            EyebrowHeader(text: "Browse")
            CardList {
                ForEach(browse, id: \.title) { b in
                    RouteRow(route: b.route, title: b.title, symbol: b.symbol)
                    if b.title != browse.last?.title { RowDivider(inset: 50) }
                }
            }
        }
    }

    private var takePartSection: some View {
        VStack(alignment: .leading, spacing: 10) {
            EyebrowHeader(text: "Take part")
            CardList {
                ForEach(takePart, id: \.title) { t in
                    WebRow(title: t.title, detail: t.detail, symbol: t.symbol, url: URL(string: "https://baycounty.me" + t.path))
                    if t.title != takePart.last?.title { RowDivider(inset: 50) }
                }
            }
        }
    }

    private var resultsSection: some View {
        VStack(alignment: .leading, spacing: 10) {
            EyebrowHeader(text: results.count == 1 ? "1 result" : "\(results.count) results")
            CardList {
                ForEach(results) { r in
                    Button { store.open(r.link) } label: {
                        HStack(alignment: .top, spacing: 10) {
                            VStack(alignment: .leading, spacing: 4) {
                                Text(r.title ?? "Result").font(.subheadline.weight(.semibold)).foregroundStyle(.primary)
                                if let s = r.summary {
                                    Text(s).font(.caption).foregroundStyle(.secondary).lineLimit(3)
                                }
                            }
                            Spacer(minLength: 4)
                            if let t = r.type { Badge(text: t, color: Brand.blue) }
                        }
                        .multilineTextAlignment(.leading)
                        .padding(14)
                        .contentShape(Rectangle())
                    }
                    .buttonStyle(.plain)
                    if r.id != results.last?.id { RowDivider() }
                }
            }
        }
    }

    private func run() async {
        let q = query.trimmingCharacters(in: .whitespaces)
        guard q.count >= 2 else { results = []; error = nil; return }
        try? await Task.sleep(for: .milliseconds(350))   // wait for typing to pause
        guard !Task.isCancelled else { return }
        searching = true
        defer { searching = false }
        do {
            let r = try await store.client.search(q)
            guard !Task.isCancelled else { return }
            results = r; error = nil
        } catch {
            guard !Task.isCancelled else { return }
            self.error = error.localizedDescription
        }
    }
}
