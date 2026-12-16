import SwiftUI
import BayCountyKit

/// Civic Ledger Calm Explore hub: 5 plain-English everyday topics with custom editorial icons,
/// plus one dedicated Layer 3 Public Records Library card for power users and watchdogs.
struct CivicExploreView: View {
    @Environment(AppStore.self) private var store
    @Binding var path: [Route]
    @State private var moment: LifeMoment = .all

    private enum LifeMoment: String, CaseIterable, Identifiable {
        case all = "All topics"
        case moved = "Just moved"
        case storm = "Storm prep"
        case voting = "Voting"
        var id: String { rawValue }
    }

    private struct TopicAction: Identifiable {
        let label: String
        let route: Route
        var id: String { label }
    }

    private struct EverydayTopic: Identifiable {
        let title: String
        let subtitle: String
        let iconKind: CivicIconKind
        let badge: String
        let tone: Color
        let actions: [TopicAction]
        let moments: Set<LifeMoment>
        var id: String { title }
    }

    private var topics: [EverydayTopic] {
        let restaurantCount = store.catalog?.datasets.first(where: { $0.id == "restaurants" })?.rows ?? 1445
        return [
            EverydayTopic(
                title: "Home, Utilities & Trash",
                subtitle: "Pickup days, water/sewer rates & alerts",
                iconKind: .home,
                badge: "Everyday",
                tone: Brand.good,
                actions: [
                    .init(label: "Trash and utilities", route: .utilities(store.home)),
                    .init(label: "Storms and alerts", route: .emergency),
                    .init(label: "Hurricane prep", route: .hurricanePrep),
                ],
                moments: [.all, .moved, .storm]
            ),
            EverydayTopic(
                title: "Property Taxes & Bills",
                subtitle: "Your bill slider, exemptions & Amendment 3",
                iconKind: .tax,
                badge: "FY2027",
                tone: Brand.salmon,
                actions: [
                    .init(label: "Tax bill", route: .taxBill()),
                    .init(label: "Tax calculator", route: .taxCalculator()),
                    .init(label: "All money →", route: .moneyHub),
                ],
                moments: [.all, .moved]
            ),
            EverydayTopic(
                title: "Beaches, Parks & Dining",
                subtitle: "Daily flags, parks & restaurant inspections",
                iconKind: .beach,
                badge: "\(Format.number(Double(restaurantCount))) spots",
                tone: Brand.blue,
                actions: [
                    .init(label: "Beaches", route: .beaches),
                    .init(label: "Restaurants", route: .restaurants),
                    .init(label: "Parks and trails", route: .parks),
                    .init(label: "Things to do", route: .events),
                ],
                moments: [.all, .moved]
            ),
            EverydayTopic(
                title: "Schools & Local Meetings",
                subtitle: "School zones, grades & agendas this week",
                iconKind: .schools,
                badge: "Calendars",
                tone: Brand.amber,
                actions: [
                    .init(label: "Schools", route: .schools),
                    .init(label: "Meetings", route: .meetings),
                ],
                moments: [.all, .moved, .voting]
            ),
            EverydayTopic(
                title: "Your Town & Officials",
                subtitle: "All 9 local governments & who holds seats",
                iconKind: .town,
                badge: "9 govs",
                tone: Brand.navy,
                actions: [
                    .init(label: "Every government →", route: .governmentsHub),
                    .init(label: "Officials", route: .people),
                    .init(label: "2026 candidates", route: .dataset("candidates-2026")),
                ],
                moments: [.all, .voting]
            ),
        ]
    }

    var body: some View {
        NavigationStack(path: $path) {
            ScrollView {
                VStack(alignment: .leading, spacing: 16) {
                    header
                    searchField
                    momentStrip
                    ForEach(topics.filter { moment == .all || $0.moments.contains(moment) }) { topic in
                        topicCard(topic)
                    }
                    libraryVaultCard
                }
                .padding(.horizontal, 16)
                .padding(.top, 8)
                .padding(.bottom, 108)
            }
            .background(Brand.canvas)
            .toolbar(.hidden, for: .navigationBar)
            .withRoutes()
        }
    }

    private var header: some View {
        VStack(alignment: .leading, spacing: 4) {
            HStack(alignment: .firstTextBaseline) {
                Text("Explore Bay County")
                    .font(.system(size: 27, weight: .bold, design: .serif))
                    .foregroundStyle(.primary)
                Spacer(minLength: 8)
                CivicPill(text: "5 Everyday Topics", tone: Brand.good)
            }
            Text("Plain-English guides first. Raw datasets stay in the library below.")
                .font(.subheadline)
                .foregroundStyle(.secondary)
        }
        .accessibilityElement(children: .combine)
        .accessibilityAddTraits(.isHeader)
    }

    private var searchField: some View {
        Button { path.append(.search) } label: {
            HStack(spacing: 10) {
                CivicIcon(kind: .search, size: 17)
                Text("Search taxes, restaurants, votes, roads…").font(.subheadline).foregroundStyle(.secondary)
                Spacer()
            }
            .padding(.horizontal, 14)
            .frame(minHeight: 46)
            .background(Brand.surface, in: RoundedRectangle(cornerRadius: 12, style: .continuous))
            .overlay { RoundedRectangle(cornerRadius: 12, style: .continuous).strokeBorder(Brand.navy.opacity(0.8), lineWidth: 1.5) }
        }
        .buttonStyle(.plain)
        .accessibilityIdentifier("exploreSearchButton")
    }

    private var momentStrip: some View {
        ScrollView(.horizontal, showsIndicators: false) {
            HStack(spacing: 8) {
                ForEach(LifeMoment.allCases) { m in
                    let on = moment == m
                    Button { withAnimation(.snappy) { moment = m } } label: {
                        Text(m.rawValue)
                            .font(.subheadline.weight(.semibold))
                            .foregroundStyle(on ? .white : .primary)
                            .padding(.horizontal, 14).frame(minHeight: 36)
                            .background(on ? Brand.navyFill : Brand.surface, in: Capsule())
                            .overlay { Capsule().strokeBorder(on ? Brand.navyFill : Brand.hairline, lineWidth: 1) }
                    }
                    .buttonStyle(.plain)
                }
            }
        }
    }

    private func topicCard(_ topic: EverydayTopic) -> some View {
        VStack(alignment: .leading, spacing: 11) {
            HStack(alignment: .top, spacing: 12) {
                CivicIconBadge(kind: topic.iconKind, boxSize: 38, iconSize: 20)
                VStack(alignment: .leading, spacing: 2) {
                    Text(topic.title)
                        .font(.system(size: 17, weight: .bold, design: .serif))
                        .foregroundStyle(.primary)
                    Text(topic.subtitle)
                        .font(.caption)
                        .foregroundStyle(.secondary)
                        .fixedSize(horizontal: false, vertical: true)
                }
                Spacer(minLength: 6)
                CivicPill(text: topic.badge, tone: topic.tone)
            }

            FlowLayout(spacing: 8) {
                ForEach(topic.actions) { a in
                    NavigationLink(value: a.route) {
                        Text(a.label)
                            .font(.caption.weight(.semibold))
                            .foregroundStyle(.primary)
                            .padding(.horizontal, 12).padding(.vertical, 8)
                            .background(Brand.canvas, in: Capsule())
                            .overlay { Capsule().strokeBorder(Brand.hairline, lineWidth: 1) }
                    }
                    .buttonStyle(.plain)
                }
            }
        }
        .padding(14)
        .background(Brand.surface, in: RoundedRectangle(cornerRadius: 16, style: .continuous))
        .overlay { RoundedRectangle(cornerRadius: 16, style: .continuous).strokeBorder(Brand.hairline, lineWidth: 1) }
    }

    private var libraryVaultCard: some View {
        let count = store.catalog?.datasets.count ?? 160
        return NavigationLink(value: Route.recordsLibrary) {
            VStack(alignment: .leading, spacing: 10) {
                HStack {
                    Text("LAYER 3 · FOR POWER USERS")
                        .font(.system(size: 10, weight: .bold, design: .monospaced))
                        .tracking(0.8)
                        .foregroundStyle(Color(red: 0.220, green: 0.776, blue: 0.706))
                    Spacer()
                    Text("\(count) Datasets")
                        .font(.system(size: 10.5, weight: .semibold, design: .monospaced))
                        .foregroundStyle(.white)
                        .padding(.horizontal, 9).padding(.vertical, 4)
                        .background(Color.white.opacity(0.14), in: Capsule())
                }
                HStack(alignment: .top, spacing: 12) {
                    CivicIcon(kind: .library, size: 24, monoWhite: true)
                    VStack(alignment: .leading, spacing: 3) {
                        Text("Public Records Library")
                            .font(.system(size: 18, weight: .bold, design: .serif))
                            .foregroundStyle(.white)
                        Text("Audits, CRA spending, Money Map, donor links, Accountability & raw CSVs →")
                            .font(.caption)
                            .foregroundStyle(.white.opacity(0.8))
                            .fixedSize(horizontal: false, vertical: true)
                    }
                }
            }
            .padding(16)
            .frame(maxWidth: .infinity, alignment: .leading)
            .background(Brand.navyFill, in: RoundedRectangle(cornerRadius: 16, style: .continuous))
        }
        .buttonStyle(PressScale())
        .accessibilityIdentifier("recordsLibraryCard")
    }
}

/// Layer 3 Public Records & Research Library: full watchdog, investigative & 160-dataset archive separated cleanly from daily views.
struct PublicRecordsLibraryView: View {
    @Environment(AppStore.self) private var store

    private struct ToolTile: Identifiable {
        let title: String
        let detail: String
        let iconKind: CivicIconKind
        let route: Route
        var id: String { title }
    }

    private let tools: [ToolTile] = [
        ToolTile(title: "Money Map", detail: "Contracts & grants", iconKind: .tax, route: .moneyMap),
        ToolTile(title: "Donor Links", detail: "Campaign overlaps", iconKind: .town, route: .donorContracts),
        ToolTile(title: "CRA Increment", detail: "Tax diversions", iconKind: .alerts, route: .craIncrement),
        ToolTile(title: "Audit Findings", detail: "Repeat citations", iconKind: .library, route: .dataset("audit-findings")),
        ToolTile(title: "Budget Diff", detail: "Multi-year diffs", iconKind: .meetings, route: .budgetCompare()),
        ToolTile(title: "Accountability", detail: "Promises & status", iconKind: .schools, route: .accountability),
    ]

    var body: some View {
        let count = store.catalog?.datasets.count ?? 160
        ScrollView {
            VStack(alignment: .leading, spacing: 18) {
                VStack(alignment: .leading, spacing: 6) {
                    Text("ZERO DATA REMOVED · CLEANLY SEPARATED")
                        .font(.system(size: 10, weight: .bold, design: .monospaced))
                        .tracking(0.8)
                        .foregroundStyle(Color(red: 0.220, green: 0.776, blue: 0.706))
                    Text("Every dataset, audit & investigative tool")
                        .font(.system(size: 21, weight: .bold, design: .serif))
                        .foregroundStyle(.white)
                    Text("Journalists, commissioners and researchers get full depth here without cluttering the daily home screen.")
                        .font(.caption)
                        .foregroundStyle(.white.opacity(0.82))
                }
                .padding(16)
                .frame(maxWidth: .infinity, alignment: .leading)
                .background(Brand.navyFill, in: RoundedRectangle(cornerRadius: 16, style: .continuous))

                VStack(alignment: .leading, spacing: 10) {
                    EyebrowHeader(text: "Investigative tools")
                    LazyVGrid(columns: [GridItem(.flexible(), spacing: 10), GridItem(.flexible(), spacing: 10)], spacing: 10) {
                        ForEach(tools) { t in
                            NavigationLink(value: t.route) {
                                HStack(spacing: 10) {
                                    CivicIcon(kind: t.iconKind, size: 19)
                                    VStack(alignment: .leading, spacing: 2) {
                                        Text(t.title).font(.subheadline.weight(.bold)).foregroundStyle(.primary).lineLimit(1)
                                        Text(t.detail).font(.caption2).foregroundStyle(.secondary).lineLimit(1)
                                    }
                                    Spacer(minLength: 0)
                                }
                                .padding(12)
                                .frame(maxWidth: .infinity, alignment: .leading)
                                .card(13)
                            }
                            .buttonStyle(PressScale())
                        }
                    }
                }

                VStack(alignment: .leading, spacing: 10) {
                    EyebrowHeader(text: "All archives & civic action")
                    CardList {
                        RouteRow(route: .explore, title: "All \(count) raw datasets", detail: "Filter, search & download CSV/JSON", symbol: "square.grid.2x2")
                        RowDivider(inset: 50)
                        RouteRow(route: .vendors, title: "Companies & vendors", detail: "Top paid contractors countywide", symbol: "building")
                        RowDivider(inset: 50)
                        RouteRow(route: .dataset("votes"), title: "How they voted", detail: "Every recorded roll call", symbol: "checkmark.rectangle")
                        RowDivider(inset: 50)
                        RouteRow(route: .glossary, title: "Plain-English civic glossary", detail: "Millage, CRA, homestead & finance terms", symbol: "character.book.closed")
                        RowDivider(inset: 50)
                        RouteRow(route: .about, title: "About Civic Ledger", detail: "Public sources, privacy & Flux Labs", symbol: "info.circle")
                    }
                }
            }
            .padding(16)
            .padding(.bottom, 32)
        }
        .background(Brand.canvas)
        .navigationTitle("Public Records Library")
        .navigationBarTitleDisplayMode(.inline)
    }
}
