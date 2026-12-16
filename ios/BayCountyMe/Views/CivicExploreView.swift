import SwiftUI
import BayCountyKit

/// Civic Ledger Explore Hub (replaces dense 40-row lists with 4 plain-English chapters + Situation filter pills,
/// while preserving one-tap access to every record, calculator, and raw dataset).
struct CivicExploreView: View {
    @Environment(AppStore.self) private var store
    @Binding var path: [Route]
    @State private var moment: LifeMoment = .all

    private enum LifeMoment: String, CaseIterable, Identifiable {
        case all = "All chapters"
        case moved = "Just moved"
        case storm = "Storm prep"
        case voting = "Voting"
        var id: String { rawValue }
    }

    private struct ChapterAction: Identifiable {
        let label: String
        let route: Route
        var id: String { label }
    }

    private struct Chapter: Identifiable {
        let title: String
        let subtitle: String
        let code: String
        let badge: String
        let tone: Color
        let actions: [ChapterAction]
        let moments: Set<LifeMoment>
        var id: String { title }
    }

    private var chapters: [Chapter] {
        let voteCount = store.catalog?.datasets.first(where: { $0.id == "votes" })?.rows
        let restaurantCount = store.catalog?.datasets.first(where: { $0.id == "restaurants" })?.rows ?? 875
        let roadCount = store.catalog?.datasets.first(where: { $0.id == "road-contracts" })?.rows ?? 17
        return [
            Chapter(
                title: "Your Money & Taxes",
                subtitle: "Tax bills, city budgets, contracts & CRAs",
                code: "$",
                badge: "45 records",
                tone: Brand.salmon,
                actions: [
                    .init(label: "Tax bill", route: .taxBill()),
                    .init(label: "Tax calculator", route: .taxCalculator()),
                    .init(label: "Budgets", route: .budgetCompare()),
                    .init(label: "Contracts", route: .dataset("contracts")),
                    .init(label: "All money →", route: .moneyHub),
                ],
                moments: [.all, .moved]
            ),
            Chapter(
                title: "Outdoors, Dining & Schools",
                subtitle: "Beach flags, restaurants, parks & school zones",
                code: "OD",
                badge: "\(restaurantCount) spots",
                tone: Brand.good,
                actions: [
                    .init(label: "Restaurants", route: .restaurants),
                    .init(label: "Beaches", route: .beaches),
                    .init(label: "Parks and trails", route: .parks),
                    .init(label: "Schools", route: .schools),
                    .init(label: "Things to do", route: .events),
                ],
                moments: [.all, .moved]
            ),
            Chapter(
                title: "Storms, Roads & Safety",
                subtitle: "Evacuation zones, \(roadCount) FDOT jobs, utilities & police",
                code: "EM",
                badge: "Live status",
                tone: Brand.amber,
                actions: [
                    .init(label: "Storms and alerts", route: .emergency),
                    .init(label: "Hurricane prep", route: .hurricanePrep),
                    .init(label: "Trash and utilities", route: .utilities(store.home)),
                    .init(label: "Police, fire & Sheriff", route: .publicSafety),
                    .init(label: "Road projects", route: .dataset("road-contracts")),
                ],
                moments: [.all, .storm, .moved]
            ),
            Chapter(
                title: "Who Decides & Elections",
                subtitle: "Officials, recorded votes, donors & 2026 ballots",
                code: "GV",
                badge: voteCount.map { "\(Format.number(Double($0))) votes" } ?? "11,812 votes",
                tone: Brand.blue,
                actions: [
                    .init(label: "Officials", route: .people),
                    .init(label: "Meetings", route: .meetings),
                    .init(label: "How they voted", route: .dataset("votes")),
                    .init(label: "2026 candidates", route: .dataset("candidates-2026")),
                    .init(label: "Every government →", route: .governmentsHub),
                ],
                moments: [.all, .voting]
            ),
        ]
    }

    var body: some View {
        NavigationStack(path: $path) {
            ScrollView {
                VStack(alignment: .leading, spacing: 18) {
                    header
                    searchField
                    momentStrip
                    ForEach(chapters.filter { moment == .all || $0.moments.contains(moment) }) { ch in
                        chapterCard(ch)
                    }
                    footerLinks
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
                    .font(.system(size: 28, weight: .bold, design: .serif))
                    .foregroundStyle(.primary)
                Spacer(minLength: 8)
                CivicPill(text: "\(store.catalog?.datasets.count ?? 100)+ datasets", tone: Brand.navy)
            }
            Text("Everything Civic Ledger tracks, grouped into 4 plain chapters.")
                .font(.subheadline)
                .foregroundStyle(.secondary)
        }
        .accessibilityElement(children: .combine)
        .accessibilityAddTraits(.isHeader)
    }

    private var searchField: some View {
        Button { path.append(.search) } label: {
            HStack(spacing: 10) {
                Image(systemName: "magnifyingglass").font(.body.weight(.medium)).foregroundStyle(.primary)
                Text("Search taxes, restaurants, votes, roads…").font(.subheadline).foregroundStyle(.secondary)
                Spacer()
            }
            .padding(.horizontal, 14)
            .frame(minHeight: 46)
            .background(Brand.surface, in: RoundedRectangle(cornerRadius: 12, style: .continuous))
            .overlay { RoundedRectangle(cornerRadius: 12, style: .continuous).strokeBorder(Brand.navy.opacity(0.85), lineWidth: 1.5) }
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

    private func chapterCard(_ ch: Chapter) -> some View {
        VStack(alignment: .leading, spacing: 12) {
            HStack(alignment: .top, spacing: 12) {
                Text(ch.code)
                    .font(.system(size: 13, weight: .bold, design: .monospaced))
                    .foregroundStyle(ch.tone)
                    .frame(width: 38, height: 38)
                    .background(ch.tone.opacity(0.14), in: RoundedRectangle(cornerRadius: 10, style: .continuous))

                VStack(alignment: .leading, spacing: 3) {
                    Text(ch.title)
                        .font(.system(size: 18, weight: .bold, design: .serif))
                        .foregroundStyle(.primary)
                    Text(ch.subtitle)
                        .font(.caption)
                        .foregroundStyle(.secondary)
                        .fixedSize(horizontal: false, vertical: true)
                }
                Spacer(minLength: 6)
                CivicPill(text: ch.badge, tone: ch.tone)
            }

            FlowLayout(spacing: 8) {
                ForEach(ch.actions) { a in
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
        .padding(15)
        .background(Brand.surface, in: RoundedRectangle(cornerRadius: 16, style: .continuous))
        .overlay { RoundedRectangle(cornerRadius: 16, style: .continuous).strokeBorder(Brand.hairline, lineWidth: 1) }
    }

    private var footerLinks: some View {
        CardList {
            RouteRow(route: .explore, title: "Browse all \(store.catalog?.datasets.count ?? 100)+ raw datasets", detail: "CSV downloads & developer reference", symbol: "square.grid.2x2")
            RowDivider(inset: 50)
            RouteRow(route: .glossary, title: "Plain-English civic glossary", detail: "Millage, CRA, homestead & public finance terms", symbol: "character.book.closed")
            RowDivider(inset: 50)
            RouteRow(route: .about, title: "About Civic Ledger", detail: "Public sources, privacy & Flux Labs", symbol: "info.circle")
        }
    }
}
