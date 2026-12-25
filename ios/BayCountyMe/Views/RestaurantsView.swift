import SwiftUI
import BayCountyKit

/// Restaurant inspections (/restaurants): one list. Search first, then every place latest inspected first with its latest
/// result and a strip of its last six inspections. The Closed this year chip shows each closure (when, reopened or still
/// closed, what the inspector found) and New this year each opening and license holder, so there is no second list.
/// Common problems and how inspections work are on RestaurantsAboutView. Reads the restaurants, restaurant-weeks and
/// restaurant-problems datasets; rules in BayCountyKit Restaurants. Same screen as the Android RestaurantsScreen.
struct RestaurantsView: View {
    @Environment(AppStore.self) private var store
    @State private var query = ""
    @State private var city = ""
    @State private var show: Restaurants.Show = Self.startShow

    /// Screenshots: `-screen restaurants:closed` (or restaurants:new) opens the list on that chip.
    private static var startShow: Restaurants.Show {
        let a = ProcessInfo.processInfo.arguments
        guard let i = a.firstIndex(of: "-screen"), i + 1 < a.count, a[i + 1].hasPrefix("restaurants:") else { return .latest }
        return Restaurants.Show(rawValue: String(a[i + 1].dropFirst(12))) ?? .latest
    }
    @State private var limit = 40
    /// Set once the list has started on the home's town or the reader picked a city, so the home never overrides a pick.
    @State private var settled = false

    /// The signed-in resident's town (nil outside city limits or signed out).
    private var homeTown: String? { AccountManager.shared.me?.home?.town }
    private var rows: [Row] { store.rows["restaurants"] ?? [] }

    private static let today: String = {
        let f = DateFormatter(); f.timeZone = TimeZone(identifier: "America/Chicago"); f.dateFormat = "yyyy-MM-dd"; return f.string(from: Date())
    }()

    var body: some View {
        PageScroll {
            PageHero(kicker: "Living here · Restaurants", title: "Restaurant inspections",
                     subtitle: "Look up any restaurant, food truck or caterer and see what state inspectors found on every visit since 2016.",
                     symbol: "fork.knife", tone: .salmon)
            if rows.isEmpty {
                if store.errors["restaurants"] != nil {
                    ContentUnavailableView("Couldn't load restaurants", systemImage: "wifi.slash")
                } else {
                    ProgressView().frame(maxWidth: .infinity, minHeight: 160)
                }
            } else {
                controls
                list
            }
            CardList {
                RouteRow(route: .dataset("new-businesses"), title: "New businesses", detail: "Companies filed in Bay County", symbol: "storefront")
                RowDivider(inset: 14)
                RouteRow(route: .restaurantsAbout, title: "About inspections", detail: "Common problems, how it works, sources", symbol: "info.circle")
            }
            FreshnessNote(key: "restaurants")
        }
        .navigationTitle("Restaurants")
        .navigationBarTitleDisplayMode(.inline)
        .toolbar {
            ToolbarItem(placement: .topBarTrailing) {
                NavigationLink(value: Route.restaurantsAbout) { Image(systemName: "info.circle") }.accessibilityLabel("About inspections")
            }
            ToolbarItem(placement: .topBarTrailing) {
                ShareMenu(text: RecordShare.page(title: "Restaurant inspections", summary: ["Every Bay County restaurant, food truck and caterer with its state inspections since 2016."], path: "/restaurants"),
                          url: URL(string: "https://baycounty.me/restaurants"))
            }
        }
        .task { await store.load(Restaurants.datasets) }
        // Signed in: start on the home's town, if it has restaurants.
        .task(id: homeTown) { if !settled, let t = homeTown, Restaurants.cities(rows).contains(t) || rows.isEmpty { city = t; settled = true } }
        .refreshable { await store.load("restaurants", force: true) }
    }

    private var controls: some View {
        VStack(alignment: .leading, spacing: 12) {
            HStack(spacing: 8) {
                Image(systemName: "magnifyingglass").foregroundStyle(Brand.blue)
                TextField("Restaurant, owner or street", text: $query)
                    .textInputAutocapitalization(.never).autocorrectionDisabled()
                    .onChange(of: query) { limit = 40 }
                if !query.isEmpty {
                    Button { query = "" } label: { Image(systemName: "xmark.circle.fill").foregroundStyle(.secondary) }
                        .accessibilityLabel("Clear search")
                }
            }
            .padding(.horizontal, 14)
            .frame(minHeight: 52)
            .background(Brand.surface, in: RoundedRectangle(cornerRadius: 14, style: .continuous))
            .overlay { RoundedRectangle(cornerRadius: 14, style: .continuous).strokeBorder(Brand.blue, lineWidth: 2) }
            Menu {
                Button("All cities") { city = ""; settled = true; limit = 40 }
                ForEach(Restaurants.cities(rows), id: \.self) { c in Button(c == homeTown ? "\(c) (your home)" : c) { city = c; settled = true; limit = 40 } }
            } label: {
                HStack {
                    Text(city.isEmpty ? "All cities" : city).foregroundStyle(.primary)
                    if !city.isEmpty && city == homeTown { Text("· your home").font(.subheadline).foregroundStyle(.secondary) }
                    Spacer()
                    Image(systemName: "chevron.up.chevron.down").font(.caption).foregroundStyle(.secondary)
                }
                .padding(.horizontal, 14).frame(minHeight: 46).card(14)
            }
            .accessibilityLabel("City, \(city.isEmpty ? "all cities" : city)")
            ChipRow(chips: Restaurants.Show.allCases.map { (id: $0, label: $0.label) }, selected: show,
                    counts: Restaurants.counts(rows, query: query, city: city, today: Self.today)) { show = $0; limit = 40 }
            if show == .latest, let w = Restaurants.weekLine(store.rows["restaurant-weeks"] ?? []) { WeekCard(line: w) }
        }
    }

    private var list: some View {
        let found = Restaurants.listOrCounty(rows, query: query, city: city, show: show, today: Self.today)
        let all = found.rows
        let shown = Array(all.prefix(limit))
        return VStack(alignment: .leading, spacing: 10) {
            Text(Restaurants.countLabel(all.count, city: city, show: show, noneInCity: found.noneInCity).uppercased())
                .font(.caption.weight(.semibold)).tracking(0.5).foregroundStyle(.secondary)
            if found.noneInCity {
                Text("**None in \(city).** Here's the rest of Bay County:").font(.subheadline).foregroundStyle(.secondary)
            }
            if show == .closed {
                Text("An emergency closure isn't a penalty. The state closes a place until the risk is fixed, then lets it reopen after a passing visit.")
                    .font(.subheadline).foregroundStyle(.secondary)
            } else if show == .new {
                Text("\"Opened\" is a new license's first inspection. A new owner gets a new license, so a change of hands shows up here too.")
                    .font(.subheadline).foregroundStyle(.secondary)
            }
            if shown.isEmpty {
                Text("Nothing matches. Try another name or street.").font(.subheadline).foregroundStyle(.secondary)
                    .padding(14).frame(maxWidth: .infinity, alignment: .leading).card(14)
            } else {
                CardList {
                    ForEach(shown) { r in
                        NavigationLink(value: Route.restaurant(r.string("license_number") ?? "")) {
                            switch show {
                            case .closed: RestaurantClosureRow(row: r)
                            case .new: RestaurantOpenedRow(row: r)
                            default: RestaurantRow(row: r)
                            }
                        }
                        .buttonStyle(.plain)
                        .shareContextMenu(text: RecordShare.page(title: r.string("business_name") ?? "Restaurant", summary: [Restaurants.summary(r)],
                                                                 path: Restaurants.pageURL(r)?.path ?? "/restaurants"),
                                          url: Restaurants.pageURL(r))
                        if r.id != shown.last?.id { RowDivider(inset: 14) }
                    }
                }
                if all.count > shown.count {
                    Button("Show more") { limit += 60 }
                        .font(.subheadline.weight(.semibold)).frame(maxWidth: .infinity, minHeight: 44).card(14)
                }
            }
            if show != .closed && show != .new {
                Text("The squares are the last six inspections, oldest to newest: green met standards, amber warning, red closed or fine recommended. Press and hold a place to copy or share it.")
                    .font(.caption).foregroundStyle(.secondary)
            }
        }
    }
}

/// This week's inspections countywide and the last 12 months' figures (restaurant-weeks), as on the site.
struct WeekCard: View {
    let line: Restaurants.WeekLine

    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            Text("Week of \(Restaurants.dateLabel(line.start)), countywide").font(.footnote.weight(.semibold)).foregroundStyle(.secondary)
            HStack(alignment: .top, spacing: 8) {
                stat(line.inspections, line.inspections == 1 ? "inspection" : "inspections", .primary)
                stat(line.followUps, "need a follow-up", Brand.amber)
                stat(line.closures, line.closures == 1 ? "closure" : "closures", Brand.salmon)
            }
            Text("Last 12 months: \(line.routinePercent.map { "\($0)% of routine inspections met standards, and " } ?? "")the state ordered \(line.yearClosures) emergency closure\(line.yearClosures == 1 ? "" : "s").")
                .font(.footnote).foregroundStyle(.secondary).fixedSize(horizontal: false, vertical: true)
        }
        .padding(14).frame(maxWidth: .infinity, alignment: .leading).card(14)
        .accessibilityElement(children: .combine)
    }

    private func stat(_ n: Int, _ label: String, _ color: Color) -> some View {
        VStack(alignment: .leading, spacing: 2) {
            Text("\(n)").font(.title2.weight(.bold).monospacedDigit()).foregroundStyle(color)
            Text(label).font(.caption).foregroundStyle(.secondary)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
    }
}

/// A place on the Closed this year chip: when the state closed it, whether it reopened, and what the inspector found.
struct RestaurantClosureRow: View {
    let row: Row

    var body: some View {
        let st = Restaurants.closureStatus(row)
        VStack(alignment: .leading, spacing: 7) {
            HStack(alignment: .firstTextBaseline) {
                Text(row.string("business_name") ?? "").font(.subheadline.weight(.semibold)).foregroundStyle(.primary)
                Spacer(minLength: 8)
                Text(row.string("city") ?? "").font(.caption).foregroundStyle(.secondary)
            }
            HStack(spacing: 6) {
                ResultPill(text: "Closed \(Restaurants.dateLabel(row.string("last_closure")))", level: "closed")
                ResultPill(text: st.text, level: st.tone == .good ? "ok" : st.tone == .bad ? "closed" : nil)
            }
            if let why = Restaurants.closureFound(row) {
                (Text("Inspector found: ").fontWeight(.semibold) + Text(why)).font(.caption).foregroundStyle(.secondary)
                    .multilineTextAlignment(.leading).fixedSize(horizontal: false, vertical: true)
            }
        }
        .padding(.horizontal, 14).padding(.vertical, 12)
        .frame(maxWidth: .infinity, alignment: .leading)
        .contentShape(Rectangle())
        .accessibilityElement(children: .combine)
    }
}

/// A place on the New this year chip: when it opened (its first licensing inspection) and who holds the license.
struct RestaurantOpenedRow: View {
    let row: Row

    var body: some View {
        HStack(alignment: .center, spacing: 12) {
            VStack(alignment: .leading, spacing: 3) {
                Text(row.string("business_name") ?? "").font(.subheadline.weight(.semibold)).foregroundStyle(.primary)
                    .multilineTextAlignment(.leading).fixedSize(horizontal: false, vertical: true)
                Text([row.string("kind"), row.string("city")].compactMap { $0 }.joined(separator: " · ")).font(.caption).foregroundStyle(.secondary)
                if let who = row.string("licensee") { Text("License holder: \(who)").font(.caption).foregroundStyle(Brand.blue) }
            }
            Spacer(minLength: 8)
            VStack(alignment: .trailing, spacing: 4) {
                Text("Opened \(Restaurants.dateLabel(row.string("opened")))").font(.caption.weight(.semibold))
                    .padding(.horizontal, 9).padding(.vertical, 3).background(Brand.blue.opacity(0.14), in: Capsule())
                if let res = Restaurants.shortResult(row.string("last_result")) { Text(res).font(.caption2).foregroundStyle(.secondary) }
            }
        }
        .padding(.horizontal, 14).padding(.vertical, 11)
        .frame(maxWidth: .infinity, alignment: .leading)
        .contentShape(Rectangle())
        .accessibilityElement(children: .combine)
    }
}

/// One place in the list: name, kind and city, then its latest result, date and six-visit strip.
struct RestaurantRow: View {
    let row: Row

    var body: some View {
        HStack(alignment: .center, spacing: 12) {
            VStack(alignment: .leading, spacing: 3) {
                Text(row.string("business_name") ?? "").font(.subheadline.weight(.semibold)).foregroundStyle(.primary)
                    .multilineTextAlignment(.leading).fixedSize(horizontal: false, vertical: true)
                Text([row.string("kind"), row.string("city"), row.bool("licensed_now") == true ? nil : "No longer licensed"].compactMap { $0 }.joined(separator: " · "))
                    .font(.caption).foregroundStyle(.secondary)
            }
            Spacer(minLength: 8)
            VStack(alignment: .trailing, spacing: 4) {
                ResultPill(text: Restaurants.shortResult(row.string("last_result")) ?? "Not inspected yet", level: row.string("last_result_level"))
                Text(Restaurants.dateLabel(row.string("last_inspection"))).font(.caption2.monospacedDigit()).foregroundStyle(.secondary)
                if row.string("recent_results") != nil { InspectionStrip(recent: row.string("recent_results")) }
            }
        }
        .padding(.horizontal, 14).padding(.vertical, 11)
        .frame(maxWidth: .infinity, alignment: .leading)
        .contentShape(Rectangle())
        .accessibilityElement(children: .combine)
    }
}

/// A result in its color: green met standards, amber warning, red closed or fine recommended.
struct ResultPill: View {
    let text: String
    let level: String?

    var body: some View {
        let c = Self.color(level)
        Text(text).font(.caption.weight(.semibold))
            .foregroundStyle(Restaurants.tone(level) == .warning ? Color.primary : c)
            .padding(.horizontal, 9).padding(.vertical, 3)
            .background(c.opacity(Restaurants.tone(level) == .warning ? 0.28 : 0.14), in: Capsule())
    }

    static func color(_ level: String?) -> Color {
        switch Restaurants.tone(level) {
        case .good: Brand.good
        case .warning: Brand.amber
        case .bad: Brand.salmon
        case .none: .secondary
        }
    }
}

/// The last six inspections as small squares, oldest on the left.
struct InspectionStrip: View {
    let recent: String?

    var body: some View {
        let lv = Restaurants.strip(recent)
        HStack(spacing: 3) {
            ForEach(Array(lv.enumerated()), id: \.offset) { _, l in
                RoundedRectangle(cornerRadius: 2.5, style: .continuous)
                    .fill(l.isEmpty ? Brand.hairline : ResultPill.color(l))
                    .frame(width: 10, height: 10)
            }
        }
        .accessibilityElement()
        .accessibilityLabel("Last inspections, oldest to newest: \(lv.filter { !$0.isEmpty }.joined(separator: ", "))")
    }
}

/// One restaurant (/restaurants/<name>-<license>): the plain summary, its numbers and every inspection since 2016,
/// read from /api/v1/datasets/restaurant-inspections by license number.
struct RestaurantDetailView: View {
    @Environment(AppStore.self) private var store
    let license: String
    @State private var visits: [Row]? = nil
    @State private var failed = false

    private var row: Row? { store.rows["restaurants"]?.first { $0.string("license_number") == license } }

    var body: some View {
        PageScroll {
            if let r = row {
                PageHero(kicker: "Restaurant inspections", title: r.string("business_name") ?? "",
                         subtitle: [r.string("kind"), r.string("address"), r.string("city")].compactMap { $0 }.joined(separator: " · "),
                         symbol: "fork.knife", tone: .salmon)
                HStack(spacing: 8) {
                    ResultPill(text: Restaurants.shortResult(r.string("last_result")) ?? "Not inspected yet", level: r.string("last_result_level"))
                    Text("State license \(license)").font(.caption).foregroundStyle(.secondary)
                }
                Text(Restaurants.summary(r)).font(.body).padding(16).frame(maxWidth: .infinity, alignment: .leading).card(16)
                if r.bool("licensed_now") != true {
                    Text("**No longer licensed.** This license is not on the state's current list, so the business has closed, moved or changed owners.")
                        .font(.subheadline).padding(14).frame(maxWidth: .infinity, alignment: .leading).card(14)
                }
                StatGrid {
                    KPICard(title: "Latest result", value: Restaurants.shortResult(r.string("last_result")) ?? "None yet",
                            caption: Restaurants.dateLabel(r.string("last_inspection")), symbol: "checkmark.seal", tone: .teal)
                    KPICard(title: "Inspections", value: Format.number(r.number("inspections") ?? 0),
                            caption: "\(Int(r.number("inspections_last_year") ?? 0)) in the last 12 months", symbol: "checklist", tone: .blue)
                    KPICard(title: "High-priority violations", value: Format.number(r.number("high_priority_last_year") ?? 0),
                            caption: "Cited in the last 12 months", symbol: "exclamationmark.triangle", tone: .amber)
                    KPICard(title: "Emergency closures", value: Format.number(r.number("closures") ?? 0),
                            caption: r.string("last_closure").map { "Last \(Restaurants.dateLabel($0))" } ?? "Since 2016", symbol: "flag", tone: .salmon)
                }
                if let who = r.string("licensee") {
                    CardList { LicenseeRow(name: who, entityID: r.string("licensee_entity_id")) }
                }
                PageSection(title: "Every inspection since 2016", symbol: "checklist", tone: .blue, caption: "Newest first") {
                    history
                }
                Text("High-priority violations are the ones most likely to make someone sick. A warning means the inspector comes back to check. Fire safety items go to fire officials. The inspector's full notes are on the state's license search (license \(license)).")
                    .font(.footnote).foregroundStyle(.secondary).fixedSize(horizontal: false, vertical: true)
                CardList {
                    WebRow(title: "Inspector's notes", detail: "The state's license search", symbol: "doc.text.magnifyingglass", url: Restaurants.stateSearch)
                    RowDivider(inset: 14)
                    WebRow(title: "Open on BayCounty.me", detail: "This restaurant's page", symbol: "safari", url: Restaurants.pageURL(r))
                }
            } else if store.errors["restaurants"] != nil {
                ContentUnavailableView("Couldn't load this restaurant", systemImage: "wifi.slash")
            } else {
                ProgressView().frame(maxWidth: .infinity, minHeight: 160)
            }
        }
        .navigationTitle(row?.string("business_name") ?? "Restaurant")
        .navigationBarTitleDisplayMode(.inline)
        .toolbar {
            if let r = row {
                ToolbarItem(placement: .topBarTrailing) {
                    let url = Restaurants.pageURL(r)
                    ShareMenu(text: RecordShare.page(title: r.string("business_name") ?? "Restaurant",
                                                     summary: [[r.string("kind"), r.string("address"), r.string("city")].compactMap { $0 }.joined(separator: " · "),
                                                               Restaurants.summary(r)],
                                                     path: url?.path ?? "/restaurants"),
                              url: url)
                }
            }
        }
        .task {
            await store.load(Restaurants.datasets)
            do { visits = try await store.client.restaurantInspections(license: license) } catch { failed = true }
        }
    }

    @ViewBuilder private var history: some View {
        if let v = visits {
            if v.isEmpty {
                Text("No inspections on file yet.").font(.subheadline).foregroundStyle(.secondary)
            } else {
                CardList {
                    ForEach(v) { x in
                        VStack(alignment: .leading, spacing: 4) {
                            HStack(spacing: 8) {
                                Text(Restaurants.dateLabel(x.string("date"))).font(.caption.monospacedDigit()).foregroundStyle(.secondary)
                                Spacer(minLength: 0)
                                ResultPill(text: x.string("result") ?? "", level: x.string("result_level"))
                            }
                            Text(Restaurants.visitLabel(x)).font(.subheadline.weight(.semibold))
                            Text(Restaurants.counts(x)).font(.caption).foregroundStyle(.secondary)
                            if let items = x.string("violation_items") {
                                Text(items).font(.caption).foregroundStyle(.secondary).fixedSize(horizontal: false, vertical: true)
                            }
                        }
                        .padding(.horizontal, 14).padding(.vertical, 11)
                        .frame(maxWidth: .infinity, alignment: .leading)
                        .background(x.string("disposition") == "Emergency order recommended" ? Brand.salmon.opacity(0.08) : Color.clear)
                        .accessibilityElement(children: .combine)
                        if x.id != v.last?.id { RowDivider(inset: 14) }
                    }
                }
            }
        } else if failed {
            Text("Couldn't load the inspections. Pull to try again, or open the page on BayCounty.me.").font(.subheadline).foregroundStyle(.secondary)
        } else {
            ProgressView().frame(maxWidth: .infinity, minHeight: 80)
        }
    }
}

/// The license holder, opening its profile: a company local governments paid opens natively, any other profile
/// (a Sunbiz business, a nonprofit) opens its page on the site. Plain text when it has no profile.
struct LicenseeRow: View {
    let name: String
    let entityID: String?

    var body: some View {
        let parts = (entityID ?? "").split(separator: ":", maxSplits: 1).map(String.init)
        if parts.count == 2, parts[0] == "vendor" {
            RouteRow(route: .vendor(parts[1]), title: name, detail: "License holder", symbol: "building.2")
        } else if parts.count == 2 {
            WebRow(title: name, detail: "License holder", symbol: "building.2", url: URL(string: "https://baycounty.me/profile/\(parts[0])/\(parts[1])"))
        } else {
            FactRow(label: "License holder", value: name)
        }
    }
}

/// About restaurant inspections: the most cited problems in the last 12 months (restaurant-problems), how inspections
/// work and where the data comes from. The site shows the same under "About restaurant inspections" on /restaurants.
struct RestaurantsAboutView: View {
    @Environment(AppStore.self) private var store

    var body: some View {
        let top = Restaurants.problems(store.rows["restaurant-problems"] ?? [])
        PageScroll {
            PageHero(kicker: "Restaurant inspections", title: "About restaurant inspections",
                     subtitle: "What inspectors find most often, how inspections work and where this comes from.", symbol: "info.circle", tone: .salmon)
            PageSection(title: "Common problems", symbol: "chart.bar", tone: .blue,
                        caption: top.first.map { "Share of \(Format.number($0.number("first_visits") ?? 0)) inspections in the last 12 months that cited each (first visits, not follow-ups)" }) {
                if top.isEmpty {
                    ProgressView().frame(maxWidth: .infinity, minHeight: 80)
                } else {
                    let most = top.compactMap { $0.number("share") }.max() ?? 1
                    VStack(alignment: .leading, spacing: 14) {
                        ForEach(top) { p in
                            VStack(alignment: .leading, spacing: 5) {
                                HStack(alignment: .firstTextBaseline) {
                                    Text(p.string("violation") ?? "").font(.subheadline)
                                    Spacer(minLength: 8)
                                    Text("\(Int((p.number("share") ?? 0).rounded()))%").font(.subheadline.weight(.semibold).monospacedDigit())
                                }
                                GeometryReader { g in
                                    ZStack(alignment: .leading) {
                                        Capsule().fill(Brand.hairline)
                                        Capsule().fill(Brand.blue).frame(width: g.size.width * (p.number("share") ?? 0) / most)
                                    }
                                }
                                .frame(height: 8)
                            }
                            .accessibilityElement(children: .combine)
                        }
                    }
                    .padding(16).frame(maxWidth: .infinity, alignment: .leading).card(16)
                    Text("Fire safety items are reported to fire officials and don't count against the restaurant.").font(.footnote).foregroundStyle(.secondary)
                }
            }
            PageSection(title: "How inspections work", symbol: "checklist", tone: .teal) {
                VStack(alignment: .leading, spacing: 16) {
                    step(1, "The state inspects, not the county.", "Inspectors from the Division of Hotels and Restaurants visit every licensed food business one or more times a year without notice, and again after a complaint.")
                    step(2, "Violations come in three levels.", "High priority violations are the ones most likely to make someone sick, like food held at the wrong temperature. Intermediate and basic violations are things like missing thermometers or dirty floors.")
                    step(3, "Serious problems get a follow-up, a fine or a closure.", "A warning means the inspector comes back to check. If it isn't fixed, the state can recommend a fine. Roaches, rodents, sewage or no hot water can close a place on the spot until it passes again. An emergency closure isn't a penalty: the place reopens after a passing visit.")
                }
                .padding(16).frame(maxWidth: .infinity, alignment: .leading).card(16)
            }
            PageSection(title: "Where this comes from", symbol: "building.columns", tone: .blue) {
                VStack(alignment: .leading, spacing: 12) {
                    Text("**Inspections** come from the public inspection files of the Florida Department of Business and Professional Regulation, Division of Hotels and Restaurants: every visit since January 2016. The current year's file is read every day.")
                    Text("**Licenses** come from the state's daily list. A business inspected since 2016 that isn't on today's list shows as no longer licensed. Food trucks, caterers and event vendors show only their city, since their license address can be a home.")
                    Text("**Results in plain words:** the state's codes are rewritten, for example \"Call Back - Complied\" becomes \"Follow-up visit: fixed\". The original code is in the data.")
                }
                .font(.subheadline).padding(16).frame(maxWidth: .infinity, alignment: .leading).card(16)
                CardList {
                    RouteRow(route: .dataset("restaurants"), title: "Restaurants data", symbol: "tablecells")
                    RowDivider(inset: 14)
                    RouteRow(route: .dataset("restaurant-inspections"), title: "Every inspection", symbol: "tablecells")
                    RowDivider(inset: 14)
                    WebRow(title: "State inspection files", detail: "Florida DBPR", symbol: "safari", url: URL(string: "https://www2.myfloridalicense.com/hotels-restaurants/public-records/"))
                }
            }
            FreshnessNote(key: "restaurant-problems")
        }
        .navigationTitle("About inspections")
        .navigationBarTitleDisplayMode(.inline)
        .task { await store.load(Restaurants.datasets) }
    }

    private func step(_ n: Int, _ title: String, _ text: String) -> some View {
        HStack(alignment: .top, spacing: 12) {
            Text("\(n)").font(.subheadline.weight(.bold)).foregroundStyle(.white).frame(width: 28, height: 28).background(Brand.navy, in: Circle())
            (Text(title).fontWeight(.semibold) + Text(" " + text)).font(.subheadline).fixedSize(horizontal: false, vertical: true)
        }
        .accessibilityElement(children: .combine)
    }
}
